"""오늘의 퍼즐 (네모 로직 등): 서버가 날짜와 비밀 키로 오늘의 판을 만들어 내려 주고, 다 푼 답과 걸린 시간을 확인해 랭킹에 올림.
자유 플레이 판은 브라우저(assets/nono.js)가 같은 방식으로 만들지만, 서버 판과 똑같을 필요는 없음 (오늘의 판은 늘 서버에서 받음)."""
import functools, re
from core.daily_games import Rng


# ---- 네모 로직 (노노그램) ----
def nn_clue(line):
    """한 줄의 칠한 칸 묶음 길이들 (하나도 없으면 [0])"""
    out, run = [], 0
    for v in line:
        if v: run += 1
        elif run: out.append(run); run = 0
    if run: out.append(run)
    return out or [0]


def _line_options(clue, cur):
    """줄 하나에서 지금까지 정해진 칸과 어긋나지 않게 묶음을 놓는 모든 방법을 따져, 칸마다 칠할 수 있는지·비울 수 있는지"""
    n = len(cur)
    clue = [c for c in clue if c]
    can1, can0 = [False] * n, [False] * n
    tail = [0] * (len(clue) + 1)   # j번째 묶음부터 끝까지 놓는 데 필요한 최소 길이
    for j in range(len(clue) - 1, -1, -1):
        tail[j] = clue[j] + tail[j + 1] + (1 if j + 1 < len(clue) else 0)

    @functools.lru_cache(maxsize=None)
    def ok(i, j):
        # i칸부터 j번째 묶음 이후를 놓을 수 있는가 (가능하면 칸 표시는 아래 walk에서)
        if j == len(clue): return all(cur[k] != 1 for k in range(i, n))
        for s in range(i, n - tail[j] + 1):
            if any(cur[k] == 1 for k in range(i, s)): break          # 건너뛴 칸에 칠한 칸이 있으면 안 됨
            e = s + clue[j]
            if any(cur[k] == 0 for k in range(s, e)): continue
            if e < n and cur[e] == 1: continue
            if ok(min(n, e + 1), j + 1): return True
        return False

    def walk(i, j):
        if j == len(clue):
            for k in range(i, n): can0[k] = True
            return
        for s in range(i, n - tail[j] + 1):
            if any(cur[k] == 1 for k in range(i, s)): break
            e = s + clue[j]
            if any(cur[k] == 0 for k in range(s, e)): continue
            if e < n and cur[e] == 1: continue
            if not ok(min(n, e + 1), j + 1): continue
            for k in range(i, s): can0[k] = True
            for k in range(s, e): can1[k] = True
            if e < n: can0[e] = True
            walk(min(n, e + 1), j + 1)

    if not ok(0, 0): return None
    walk(0, 0)
    return can1, can0


def nn_logic_solve(rows, cols):
    """줄 단위 추론만으로 다 풀리면 답(0/1 목록), 아니면 None. 찍지 않고 풀리는 판만 내기 위해 씀"""
    R, C = len(rows), len(cols)
    g = [-1] * (R * C)
    changed = True
    while changed:
        changed = False
        for r in range(R):
            cur = tuple(g[r * C:(r + 1) * C])
            if -1 not in cur: continue
            res = _line_options(rows[r], cur)
            if not res: return None
            for c in range(C):
                if cur[c] == -1 and res[0][c] != res[1][c]: g[r * C + c] = 1 if res[0][c] else 0; changed = True
        for c in range(C):
            cur = tuple(g[r * C + c] for r in range(R))
            if -1 not in cur: continue
            res = _line_options(cols[c], cur)
            if not res: return None
            for r in range(R):
                if cur[r] == -1 and res[0][r] != res[1][r]: g[r * C + c] = 1 if res[0][r] else 0; changed = True
    return g if -1 not in g else None


