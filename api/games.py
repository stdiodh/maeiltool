"""게임 API: 오늘의 판을 내려 주고, 낸 수를 core/로 다시 두어 확인한 점수만 랭킹에 올림. 게임마다 <게임>_post 하나."""
import collections, datetime, functools, json, random, re, threading, time, urllib.parse
from api.common import ORIGINS, client_ip, kst_day, over_limit
from api.ranking import GAMES_DB, db_lock, db, ranking, save_score
from api.sign import dev_ok, keyed, read_start, start_token
from core import daily_games, jamo, make10, namefilter, puzzles, sudoku, typing_texts
from core.playlimits import JM_MIN, PL_GAMES, PL_MAX, PZ_MAX, PZ_MIN, RX_MAX, RX_MIN, SD_DIFFS, SD_MAX

RANK_HOURLY = 40
_rank_ips = collections.defaultdict(list)

def m10_seed(day):
    return keyed(f"make10|{day}")

def pl_seed(g, day):
    return int.from_bytes(keyed(f"{g}|{day}")[:4], "big")

def pl_score(g, day, moves):
    seed = pl_seed(g, day)
    if g == "merge": return daily_games.mg_replay(seed, moves)
    if g == "blocks": return daily_games.bl_replay(seed, moves)
    if g == "tiles": return daily_games.tt_replay(seed, moves)
    return daily_games.st_replay(daily_games.st_board(seed), moves)

def pl_moves(moves):
    # 한 수에 몇 글자인지 게임마다 다르므로, 시간 검사에 쓸 대략의 수 개수
    return len(re.findall(r"[a-l]{2}|[0-2][0-7][0-7]|[A-Za-z]", moves))
# ---- 오늘의 퍼즐 (네모 로직 등): 서버가 오늘의 판을 내려 주고, 다 푼 답과 걸린 시간(초)을 확인. 빠를수록 위 ----
@functools.lru_cache(maxsize=8)
def pz_board(g, day):
    seed = pl_seed(g, day)
    if g == "nono": return puzzles.nn_make(seed, 10)
    if g == "stroke": return puzzles.st_daily(seed)
    if g.startswith("words-"): return puzzles.ws_daily(seed, g[6:])

def pz_public(g, b, day=""):
    # 브라우저에 보내는 것: 답은 빼고 힌트만 (네모 로직은 하트 규칙이 시작된 판부터 답도 보냄: 틀린 칸을 바로 알려 주려고)
    if g == "nono": return {"n": b["n"], "rows": b["rows"], "cols": b["cols"]} | ({"sol": b["sol"], "lives": puzzles.NN_LIVES, "pen": puzzles.NN_PEN} if day >= puzzles.NN_LIFE_DAY else {})
    if g == "stroke": return {"boards": [{k: x[k] for k in ("w", "h", "walls", "start")} for x in b]}
    if g.startswith("words-"): return b   # 낱말 목록은 보여 주는 문제라 그대로 (자리는 알려 주지 않음)

def pz_check(g, b, ans):
    if g == "nono": return isinstance(ans, str) and ans == b["sol"]
    if g == "stroke": return isinstance(ans, list) and len(ans) == len(b) and all(puzzles.st_check(x, a) for x, a in zip(b, ans))
    if g.startswith("words-"): return puzzles.ws_check(b, ans)
    return False

# ---- 오늘의 낱말: 답은 서버만 알고, 낸 낱말 목록을 받을 때마다 색을 매겨 돌려줌 (기록은 브라우저가 들고 다님) ----
def jm_word(day):
    return jamo.pick(int.from_bytes(keyed("jamo|order")[:4], "big"), day)

def jm_show(x):
    return {"w": x[0], "m": x[1], "e": x[2]}

