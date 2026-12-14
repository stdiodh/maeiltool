#!/bin/bash
# 수정한 파일의 문법만 봅니다. 빌드는 하지 않습니다 (빌드는 곧 운영 반영).
f=$(python3 -c 'import sys,json; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))')
case "$f" in
  *.py) out=$(python3 -m py_compile "$f" 2>&1) || { echo "문법 오류: $out" >&2; exit 2; } ;;
  *.js) command -v node >/dev/null 2>&1 || exit 0
        out=$(node --check "$f" 2>&1) || { echo "문법 오류: $out" >&2; exit 2; } ;;
esac
exit 0
