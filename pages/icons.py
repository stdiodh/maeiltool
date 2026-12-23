"""도구 아이콘: assets/icons.svg의 선 아이콘 (이모지는 기기마다 모양이 달라 직접 그린 아이콘으로 통일)"""
import re, hashlib, pathlib

SPRITE = pathlib.Path(__file__).resolve().parent.parent / "assets" / "icons.svg"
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
    "salary": "green", "payday": "teal", "deadline": "rose", "loan": "indigo", "savings": "amber", "severance": "orange", "unemp": "violet", "yearend": "blue", "rent": "teal", "vat": "slate", "payslip": "green", "joboffer": "indigo",
    "age": "pink", "dday": "rose", "wage": "sky", "percent": "violet", "dutch": "orange", "unit": "amber",
    "pyeong": "teal", "bmi": "green", "leave": "sky", "counter": "blue", "ladder": "orange", "seats": "green", "random": "sky",
    "roulette": "violet", "qr": "slate", "timer": "red", "reaction": "red", "typing": "blue", "meme": "pink",
    "image": "teal", "pdf": "red", "gif": "violet", "make10": "blue", "sort": "teal", "blocks": "orange",
    "merge": "amber", "sudoku": "indigo", "nono": "violet", "onestroke": "green", "match": "pink", "words": "sky", "jamo": "teal", "tiles": "slate", "compound": "green", "rates": "sky", "salary-table": "green", "gpa": "indigo", "resize": "sky", "convert": "amber", "pdfsplit": "rose", "quote": "blue", "electric": "amber", "fuel": "orange", "worldtime": "sky", "sleep": "indigo",
}
assert ICONS <= set(HUE), f"색이 없는 아이콘: {ICONS - set(HUE)}"

# 게임·놀이: 색을 꽉 채운 앱 아이콘 모양 (scripts/make_icons.py의 play)
PLAY = {"make10", "sort", "blocks", "merge", "sudoku", "nono", "onestroke", "match", "words", "jamo", "tiles", "reaction", "typing", "ladder", "seats", "roulette", "random", "meme"}

def hue(t):
    return HUE[ikey(t)]

def attrs(t):
    """타일·칩에 붙이는 색 표시: data-c(색), 게임·놀이면 data-p"""
    return f'data-c="{hue(t)}"' + (' data-p' if ikey(t) in PLAY else "")

def svg(t, cls="ci"):
    c = f' class="{cls}" {attrs(t)}' if cls else ""
    return f'<svg{c} aria-hidden="true" focusable="false"><use href="{HREF}#i-{ikey(t)}"/></svg>'