def nn_make(seed, n):
    """n×n 판: 무작위 점을 한 번 다듬어(이웃이 많으면 칠함) 덩어리 진 무늬를 만들고, 좌우·상하 대칭을 섞어 그림처럼 보이게 함.
    줄 추론만으로 답이 하나로 풀리는 판이 나올 때까지 다시 만듦"""
    rng = Rng(seed)
    for _ in range(400):
        sym = int(rng() * 3)            # 0 좌우 대칭, 1 상하 대칭, 2 대칭 없음
        g = [[1 if rng() < 0.56 else 0 for _ in range(n)] for _ in range(n)]
        if sym == 0:
            for r in range(n):
                for c in range(n // 2): g[r][n - 1 - c] = g[r][c]
        elif sym == 1:
            for r in range(n // 2): g[n - 1 - r] = g[r][:]
        sm = [[0] * n for _ in range(n)]
        for r in range(n):
            for c in range(n):
                k = sum(g[rr][cc] for rr in range(max(0, r - 1), min(n, r + 2)) for cc in range(max(0, c - 1), min(n, c + 2)))
                area = (min(n, r + 2) - max(0, r - 1)) * (min(n, c + 2) - max(0, c - 1))
                # 이웃 대부분이 칠해졌으면 칠하고, 대부분 비었으면 비움 (애매하면 그대로 두어 너무 뭉개지지 않게)
                sm[r][c] = 1 if k * 3 >= area * 2 else 0 if k * 3 <= area else g[r][c]
        flat = [v for row in sm for v in row]
        fill = sum(flat) / len(flat)
        if not 0.42 <= fill <= 0.72: continue
        if any(not any(row) for row in sm) or any(not any(sm[r][c] for r in range(n)) for c in range(n)): continue
        rows = [nn_clue(row) for row in sm]
        cols = [nn_clue([sm[r][c] for r in range(n)]) for c in range(n)]
        sol = nn_logic_solve(rows, cols)
        if sol is not None and sol == flat:
            return {"n": n, "rows": rows, "cols": cols, "sol": "".join(map(str, flat))}
    raise RuntimeError("nonogram generation failed")


# ---- 한붓그리기: 벽을 뺀 모든 칸을 한 번씩만 지나는 길 (시작 칸은 정해 줌) ----
def _st_try(rng, w, h, walls, start):
    """벽이 정해진 판에서 시작 칸부터 바르게 이어 가며(갈 곳이 적은 칸 먼저, 같으면 무작위) 모든 칸을 지나는 길을 찾아봄"""
    open_n = w * h - len(walls)
    path, seen = [start], {start} | set(walls)
    def nbs(i):
        r, c = divmod(i, w)
        out = []
        if r > 0: out.append(i - w)
        if r < h - 1: out.append(i + w)
        if c > 0: out.append(i - 1)
        if c < w - 1: out.append(i + 1)
        return [j for j in out if j not in seen]
    while len(path) < open_n:
        nb = nbs(path[-1])
        if not nb: return None
        best = min(len(nbs(j)) for j in nb)
        pick = [j for j in nb if len(nbs(j)) == best]
        j = pick[int(rng() * len(pick))]
        path.append(j); seen.add(j)
    return path


def st_make(seed, w, h, k_lo, k_hi):
    """벽 k_lo~k_hi개를 무작위로 놓고, 어느 시작 칸에서 모든 칸을 지나는 길이 있으면 그 판을 냄. 답은 서버 확인용(여러 길이 맞을 수 있음)"""
    rng = Rng(seed)
    for _ in range(2000):
        k = k_lo + int(rng() * (k_hi - k_lo + 1))
        walls = set()
        while len(walls) < k: walls.add(int(rng() * w * h))
        # 벽이 서로 붙어 큰 덩어리가 되거나, 가장자리만 막는 판은 재미가 없어 벽끼리는 가로·세로로 붙지 않게
        if any((i + 1 in walls and (i + 1) % w) or (i + w in walls) for i in walls): continue
        cells = [i for i in range(w * h) if i not in walls]
        start = cells[int(rng() * len(cells))]
        for _ in range(6):
            p = _st_try(rng, w, h, sorted(walls), start)
            if p: return {"w": w, "h": h, "walls": sorted(walls), "start": start, "sol": p}
    raise RuntimeError("one-stroke generation failed")


ST_DAILY = ((6, 6, 2, 3), (7, 7, 3, 5), (8, 8, 4, 6))   # 오늘의 판: 세 판을 이어서 풂 (너비, 높이, 벽 수 범위)


def st_daily(seed):
    return [st_make(seed * 7 + i, *spec) for i, spec in enumerate(ST_DAILY)]


def st_check(b, path):
    """낸 길이 시작 칸에서 출발해 벽 아닌 모든 칸을 한 번씩, 가로·세로로 이어 지나는가"""
    w, h, walls = b["w"], b["h"], set(b["walls"])
    if not isinstance(path, list) or not path or path[0] != b["start"]: return False
    if len(path) != w * h - len(walls) or any(type(i) is not int or not 0 <= i < w * h or i in walls for i in path): return False
    if len(set(path)) != len(path): return False
    for a, c in zip(path, path[1:]):
        if not (abs(a - c) == w or (abs(a - c) == 1 and a // w == c // w)): return False
    return True


# ---- 단어 찾기: 글자판에 주제 낱말을 숨김 (→ ↓ ↘ ↗ 방향). 찾을 때는 거꾸로 끌어도 됨 ----
from core import wordsearch_words as _WW

WS_DIRS = ((0, 1), (1, 0), (1, 1), (-1, 1))
WS_ALL = WS_DIRS + tuple((-a, -b) for a, b in WS_DIRS)


def _ws_cells(r, c, dr, dc, n):
    return [(r + dr * k, c + dc * k) for k in range(n)]


def ws_find(grid, w):
    """낱말이 판에 놓인 자리들 (여덟 방향, 같은 칸 묶음은 하나로)"""
    n, out = len(grid), set()
    for r in range(n):
        for c in range(n):
            for dr, dc in WS_ALL:
                cells = _ws_cells(r, c, dr, dc, len(w))
                if all(0 <= a < n and 0 <= b < n for a, b in cells) and "".join(grid[a][b] for a, b in cells) == w:
                    out.add(frozenset(cells))
    return out


def ws_make(seed, lang, n, k, theme=None):
    """오늘의 판·자유 플레이 판: 주제에서 낱말 k개를 골라 n×n 판에 숨기고 빈칸은 다른 낱말의 글자로 채움. 각 낱말이 판에 꼭 한 번만 보이게 함"""
    themes = _WW.KO if lang == "ko" else _WW.EN
    names = list(themes)
    fill = [ch for ws in themes.values() for w in ws for ch in w]
    rng = Rng(seed)
    for _ in range(300):
        name = theme or names[int(rng() * len(names))]
        pool = themes[name][:]
        for i in range(len(pool) - 1, 0, -1):
            j = int(rng() * (i + 1)); pool[i], pool[j] = pool[j], pool[i]
        words = []
        for w in pool:
            if len(w) <= n and not any(w in x or x in w for x in words): words.append(w)
            if len(words) == k: break
        if len(words) < k: continue
        grid = [[""] * n for _ in range(n)]
        ok = True
        for w in sorted(words, key=len, reverse=True):
            for _ in range(300):
                dr, dc = WS_DIRS[int(rng() * 4)]
                r, c = int(rng() * n), int(rng() * n)
                cells = _ws_cells(r, c, dr, dc, len(w))
                if all(0 <= a < n and 0 <= b < n and grid[a][b] in ("", w[i]) for i, (a, b) in enumerate(cells)):
                    for i, (a, b) in enumerate(cells): grid[a][b] = w[i]
                    break
            else:
                ok = False; break
        if not ok: continue
        for a in range(n):
            for b in range(n):
                if not grid[a][b]: grid[a][b] = fill[int(rng() * len(fill))]
        if all(len(ws_find(grid, w)) == 1 for w in words):
            return {"theme": name, "n": n, "grid": ["".join(row) if lang == "en" else row for row in grid], "words": words}
    raise RuntimeError("word search generation failed")


WS_DAILY = {"ko": (8, 8), "en": (10, 8)}


def ws_daily(seed, lang):
    n, k = WS_DAILY[lang]
    return ws_make(seed, lang, n, k)


def ws_check(b, ans):
    """ans: 낱말 순서대로 [r1, c1, r2, c2]. 곧은 선(여덟 방향)으로 읽은 글자가 그 낱말(거꾸로도)이어야 함"""
    n, grid = b["n"], [list(row) for row in b["grid"]]
    if not isinstance(ans, list) or len(ans) != len(b["words"]): return False
    for w, a in zip(b["words"], ans):
        if not (isinstance(a, list) and len(a) == 4 and all(type(x) is int and 0 <= x < n for x in a)): return False
        r1, c1, r2, c2 = a
        dr, dc = r2 - r1, c2 - c1
        L = max(abs(dr), abs(dc)) + 1
        if L != len(w) or not (dr == 0 or dc == 0 or abs(dr) == abs(dc)): return False
        sr, sc = (dr > 0) - (dr < 0), (dc > 0) - (dc < 0)
        s = "".join(grid[r1 + sr * k][c1 + sc * k] for k in range(L))
        if s != w and s[::-1] != w: return False
    return True


# 네모 로직 하트: 이날 판부터 틀린 칸을 칠하면 바로 알려 주고(하트 3개), 실수 1번마다 20초를 더함.
# 그 전 판은 이미 랭킹이 있어 규칙을 바꾸지 않음. 줄 추론만으로 답이 하나로 풀리는 판이라 답을 보내도 공정성은 그대로이고,
# 실수 횟수는 풀이 기록(nn_replay)을 서버가 다시 두어 셈
NN_LIFE_DAY, NN_LIVES, NN_PEN = "20261206", 3, 20

def nn_replay(sol, log):
    """기록: 칠한 칸 번호 두 자리씩 차례대로, 하트를 다 잃고 다시 도전하면 R. 맞게 다 칠했으면 실수 횟수, 기록이 어긋나면 None"""
    if not isinstance(log, str) or len(log) > 6000 or not re.fullmatch(r"(?:\d\d|R)*", log): return None
    on, bad, miss, life = set(), set(), 0, 0
    for tok in re.findall(r"\d\d|R", log):
        if tok == "R":
            if life < NN_LIVES: return None      # 하트가 남았는데 다시 도전할 수는 없음
            on.clear(); bad.clear(); life = 0; continue
        i = int(tok)
        if life >= NN_LIVES or i >= len(sol) or i in on or i in bad: return None
        if sol[i] == "1": on.add(i)
        else: bad.add(i); miss += 1; life += 1
    return miss if life < NN_LIVES and len(on) == sol.count("1") else None
