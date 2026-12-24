"""랭킹 DB(data/games.db): 점수 저장, 순위, 도장 세기, 하루 1위 세기."""
import contextlib, datetime, sqlite3, threading
from api.common import KST, ROOT, kst_day
from core import dailyset, namefilter
from core.playlimits import PZ_MIN

# 모두가 같은 날 같은 판을 받고, 점수 대신 '어디를 묶었는지'를 받아 서버가 같은 판에서 다시 계산함 (점수 숫자를 고쳐 보내도 소용없음)
GAMES_DB = ROOT / "data" / "games.db"
KEEP_DAYS = 30            # 랭킹은 최근 30일만 보관 (기기당 하루 한 줄, 그보다 오래된 날은 자동 삭제)
DAY_CAP = 20000           # 하루 기록 수 상한 (넘으면 그날 꼴찌보다 높은 점수만 들어감)
_pruned = [""]
db_lock = threading.RLock()   # save_score가 잠근 채로 ranking을 부르므로 같은 스레드는 다시 잠글 수 있어야 함

def _open():
    c = sqlite3.connect(GAMES_DB, timeout=5)
    c.execute("CREATE TABLE IF NOT EXISTS scores (g TEXT, day TEXT, dev TEXT, name TEXT, score INTEGER, t INTEGER, PRIMARY KEY (g, day, dev))")
    c.execute("CREATE INDEX IF NOT EXISTS by_rank ON scores (g, day, score DESC, t)")
    # 올해 최고 기록: 게임·해·기기마다 한 줄 (가장 좋은 기록만). 1월 1일(한국 시간)에 지난해 것을 지움
    c.execute("CREATE TABLE IF NOT EXISTS yearly (g TEXT, year TEXT, dev TEXT, name TEXT, score INTEGER, t INTEGER, PRIMARY KEY (g, year, dev))")
    c.execute("CREATE INDEX IF NOT EXISTS by_year ON yearly (g, year, score, t)")
    # 도장: 오늘의 도전 3개를 모두 랭킹에 올린 날을 기기마다 셈 (랭킹 닉네임 옆 칭호 배지). 기기마다 한 줄
    c.execute("CREATE TABLE IF NOT EXISTS stamps (dev TEXT PRIMARY KEY, n INTEGER, last TEXT, run INTEGER)")
    # 이어받기 코드: 코드 하나에 기기 번호 하나와 이 기기에 쌓인 도장 날짜. 개인정보는 없음
    c.execute("CREATE TABLE IF NOT EXISTS codes (code TEXT PRIMARY KEY, dev TEXT UNIQUE, days TEXT, t INTEGER)")
    if not _pruned[0]:   # 희귀 칭호용 칸 (best: 가장 길게 이어 간 날 수, wins: 하루를 1위로 마친 날 수, wlast: 마지막으로 센 날)
        have = {r[1] for r in c.execute("PRAGMA table_info(stamps)")}
        for col, typ in (("best", "INTEGER DEFAULT 0"), ("wins", "INTEGER DEFAULT 0"), ("wlast", "TEXT DEFAULT ''")):
            if col not in have: c.execute(f"ALTER TABLE stamps ADD COLUMN {col} {typ}")
        # 이어받기 코드 비밀번호(4자리, 서버 키로 감싼 값만 저장)와 틀린 횟수·마지막으로 틀린 때
        have = {r[1] for r in c.execute("PRAGMA table_info(codes)")}
        for col, typ in (("pin", "TEXT DEFAULT ''"), ("fails", "INTEGER DEFAULT 0"), ("flast", "INTEGER DEFAULT 0")):
            if col not in have: c.execute(f"ALTER TABLE codes ADD COLUMN {col} {typ}")
        c.execute("UPDATE stamps SET best = run WHERE IFNULL(best, 0) < run")
    today = kst_day()
    if _pruned[0] != today:   # 하루 한 번 오래된 기록 정리, 어제 1위 세기
        _pruned[0] = today
        crown(c, (datetime.datetime.now(KST) - datetime.timedelta(days=1)).strftime("%Y%m%d"))
        cut = (datetime.datetime.now(KST) - datetime.timedelta(days=KEEP_DAYS)).strftime("%Y%m%d")
        n = c.execute("DELETE FROM scores WHERE day < ?", (cut,)).rowcount + c.execute("DELETE FROM yearly WHERE year < ?", (today[:4],)).rowcount
        if n: c.commit(); c.execute("VACUUM")
    return c

