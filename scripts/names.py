"""랭킹 닉네임 확인·막기 (운영자용, 맥 미니에서 실행)

오늘 랭킹에 오른 이름 보기 (걸러진 이름은 ✕ 표시):
    .venv/bin/python scripts/names.py
며칠 전까지 보기:
    .venv/bin/python scripts/names.py 3
말 막기 (그 말이 들어간 이름은 랭킹에 '숨긴 이름'으로 바로 바뀌고, 새로 쓸 수도 없음):
    .venv/bin/python scripts/names.py block 바보
막은 말 풀기 / 막은 말 목록:
    .venv/bin/python scripts/names.py unblock 바보
    .venv/bin/python scripts/names.py blocked

막은 말은 data/name_block.txt에 한 줄씩 들어갑니다 (공개 저장소에는 올라가지 않음). 서버를 다시 켤 필요는 없습니다.
기록 자체는 지우지 않으므로 점수와 순위는 그대로 남고, 이름만 가려집니다.
"""
import sys, pathlib, sqlite3, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import namefilter

KST = datetime.timezone(datetime.timedelta(hours=9))
GAMES = {"make10": "10 만들기", "sudoku-easy": "스도쿠 쉬움", "sudoku-normal": "스도쿠 보통", "sudoku-hard": "스도쿠 어려움"}

def words():
    f = namefilter.BLOCK_FILE
    return [w for w in (f.read_text(encoding="utf-8").splitlines() if f.exists() else []) if w.strip()]

def save(ws):
    namefilter.BLOCK_FILE.parent.mkdir(exist_ok=True)
    namefilter.BLOCK_FILE.write_text("".join(w + "\n" for w in ws), encoding="utf-8")

def show(days):
    db = ROOT / "data" / "games.db"
    if not db.exists(): print("아직 랭킹 기록이 없습니다."); return
    since = (datetime.datetime.now(KST) - datetime.timedelta(days=days - 1)).strftime("%Y%m%d")
    c = sqlite3.connect(db)
    rows = c.execute("SELECT day, g, name, COUNT(*) FROM scores WHERE day>=? GROUP BY day, g, name ORDER BY day DESC, g, name", (since,)).fetchall()
    if not rows: print("이 기간에 오른 이름이 없습니다."); return
    bad = 0
    for day, g, name, n in rows:
        ok, why = namefilter.check(name)
        mark = "  " if ok else "✕ "
        bad += not ok
        print(f"{mark}{day}  {GAMES.get(g, g):<8}  {name}" + (f"  ({n}개 기기)" if n > 1 else "") + ("" if ok else f"  → 랭킹에 '{namefilter.HIDDEN}'으로 보임"))
    print(f"\n이름 {len(rows)}개 중 가려진 것 {bad}개")

args = sys.argv[1:]
if not args or args[0].isdigit():
    show(int(args[0]) if args else 1)
elif args[0] == "blocked":
    print("\n".join(words()) or "따로 막은 말이 없습니다.")
elif args[0] in ("block", "unblock") and len(args) >= 2:
    w = " ".join(args[1:]).strip()
    ws = words()
    if args[0] == "block":
        if w in ws: print(f"'{w}'은(는) 이미 막혀 있습니다.")
        else: save(ws + [w]); print(f"'{w}'을(를) 막았습니다. 이 말이 들어간 이름은 랭킹에서 바로 가려집니다.")
    else:
        if w not in ws: print(f"'{w}'은(는) 따로 막은 말에 없습니다. 기본 목록에 있는 말은 core/namefilter.py에서 고칩니다.")
        else: save([x for x in ws if x != w]); print(f"'{w}'을(를) 풀었습니다.")
else:
    print(__doc__)
