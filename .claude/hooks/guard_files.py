#!/usr/bin/env python3
"""PreToolUse 훅: 광고·소유 확인·비밀값 파일을 고치기 전에 한 번 묻습니다."""
import json
import os
import sys

AD_MARKS = ("def ad(", 'ad("', "ad('", "ADSENSE", "adsbygoogle", "tool_page")
SECRETS = {"data/challenge.key", "data/games.db", "data/exclude_ips.txt", "data/name_block.txt", ".env"}


def edit_text(tool, ti):
    if tool == "Write":
        return ti.get("content", "")
    if tool == "MultiEdit":
        return "".join(e.get("old_string", "") + e.get("new_string", "") for e in ti.get("edits", []))
    return ti.get("old_string", "") + ti.get("new_string", "")


def reason(rel, tool, ti):
    if rel == "config.py":
        return "config.py에는 광고 ID, VALUE_PAGES, 소유 확인 코드가 있습니다 (애드센스 재검토 중)."
    if rel == "build.py" and any(m in edit_text(tool, ti) for m in AD_MARKS):
        return "광고 코드·자리를 건드리는 수정입니다 (애드센스 재검토 중)."
    if rel.startswith("verify/"):
        return "검색엔진 소유 확인 파일입니다. 지우거나 바꾸면 소유 확인이 풀립니다."
    if rel in SECRETS or rel.endswith(".pem"):
        return "운영 비밀값·기록 파일입니다."
    return None


def main():
    data = json.load(sys.stdin)
    ti = data.get("tool_input", {}) or {}
    path = ti.get("file_path", "")
    if not path:
        return
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    rel = os.path.relpath(os.path.realpath(path), os.path.realpath(root)).replace(os.sep, "/")
    r = reason(rel, data.get("tool_name", ""), ti)
    if r:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": "ask",
                                                 "permissionDecisionReason": r}}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