@contextlib.contextmanager
def db():
    """with db_lock, db() as c: 끝나면 저장하고(오류면 되돌리고) 연결을 닫음"""
    c = _open()
    try:
        with c: yield c
    finally:
        c.close()
def save_score(g, day, dev, name, score, now):
    """기기당 하루 한 줄: 더 좋은 기록일 때만 바꾸고, 이름은 늘 새 것으로. 하루 상한을 넘으면 꼴찌보다 좋은 기록만 받음"""
    asc = is_asc(g)
    better = (lambda a, b: a < b) if asc else (lambda a, b: a > b)
    GAMES_DB.parent.mkdir(exist_ok=True)
    with db_lock, db() as c:
        row = c.execute("SELECT score FROM scores WHERE g=? AND day=? AND dev=?", (g, day, dev)).fetchone()
        if not row and c.execute("SELECT COUNT(*) FROM scores WHERE g=? AND day=?", (g, day)).fetchone()[0] >= DAY_CAP:
            worst = c.execute(f"SELECT {'MAX' if asc else 'MIN'}(score) FROM scores WHERE g=? AND day=?", (g, day)).fetchone()[0]
            if not better(score, worst): return ranking(g, day, None) | {"full": True}
            c.execute(f"DELETE FROM scores WHERE rowid = (SELECT rowid FROM scores WHERE g=? AND day=? ORDER BY score {'DESC' if asc else 'ASC'}, t DESC LIMIT 1)", (g, day))
        if not row or better(score, row[0]):
            c.execute("INSERT OR REPLACE INTO scores VALUES (?,?,?,?,?,?)", (g, day, dev, name, score, int(now * 1000)))
        else:
            c.execute("UPDATE scores SET name=? WHERE g=? AND day=? AND dev=?", (name, g, day, dev))
        y = c.execute("SELECT score FROM yearly WHERE g=? AND year=? AND dev=?", (g, day[:4], dev)).fetchone()
        if g == "sort": pass   # 색 정렬의 올해 기록은 최고 단계 (stage_post)
        elif not y or better(score, y[0]):
            c.execute("INSERT OR REPLACE INTO yearly VALUES (?,?,?,?,?,?)", (g, day[:4], dev, name, score, int(now * 1000)))
        else:
            c.execute("UPDATE yearly SET name=? WHERE g=? AND year=? AND dev=?", (name, g, day[:4], dev))
        stamp_check(c, day, dev)
    return ranking(g, day, dev)

CROWN_MIN = 3   # 참가자가 이보다 적은 판의 1위는 '그날의 정상'으로 세지 않음

def crown(c, day):
    """지난 날(자정에 마감된 판)의 게임마다 1위 기기에 '1위로 마친 날'을 하루 한 번 더함. 여러 번 불려도 wlast로 한 번만 셈"""
    wins = set()
    for (g,) in c.execute("SELECT DISTINCT g FROM scores WHERE day=?", (day,)).fetchall():
        if c.execute("SELECT COUNT(*) FROM scores WHERE g=? AND day=?", (g, day)).fetchone()[0] < CROWN_MIN: continue
        top = c.execute(f"SELECT dev FROM scores WHERE g=? AND day=? ORDER BY score {'ASC' if is_asc(g) else 'DESC'}, t ASC LIMIT 1", (g, day)).fetchone()
        if top: wins.add(top[0])
    for dev in wins:
        c.execute("INSERT INTO stamps (dev, n, last, run, best, wins, wlast) VALUES (?, 0, '', 0, 0, 1, ?) "
                  "ON CONFLICT(dev) DO UPDATE SET wins = wins + 1, wlast = excluded.wlast WHERE wlast < excluded.wlast", (dev, day))
    if wins: c.commit()

def rare(best, wins):
    """희귀 칭호 표시 글자: f = 14일 연속 도장(꺼지지 않는 불꽃), c = 하루를 1위로 마침(그날의 정상)"""
    return ("f" if (best or 0) >= dailyset.FLAME else "") + ("c" if (wins or 0) >= 1 else "")

