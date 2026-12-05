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

# 도구마다 어울리는 색 (site.css의 [data-c=...]에 라이트·다크 색 짝이 있음)
HUE = {
    "salary": "green", "loan": "indigo", "savings": "amber", "severance": "orange", "rent": "teal", "vat": "slate",
    "age": "pink", "dday": "rose", "wage": "sky", "percent": "violet", "dutch": "orange", "unit": "amber",
    "pyeong": "teal", "bmi": "green", "leave": "sky", "counter": "blue", "ladder": "orange", "random": "violet",
    "roulette": "rose", "qr": "slate", "timer": "red", "reaction": "amber", "typing": "indigo", "meme": "pink",
    "image": "teal", "pdf": "red", "gif": "violet", "make10": "blue", "sort": "teal", "blocks": "orange",
    "merge": "amber", "sudoku": "indigo", "compound": "green", "rates": "sky", "salary-table": "green",
}
assert ICONS <= set(HUE), f"색이 없는 아이콘: {ICONS - set(HUE)}"

def hue(t):
    return HUE[ikey(t)]

def svg(t, cls="ci"):
    c = f' class="{cls}" data-c="{hue(t)}"' if cls else ""
    return f'<svg{c} aria-hidden="true" focusable="false"><use href="{HREF}#i-{ikey(t)}"/></svg>'
