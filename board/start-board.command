#!/bin/zsh
# 進捗の窓を開く（Mac）。ログイン項目に入れておくと、再起動のあと自動で開く。
cd "$(dirname "$0")"
git pull --ff-only -q
[ -d .venv ] || { python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt; }
exec .venv/bin/python board.py
