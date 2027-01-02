# 変更の提案について

FDE の開発は終了しました。機能の追加は受け付けていません。

個人情報や機密情報が載っているのを見つけた時は、[SECURITY.md](SECURITY.md) の方法で知らせてください。

判断の決まりは [Wiki の目次](docs/wiki/index.md)から、要るページだけを読んでください。

手元で確かめる時は、次を動かします。

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m scripts.fde_workflow_check --json
python -m scripts.fde_route_failure_check --json
```
