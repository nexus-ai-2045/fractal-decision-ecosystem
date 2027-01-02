"""FDE の各コマンドが共有する部品。JSON の読み込み、schema の検証、内容の検査。

schema の検証は `schemas/` が使う語だけを扱う。jsonschema の読み込みは Python の起動の
数倍かかるので、実行時には使わず、`tests/test_common.py` で同じ判定になることを確かめる。
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas"

PERSONAL_PATH = re.compile(
    r"[A-Za-z]:[\\/]+Users[\\/]+[A-Za-z0-9._-]+"
    r"|\\\\[^\\/]+[\\/]users[\\/][A-Za-z0-9._-]+"
    r"|/(?:Users|home)/[A-Za-z0-9._-]+"
    r"|/root(?:[\\/]|$)",
    re.IGNORECASE,
)
TOKEN = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}"
    r"|AIza[A-Za-z0-9_-]{20,}|(?i:Bearer)\s+[A-Za-z0-9\-._~+/]{20,}={0,2}"
    r"|xox[baprs]-[A-Za-z0-9-]{20,}|AKIA[0-9A-Z]{16}|npm_[A-Za-z0-9]{20,}"
)
PRIVATE_KEY = re.compile(
    r"-----BEGIN (?:(?:OPENSSH |RSA |EC |ENCRYPTED |DSA )?PRIVATE KEY|PGP PRIVATE[ ]KEY BLOCK)-----"
)
SURROGATE = re.compile("[\ud800-\udfff]")
RFC3339 = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt][0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?(?:[Zz]|[+-][0-9]{2}:[0-9]{2})"
)
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def _unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate_json_key")
    return result


def _reject_constant(value: str) -> None:
    raise ValueError("non_finite_json_number")


def load_object(path: Path, max_bytes: int) -> dict[str, Any]:
    """大きすぎる入力、重複したキー、NaN や Infinity、object 以外を拒否して読む。"""
    with path.open("rb") as stream:
        raw = stream.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError("input_too_large")
    value = json.loads(
        raw.decode("utf-8"), object_pairs_hook=_unique_keys, parse_constant=_reject_constant
    )
    if not isinstance(value, dict):
        raise ValueError("input must be a JSON object")
    return value


def load_schema(name: str) -> dict[str, Any]:
    return json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_type(value: Any, name: str) -> bool:
    if name == "number":
        return _is_number(value)
    if name == "integer":
        return _is_number(value) and (isinstance(value, int) or value.is_integer())
    return isinstance(value, TYPES[name])


def _equal(left: Any, right: Any) -> bool:
    return isinstance(left, bool) == isinstance(right, bool) and left == right


def _comparable(value: Any) -> Any:
    """True と 1 を区別したまま集合に入れられる形にする。"""
    if isinstance(value, dict):
        return dict, frozenset((key, _comparable(item)) for key, item in value.items())
    if isinstance(value, list):
        return list, tuple(map(_comparable, value))
    return isinstance(value, bool), value


def _keyword_ok(keyword: str, rule: Any, schema: dict[str, Any], value: Any) -> bool:
    """子に降りない語を判定する。対象の型でない値には、JSON Schema の決まりどおり適用しない。"""
    if keyword == "type":
        return any(_is_type(value, name) for name in ([rule] if isinstance(rule, str) else rule))
    if keyword == "const":
        return _equal(value, rule)
    if keyword == "enum":
        return any(_equal(value, item) for item in rule)
    if keyword in ("anyOf", "oneOf"):
        matched = sum(is_valid(item, value) for item in rule)
        return matched == 1 or (matched > 1 and keyword == "anyOf")
    if isinstance(value, str):
        if keyword == "pattern":
            return re.search(rule, value) is not None
        if keyword in ("minLength", "maxLength"):
            return len(value) >= rule if keyword == "minLength" else len(value) <= rule
    if isinstance(value, list):
        if keyword in ("minItems", "maxItems"):
            return len(value) >= rule if keyword == "minItems" else len(value) <= rule
        if keyword == "uniqueItems":
            return not rule or len(set(map(_comparable, value))) == len(value)
    if isinstance(value, dict) and keyword == "additionalProperties" and rule is False:
        return value.keys() <= schema.get("properties", {}).keys()
    if _is_number(value):
        if keyword == "minimum":
            return value >= rule
        if keyword == "exclusiveMinimum":
            return value > rule
        if keyword == "maximum":
            return value <= rule
    return True


def _children(schema: dict[str, Any], value: Any) -> Iterator[tuple[Any, dict[str, Any], Any]]:
    if isinstance(value, dict):
        known = schema.get("properties", {})
        extra = schema.get("additionalProperties")
        for key, item in value.items():
            rule = known.get(key, extra)
            if isinstance(rule, dict):
                yield key, rule, item
    elif isinstance(value, list) and "items" in schema:
        for index, item in enumerate(value):
            yield index, schema["items"], item


def _violations(schema: dict[str, Any], value: Any, path: tuple = ()) -> Iterator[tuple[tuple, str]]:
    for keyword, rule in schema.items():
        if keyword == "required":
            if isinstance(value, dict):
                yield from ((path, keyword) for key in rule if key not in value)
        elif not _keyword_ok(keyword, rule, schema, value):
            yield path, keyword
    for key, rule, item in _children(schema, value):
        yield from _violations(rule, item, (*path, key))


def is_valid(schema: dict[str, Any], value: Any) -> bool:
    return next(_violations(schema, value), None) is None


def schema_errors(schema: dict[str, Any], value: Any) -> list[str]:
    ordered = sorted(_violations(schema, value), key=lambda item: item[0])
    return [f"{'/'.join(map(str, path)) or '<root>'}: invalid {keyword}" for path, keyword in ordered]


def iter_strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from iter_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from iter_strings(item)


def has_personal_path(value: Any) -> bool:
    return any(PERSONAL_PATH.search(text) for text in iter_strings(value))


def has_token(value: Any) -> bool:
    return TOKEN.search(json.dumps(value)) is not None


def has_private_key(value: Any) -> bool:
    return PRIVATE_KEY.search(json.dumps(value)) is not None


def has_surrogate(value: Any) -> bool:
    return any(SURROGATE.search(text) for text in iter_strings(value))


def is_json_value(value: Any) -> bool:
    try:
        json.dumps(value, allow_nan=False)
    except (TypeError, ValueError):
        return False
    return True


def is_rfc3339(text: str) -> bool:
    """時差つきの RFC 3339 の日時か。"""
    if not RFC3339.fullmatch(text):
        return False
    try:
        datetime.fromisoformat(text.upper().replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def packet_errors(schema_name: str, packet: dict[str, Any], *, private_key: bool = True) -> list[str]:
    """schema の違反に、個人のパスと秘密らしい値の検査を足す。"""
    errors = schema_errors(load_schema(schema_name), packet)
    if not is_json_value(packet):
        return [*errors, "<root>: invalid JSON value"]
    if has_personal_path(packet):
        errors.append("<root>: personal path is not allowed")
    if has_token(packet) or (private_key and has_private_key(packet)):
        errors.append("<root>: secret-like content is not allowed")
    return errors
