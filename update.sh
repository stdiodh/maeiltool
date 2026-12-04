#!/bin/zsh
# 매일 실행: 환율을 받고 사이트를 다시 만듭니다. 환율 받기에 실패해도 어제 데이터로 다시 만듭니다.
cd "$(dirname "$0")"
date
/opt/homebrew/bin/python3 fetch_rates.py || echo "환율 받기 실패"
.venv/bin/python build.py