def stamp_check(c, day, dev):
    """오늘의 도전 3개가 모두 이 기기의 오늘 랭킹에 있으면 오늘 도장 (하루 한 번)"""
    if day != kst_day(): return
    have = [g for (g,) in c.execute("SELECT g FROM scores WHERE day=? AND dev=?", (day, dev))]
    if not all(any(dailyset.matches(k, g) for g in have) for k in dailyset.picks(day)): return
    row = c.execute("SELECT n, last, run FROM stamps WHERE dev=?", (dev,)).fetchone()
    if row and row[1] == day: return
    prev = (datetime.datetime.strptime(day, "%Y%m%d") - datetime.timedelta(days=1)).strftime("%Y%m%d")
    n, run = (row[0] + 1, row[2] + 1 if row[1] == prev else 1) if row else (1, 1)
    c.execute("INSERT INTO stamps (dev, n, last, run, best) VALUES (?,?,?,?,?) "
              "ON CONFLICT(dev) DO UPDATE SET n=excluded.n, last=excluded.last, run=excluded.run, best=max(IFNULL(best, 0), excluded.run)", (dev, n, day, run, run))

def is_asc(g):
    # 스도쿠는 시간, 색 정렬은 옮긴 횟수, 반응속도는 ms가 적을수록 위
    return g.startswith("sudoku") or g in ("sort", "reaction", "jamo") or g in PZ_MIN

def ranking(g, day, dev=None):
    asc = is_asc(g)
    with db_lock, db() as c:
        top = c.execute(f"SELECT s.name, s.score, st.n, st.best, st.wins FROM scores s LEFT JOIN stamps st ON st.dev = s.dev WHERE s.g=? AND s.day=? ORDER BY s.score {'ASC' if asc else 'DESC'}, s.t ASC LIMIT 50", (g, day)).fetchall()
        total = c.execute("SELECT COUNT(*) FROM scores WHERE g=? AND day=?", (g, day)).fetchone()[0]
        me = None
        if dev:
            row = c.execute("SELECT score, t, name FROM scores WHERE g=? AND day=? AND dev=?", (g, day, dev)).fetchone()
            if row:
                ahead = c.execute(f"SELECT COUNT(*) FROM scores WHERE g=? AND day=? AND (score{'<' if asc else '>'}? OR (score=? AND t<?))", (g, day, row[0], row[0], row[1])).fetchone()[0]
                me = {"rank": ahead + 1, "score": row[0], "name": namefilter.shown(row[2])}
        prev = (datetime.datetime.strptime(day, "%Y%m%d") - datetime.timedelta(days=1)).strftime("%Y%m%d")
        y = c.execute(f"SELECT name, score FROM scores WHERE g=? AND day=? ORDER BY score {'ASC' if asc else 'DESC'}, t ASC LIMIT 1", (g, prev)).fetchone()
        # 올해 최고 기록. 색 정렬은 판이 사람마다 다른 자유 플레이에서 가장 높이 깬 단계 (확인된 것만)
        yg, yasc = ("sort-stage", False) if g == "sort" else (g, asc)
        yr, order = day[:4], f"score {'ASC' if yasc else 'DESC'}, t ASC"
        ytop = c.execute(f"SELECT y.name, y.score, st.n, st.best, st.wins FROM yearly y LEFT JOIN stamps st ON st.dev = y.dev WHERE y.g=? AND y.year=? ORDER BY y.{order.replace(', t', ', y.t')} LIMIT 10", (yg, yr)).fetchall()
        yme = None
        if dev:
            row = c.execute("SELECT score, t FROM yearly WHERE g=? AND year=? AND dev=?", (yg, yr, dev)).fetchone()
            if row:
                ahead = c.execute(f"SELECT COUNT(*) FROM yearly WHERE g=? AND year=? AND (score{'<' if yasc else '>'}? OR (score=? AND t<?))", (yg, yr, row[0], row[0], row[1])).fetchone()[0]
                yme = {"rank": ahead + 1, "score": row[0]}
    # 지금 기준(운영자가 나중에 막은 말 포함)에 걸리는 예전 이름은 '숨긴 이름'으로 보여 줌
    sh = namefilter.shown
    bt = lambda n, s, k, bs, w: {"n": sh(n), "s": s} | ({"b": dailyset.tier(k)} if dailyset.tier(k) else {}) | ({"r": rare(bs, w)} if rare(bs, w) else {})
    return {"day": day, "top": [bt(*x) for x in top], "total": total, "me": me, "yday": {"n": sh(y[0]), "s": y[1]} if y else None,
            "year": {"y": yr, "top": [bt(*x) for x in ytop], "me": yme, "lv": g == "sort"}, "asc": asc}
