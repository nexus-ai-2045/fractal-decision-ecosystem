"""文書のリンク切れと、Wiki の目次からの抜けを止める。"""
import re

from samples import ROOT

WIKI = ROOT / "docs" / "wiki"
LINK = re.compile(r"\]\(([^)\s]+)\)")


def test_relative_links_exist():
    broken = []
    for path in [*ROOT.glob("*.md"), *ROOT.glob("docs/**/*.md"), *ROOT.glob("decisions/*.md")]:
        for target in LINK.findall(path.read_text(encoding="utf-8")):
            target = target.split("#")[0]
            if target and "://" not in target and not target.startswith("mailto:"):
                if not (path.parent / target).exists():
                    broken.append(f"{path.relative_to(ROOT)}: {target}")
    assert broken == []


def test_every_wiki_page_is_reached_in_two_steps():
    top = (WIKI / "index.md").read_text(encoding="utf-8")
    areas = re.findall(r"^\| .+ \| \[.+\]\((index-[a-z]+)\.md\) \|$", top, re.M)
    assert sorted(areas) == sorted(path.stem for path in WIKI.glob("index-*.md"))

    rows = []
    for area in areas:
        text = (WIKI / f"{area}.md").read_text(encoding="utf-8")
        rows += re.findall(r"^\| (.+) \| \[([a-z0-9-]+)\]\(\2\.md\) \|$", text, re.M)
    pages = {path.stem: path for path in WIKI.glob("*.md") if not path.stem.startswith("index")}
    assert sorted(name for _, name in rows) == sorted(pages)

    for when, name in rows:
        head = re.match(
            r"---\nname: (.+)\ndescription: (.+)\nrelated: \[(.*)\]\n---\n",
            pages[name].read_text(encoding="utf-8"),
        )
        assert head, name
        assert (head[1], head[2]) == (name, when)
        assert set(head[3].split(", ")) <= set(pages), name
