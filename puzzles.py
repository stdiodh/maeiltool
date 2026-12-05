"""오늘의 퍼즐 (네모 로직 등): 서버가 날짜와 비밀 키로 오늘의 판을 만들어 내려 주고, 다 푼 답과 걸린 시간을 확인해 랭킹에 올림.
자유 플레이 판은 브라우저(assets/nono.js)가 같은 방식으로 만들지만, 서버 판과 똑같을 필요는 없음 (오늘의 판은 늘 서버에서 받음)."""
import functools
from daily_games import Rng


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
