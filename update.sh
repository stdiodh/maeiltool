#!/bin/zsh
# 매일 실행: 환율을 받고 사이트를 다시 만듭니다. 환율 받기에 실패해도 어제 데이터로 다시 만듭니다.
cd "$(dirname "$0")"
date
# 랭킹 DB와 서명 키 사본. 키를 잃으면 이어받기 비밀번호가 모두 안 맞게 됨. 닉네임이 오래 남지 않게 7일만 둠
(umask 077 && mkdir -p backups &&
 /usr/bin/sqlite3 data/games.db ".backup 'backups/games-$(date +%F).db'" &&
 cp data/challenge.key backups/challenge.key &&
 find backups -name 'games-*.db' -mtime +7 -delete) || echo "백업 실패"
/opt/homebrew/bin/python3 fetch_rates.py || echo "환율 받기 실패"
.venv/bin/python build.py
