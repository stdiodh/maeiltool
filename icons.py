"""도구 아이콘: assets/icons.svg의 선 아이콘 (이모지는 기기마다 모양이 달라 직접 그린 아이콘으로 통일)"""
import re, hashlib, pathlib

SPRITE = pathlib.Path(__file__).parent / "assets" / "icons.svg"
_raw = SPRITE.read_bytes()
ICONS = set(re.findall(r'<symbol id="i-([\w-]+)"', _raw.decode()))
HREF = f"/assets/icons.svg?v={hashlib.md5(_raw).hexdigest()[:8]}"
ALIAS = {"days": "dday", "split": "dutch"}   # 영문판 이름이 다른 같은 도구

def ikey(t):
    s = t.get("base_slug", t["slug"]).removeprefix("en-")
    s = ALIAS.get(s, s)
    assert s in ICONS, f"icons.svg에 i-{s} 아이콘이 없습니다"
    return s

def svg(t, cls="ci"):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} aria-hidden="true" focusable="false"><use href="{HREF}#i-{ikey(t)}"/></svg>'
