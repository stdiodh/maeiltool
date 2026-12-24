#!/bin/zsh
# 모든 확인을 한 번에: scripts/check.sh (사이트를 다시 만들거나 서버를 건드리지 않음)
cd "$(dirname "$0")/.."
fail=0
run() { out=$("$@" 2>&1) && echo "통과  ${@[-1]}" || { echo "실패  ${@[-1]}"; echo "$out" | tail -30; fail=1 } }
for f in assets/*.js sw.js; do node --check $f || fail=1; done
for f in scripts/check_*.js; do run node $f; done
run python3 -m unittest tests/test_structure.py
run python3 -m unittest tests/test_server.py
exit $fail