# ---- 짝 맞추기: 랭킹 판(20장)은 시작할 때마다 서버가 따로 섞고, 카드는 한 장씩 뒤집을 때만 알려 줌.
# 화면 코드를 들여다봐도 답을 알 수 없고, 뒤집은 횟수는 서버가 셈. 점수 = 맞춘 시도 횟수 × 1000 + 초 (적을수록 위)
MT_N = 20
MT_HOURLY = 60   # 한 사람(IP)이 한 시간에 새로 여는 판 수 (판 3,000개 자리를 혼자 채우지 못하게)
_mt_ips = collections.defaultdict(list)
_mt, _mt_lock = {}, threading.Lock()   # 시작 표 → {"f": 카드 그림 번호들, "open": 먼저 뒤집은 칸, "got": 맞춘 칸, "moves": 두 장씩 뒤집은 횟수, "at": 마지막 손댄 시각}

def mt_state(tok, now):
    # 처음 뒤집을 때 그 시작 표로 판을 섞어 만듦. 4시간 지난 판은 지움 (메모리에만 둠, 서버를 다시 켜면 사라짐)
    if not read_start("match", tok): return None
    with _mt_lock:
        st = _mt.get(tok)
        if st: st["at"] = now; return st
        if len(_mt) > 3000:
            for k in [k for k, v in _mt.items() if now - v["at"] > PZ_MAX]: del _mt[k]
            if len(_mt) > 3000: return None
        f = list(range(MT_N // 2)) * 2
        random.Random(keyed(f"match|{tok}")).shuffle(f)
        st = _mt[tok] = {"f": f, "open": None, "got": set(), "moves": 0, "at": now}
        return st

def mt_flip(st, i):
    with _mt_lock:
        f = st["f"]
        if i in st["got"]: return {"e": "got"}
        a = st["open"]
        if a is None or a == i: st["open"] = i; return {"f": f[i]}
        st["open"] = None; st["moves"] += 1
        hit = f[a] == f[i]
        if hit: st["got"] |= {a, i}
        return {"f": f[i], "m": int(hit), "moves": st["moves"], "done": len(st["got"]) == MT_N}

# ---- 반응속도 오늘의 랭킹: 시작 표를 받은 뒤 5판의 ms를 보내면 서버가 평균을 계산 ----
def rx_check(times, elapsed):
    """5판이 모두 사람이 낼 수 있는 범위이고, 시작 뒤 흐른 시간이 (판마다 최소 1초 기다림 + 반응 시간)보다 길어야 평균을 돌려줌"""
    if not isinstance(times, list) or len(times) != 5 or not all(type(x) is int and RX_MIN <= x <= RX_MAX for x in times): return None
    if elapsed + 2 < 5 * 1.0 + sum(times) / 1000: return None
    if len(set(times)) == 1: return None   # 다섯 판이 모두 같은 ms는 사람이 내기 어려움
    return round(sum(times) / 5)

def ty_lines(lang, day):
    # 날짜와 비밀 키로 고른 오늘의 글 (언어마다 하나, 모두에게 같음)
    pool = typing_texts.POOL[lang]
    return pool[int.from_bytes(keyed(f"typing|{lang}|{day}")[:4], "big") % len(pool)]

class GameApi:
    def rank_get(self, u):
        q = urllib.parse.parse_qs(u.query)
        dev = (q.get("d") or [""])[0]
        g = (q.get("g") or ["make10"])[0]
        if g not in ("make10", "typing-ko", "typing-en", "reaction", "jamo", *PL_GAMES, *PZ_MIN) and g.removeprefix("sudoku-") not in SD_DIFFS: return self.send_json(400, {})
        return self.send_json(200, ranking(g, kst_day(), dev if dev_ok(dev) else None))

    def daily_post(self, path):
        # /api/daily {} → 오늘의 판과 시작 표. /api/score {tok, moves, name, d} → 다시 계산한 점수를 저장하고 순위를 돌려줌
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: n = -1
        if self.headers.get("Origin") not in ORIGINS or not 0 < n <= (24576 if path == "/api/pl" else 8192): return self.send_json(403, {})
        try: d = json.loads(self.rfile.read(n))
        except ValueError: return self.send_json(400, {})
        if not isinstance(d, dict): return self.send_json(400, {})
        if not all(isinstance(d.get(k), (str, type(None))) for k in ("tok", "diff", "g", "lang", "op")): return self.send_json(400, {})   # 표에서 찾는 값이라 목록이 오면 서버 오류가 남
        if path == "/api/daily":
            day = kst_day()
            return self.send_json(200, {"day": day, "board": make10.m10_board(m10_seed(day), day), "tok": start_token("make10", day)})
        if path == "/api/ty" and "tok" not in d: return self.typing_post(d, time.time())   # 글·시작 표 받기는 횟수 제한 없이
        if path == "/api/pl" and "tok" not in d and d.get("g") != "stage": return self.play_post(d, time.time())
        if path == "/api/rx" and "tok" not in d: return self.send_json(200, {"tok": start_token("reaction", kst_day())})
        if path == "/api/pz" and "tok" not in d: return self.puzzle_post(d, time.time())   # 오늘의 판·시작 표 받기는 횟수 제한 없이
        if path == "/api/mt": return self.match_post(d, time.time())   # 카드 뒤집기 (횟수는 판마다 서버가 셈)
        if path == "/api/jm" and "name" not in d: return self.jamo_post(d, time.time())   # 오늘의 낱말 받기·색 매기기 (기회는 6번뿐)
        if path == "/api/stamp": return self.stamp_post(d, time.time())   # 도장·이어받기 코드 (따로 횟수 제한)
        if over_limit(_rank_ips, client_ip(self), RANK_HOURLY): return self.send_json(429, {})
        now = time.time()
        if path == "/api/name":
            # 닉네임만 바꿈: 오늘 이 기기의 기록이 있으면 랭킹의 이름도 바로 바뀜
            dev = d.get("d")
            if not dev_ok(dev): return self.send_json(400, {"e": "bad"})
            name, why = namefilter.check(d.get("name"))
            if not name: return self.send_json(400, {"e": "name", "why": why})
            day = kst_day()
            if GAMES_DB.exists():
                with db_lock, db() as c:
                    c.execute("UPDATE scores SET name=? WHERE day=? AND dev=?", (name, day, dev))
                    c.execute("UPDATE yearly SET name=? WHERE year=? AND dev=?", (name, day[:4], dev))
                return self.send_json(200, ranking("make10", day, dev) | {"name": name})
            return self.send_json(200, {"name": name})
        if path == "/api/sd":
            return self.sudoku_post(d, now)
        if path == "/api/ty":
            return self.typing_post(d, now)
        if path == "/api/pl":
            return self.play_post(d, now)
        if path == "/api/pz":
            return self.puzzle_post(d, now)
        if path == "/api/rx":
            return self.reaction_post(d, now)
        if path == "/api/jm":
            return self.jamo_post(d, now)
        return self.make10_post(d, now)   # /api/score

    def make10_post(self, d, now):
        # {tok, moves, left, name, d} → 낸 수를 오늘의 판에 다시 두어 점수를 계산해 랭킹에 올림
        st = read_start("make10", d.get("tok"))
        dev = d.get("d")
        if not st or not dev_ok(dev): return self.send_json(400, {"e": "bad"})
        day, t0 = st
        moves = d.get("moves")
        score = make10.m10_replay(m10_seed(day), day, moves)
        # 2분 판이라 시작 뒤 2분+여유 안에 끝나야 하고, 사람이 끌 수 있는 속도여야 함
        if score is None or not (now - t0 <= make10.M10_TIME + 20) or (moves and now - t0 < len(moves) * 0.35): return self.send_json(400, {"e": "bad"})
        # 다 지우면 남은 초만큼 보너스: 브라우저가 잰 남은 시간과, 시작 표 뒤 실제로 흐른 시간으로 본 남은 시간(+여유) 중 작은 쪽
        left = d.get("left")
        if day >= make10.M10_V2_FROM and score == make10.M10_COLS * make10.M10_ROWS and type(left) is int and left > 0:
            score += max(0, min(left, make10.M10_TIME, int(make10.M10_TIME - (now - t0)) + 20))
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        if day != kst_day(): return self.send_json(200, {"old": True, "score": score})   # 자정을 넘겨 끝난 판은 랭킹에 넣지 않음
        return self.send_json(200, save_score("make10", day, dev, name, score, now) | {"score": score})

    def reaction_post(self, d, now):
        # {tok, times, name, d} → 5판의 ms가 사람이 낼 수 있는 값인지 확인하고 평균을 랭킹에 올림
        st, dev = read_start("reaction", d.get("tok")), d.get("d")
        if not st or not dev_ok(dev): return self.send_json(400, {"e": "bad"})
        day, t0 = st
        avg = rx_check(d.get("times"), now - t0)
        if avg is None or now - t0 > 3600: return self.send_json(400, {"e": "bad"})
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        if day != kst_day(): return self.send_json(200, {"old": True})
        return self.send_json(200, save_score("reaction", day, dev, name, avg, now) | {"avg": avg})

    def typing_post(self, d, now):
        # {lang} → 오늘의 글과 시작 표. {tok, lang, typed, ms, name, d} → 친 글·시간으로 속도를 다시 계산해 랭킹에 올림
        lang = d.get("lang")
        if lang not in typing_texts.POOL: return self.send_json(400, {"e": "bad"})
        g = "typing-" + lang
        if "tok" not in d:
            day = kst_day()
            return self.send_json(200, {"day": day, "lines": ty_lines(lang, day), "tok": start_token(g, day)})
        st, dev = read_start(g, d.get("tok")), d.get("d")
        if not st or not dev_ok(dev): return self.send_json(400, {"e": "bad"})
        day, t0 = st
        if day != kst_day(): return self.send_json(200, {"old": True})
        r = typing_texts.score(lang, ty_lines(lang, day), d.get("typed"), d.get("ms"))
        # 잰 시간은 시작 표를 받은 뒤 실제로 흐른 시간보다 길 수 없음
        if not r or d["ms"] > (now - t0) * 1000 + 3000: return self.send_json(400, {"e": "bad"})
        sp, acc = r
        if acc < 90: return self.send_json(400, {"e": "acc"})
        if sp > typing_texts.CAP[lang] or sp <= 0: return self.send_json(400, {"e": "fast"})
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        return self.send_json(200, save_score(g, day, dev, name, sp, now) | {"sp": sp, "acc": acc})

    def play_post(self, d, now):
        # {g} → 오늘의 판(씨앗 또는 병 배치)과 시작 표. {g, tok, moves, name, d} → 다시 두어 계산한 점수를 랭킹에 올림
        g = d.get("g")
        if g == "stage": return self.stage_post(d, now)
        if g not in PL_GAMES: return self.send_json(400, {"e": "bad"})
        if "tok" not in d:
            day = kst_day(); seed = pl_seed(g, day)
            out = {"day": day, "tok": start_token(g, day)}
            if g == "sort": out["board"] = daily_games.st_board(seed)
            else: out["seed"] = seed
            return self.send_json(200, out)
        st, dev, moves = read_start(g, d.get("tok")), d.get("d"), d.get("moves")
        if not st or not dev_ok(dev) or not isinstance(moves, str) or not moves: return self.send_json(400, {"e": "bad"})
        day, t0 = st
        score = pl_score(g, day, moves)
        if score is None: return self.send_json(400, {"e": "bad"})
        if now - t0 > PL_MAX or now - t0 + 5 < pl_moves(moves) * PL_GAMES[g]: return self.send_json(400, {"e": "time"})
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        if day != kst_day(): return self.send_json(200, {"old": True, "score": score})   # 자정을 넘겨 끝난 판은 랭킹에 넣지 않음
        return self.send_json(200, save_score(g, day, dev, name, score, now) | {"score": score})

    def stage_post(self, d, now):
        # 색 정렬 자유 플레이 단계를 깼을 때 {lv, seed, moves, name, d}: 같은 단계·씨앗으로 판을 다시 만들어 낸 수로 다 모았는지 확인.
        # 올해 가장 높이 깬 단계만 기기당 한 줄로 남기고, 이 단계까지 온 사람 수를 돌려줌
        lv, seed, moves, dev = d.get("lv"), d.get("seed"), d.get("moves"), d.get("d")
        if type(lv) is not int or not 1 <= lv <= 999 or type(seed) is not int or not -2**31 <= seed < 2**32 or not dev_ok(dev):
            return self.send_json(400, {"e": "bad"})
        if daily_games.st_replay(daily_games.st_make(lv, seed), moves) is None: return self.send_json(400, {"e": "bad"})
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        yr = kst_day()[:4]
        GAMES_DB.parent.mkdir(exist_ok=True)
        with db_lock, db() as c:
            row = c.execute("SELECT score FROM yearly WHERE g='sort-stage' AND year=? AND dev=?", (yr, dev)).fetchone()
            if not row or lv > row[0]: c.execute("INSERT OR REPLACE INTO yearly VALUES ('sort-stage',?,?,?,?,?)", (yr, dev, name, lv, int(now * 1000)))
            else: c.execute("UPDATE yearly SET name=? WHERE g='sort-stage' AND year=? AND dev=?", (name, yr, dev))
            reached = c.execute("SELECT COUNT(*) FROM yearly WHERE g='sort-stage' AND year=? AND score>=?", (yr, lv)).fetchone()[0]
        return self.send_json(200, ranking("sort", kst_day(), dev) | {"lv": lv, "reached": reached})

    def puzzle_post(self, d, now):
        # {g} → 오늘의 판(답 없이)과 시작 표. {g, tok, ans, t, name, d} → 답과 시간을 확인해 랭킹에 올림
        g = d.get("g")
        if g not in PZ_MIN: return self.send_json(400, {"e": "bad"})
        if "tok" not in d:
            day = kst_day()
            if g == "match": return self.send_json(200, {"day": day, "tok": start_token(g, day), "n": MT_N})
            return self.send_json(200, {"day": day, "tok": start_token(g, day), **pz_public(g, pz_board(g, day), day)})
        st, dev, t = read_start(g, d.get("tok")), d.get("d"), d.get("t")
        if not st or not dev_ok(dev) or type(t) is not int: return self.send_json(400, {"e": "bad"})
        day, t0 = st
        if day != kst_day(): return self.send_json(200, {"old": True})      # 자정을 넘긴 판은 랭킹에 넣지 않음
        if g == "match":   # 짝 맞추기는 서버가 센 판 기록으로 (다 맞췄을 때만)
            with _mt_lock: st = _mt.get(d["tok"])
            if not st or len(st["got"]) != MT_N: return self.send_json(400, {"e": "bad"})
            score = min(st["moves"], 99) * 1000 + min(t, 999)
        else:
            b = pz_board(g, day)
            if not pz_check(g, b, d.get("ans")): return self.send_json(400, {"e": "bad"})
            score = t
            if g == "nono" and day >= puzzles.NN_LIFE_DAY:     # 하트 판: 기록으로 실수를 세어 벌점
                miss = puzzles.nn_replay(b["sol"], d.get("log"))
                if miss is None: return self.send_json(400, {"e": "bad"})
                score = t + puzzles.NN_PEN * miss
        if not (PZ_MIN[g] <= t <= now - t0 + 5) or now - t0 > PZ_MAX: return self.send_json(400, {"e": "time"})
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        return self.send_json(200, save_score(g, day, dev, name, score, now) | {"t": t, "s": score})

    def jamo_post(self, d, now):
        """{} → 오늘 몇 칸인지·시작 표·어제의 낱말. {tok, ws} → 낸 낱말마다 색 (맞히거나 6번 다 쓰면 답·뜻·예문).
        {tok, ws, t, name, d} → 맞힌 판을 다시 확인해 랭킹에 올림. 점수 = 낸 횟수 × 1000 + 초 (적을수록 위)"""
        if "tok" not in d:
            day = kst_day(); w = jm_word(day)
            y = (datetime.date(int(day[:4]), int(day[4:6]), int(day[6:])) - datetime.timedelta(1)).strftime("%Y%m%d")
            return self.send_json(200, {"day": day, "tok": start_token("jamo", day), "n": len(jamo.split(w[0])), "y": jm_show(jm_word(y))})
        st = read_start("jamo", d.get("tok"))
        if not st: return self.send_json(400, {"e": "bad"})
        day, t0 = st
        if day != kst_day(): return self.send_json(200, {"old": True})
        w = jm_word(day); r = jamo.check(w[0], d.get("ws"))
        if not r: return self.send_json(400, {"e": "bad"})
        cs, won = r
        if "name" not in d:
            return self.send_json(200, {"c": cs, "win": won} | ({"ans": jm_show(w)} if won or len(cs) == jamo.TRIES else {}))
        dev, t = d.get("d"), d.get("t")
        if not won or not dev_ok(dev) or type(t) is not int: return self.send_json(400, {"e": "bad"})
        if not (JM_MIN <= t <= now - t0 + 5) or now - t0 > PZ_MAX: return self.send_json(400, {"e": "time"})
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        score = len(cs) * 1000 + min(t, 999)
        return self.send_json(200, save_score("jamo", day, dev, name, score, now) | {"t": t, "s": score})

    def match_post(self, d, now):
        # {tok} → 지금까지 맞춘 카드(이어서 하기). {tok, i} → i번 카드 그림, 두 번째 장이면 맞았는지와 횟수
        if d.get("tok") not in _mt and over_limit(_mt_ips, client_ip(self), MT_HOURLY): return self.send_json(429, {})
        st = mt_state(d.get("tok"), now)
        if not st: return self.send_json(200, {"gone": True})
        i = d.get("i")
        if i is None:
            with _mt_lock:
                return self.send_json(200, {"got": {str(k): st["f"][k] for k in st["got"]}, "open": st["open"], "of": None if st["open"] is None else st["f"][st["open"]], "moves": st["moves"]})
        if type(i) is not int or not 0 <= i < MT_N: return self.send_json(400, {"e": "bad"})
        return self.send_json(200, mt_flip(st, i))

    def sudoku_post(self, d, now):
        # {diff} → 시작 표 (시작하기를 누를 때). {tok, diff, grid, t, name, d} → 답·시간을 확인해 랭킹에 올림
        diff = d.get("diff")
        if diff not in SD_DIFFS: return self.send_json(400, {"e": "bad"})
        g = "sudoku-" + diff
        if "tok" not in d:
            return self.send_json(200, {"tok": start_token(g, kst_day())})
        st, dev, grid, t = read_start(g, d.get("tok")), d.get("d"), d.get("grid"), d.get("t")
        if not st or not dev_ok(dev) or type(t) is not int: return self.send_json(400, {"e": "bad"})
        day, t0 = st
        if day != kst_day(): return self.send_json(200, {"old": True})      # 자정을 넘긴 판은 랭킹에 넣지 않음
        # 낸 답이 오늘 퍼즐의 답이어야 하고, 시간은 시작 표 이후 실제로 흐른 시간 이하·사람이 풀 수 있는 시간 이상
        if not isinstance(grid, list) or tuple(grid) != sudoku.sd_solution(day, diff): return self.send_json(400, {"e": "bad"})
        if not (SD_DIFFS[diff] <= t <= now - t0 + 5) or now - t0 > SD_MAX: return self.send_json(400, {"e": "time"})
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        return self.send_json(200, save_score(g, day, dev, name, t, now) | {"t": t})
