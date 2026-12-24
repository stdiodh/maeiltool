"""10 만들기 오늘의 판: 판 만들기와 낸 수 다시 두기(점수 확인).
브라우저 쪽은 assets/make10.js. 규칙을 바꾸면 양쪽을 함께 바꾸고, 이미 열린 날의 판은 바꾸지 않음 (M10_V2_FROM처럼 날짜로 나눔)."""
import random
from core.daily_games import Rng, fnv1a

M10_COLS, M10_ROWS, M10_TIME = 8, 12, 120   # 판 크기, 제한 시간(초)
M10_V2_FROM = "20261206"   # 이날 판부터 '겹쳐 쌓은 판'과 다 지웠을 때 남은 시간 보너스 (그 전 날의 판·랭킹 검증은 예전 방식 그대로)
_M10_SHAPES = ((1, 2), (2, 1), (1, 3), (3, 1), (2, 2), (1, 4), (4, 1), (2, 3), (3, 2))

def _split10(k, rng):
    # 1~9 숫자 k개로 합 10
    while True:
        cuts = sorted(rng.sample(range(1, 10), k - 1)); v = [b - a for a, b in zip([0] + cuts, cuts + [10])]
        if all(1 <= x <= 9 for x in v): return v

def m10_layered(rng, layer=0.35):
    """거꾸로 쌓은 판 (assets/make10.js deal과 같은 방식).
    빈 네모를 골라 그 안 몇 칸에 합이 10인 숫자를 넣는 일을 되풀이함. 나중에 넣은 묶음일수록 먼저 지울 묶음이라,
    넓은 네모 안의 빈자리를 나중 묶음이 채우면 그 묶음을 지운 뒤 바깥 묶음이 10이 됨: 지운 자리 옆에서 다음 10이 생김.
    순서만 맞으면 거의 모든 판을 다 지울 수 있음."""
    C, R = M10_COLS, M10_ROWS
    g, t, groups = [0] * (C * R), [-1] * (C * R), []
    def put(cells, box):
        for x, v in zip(cells, _split10(len(cells), rng)): g[x] = v; t[x] = len(groups)
        groups.append([cells, box])
    for _ in range(3000):
        free = [i for i in range(C * R) if not g[i]]
        if not free: break
        r, c = divmod(rng.choice(free), C); h, w = rng.choice(_M10_SHAPES)
        r0, c0 = max(0, min(r, R - h)), max(0, min(c, C - w))
        cells = [rr * C + cc for rr in range(r0, r0 + h) for cc in range(c0, c0 + w)]
        if any(g[x] for x in cells): continue
        k = len(cells) if len(cells) <= 3 or rng.random() > layer else rng.randint(2, min(4, len(cells) - 1))
        put(cells if k >= len(cells) else rng.sample(cells, min(k, 4)), (r0, c0, r0 + h - 1, c0 + w - 1))
    # 남은 빈칸: 그 칸까지 늘린 네모 안에 먼저 지워질 칸만 있는 묶음에 끼워 넣음 (안 되면 아무 숫자)
    inside = lambda gi, r, c: any(gj > gi and bb[0] <= r <= bb[2] and bb[1] <= c <= bb[3] for gj, (_, bb) in enumerate(groups))
    for i in range(C * R):
        if g[i]: continue
        r, c = divmod(i, C); ok = False
        for gi in range(len(groups) - 1, -1, -1):
            cells, (r0, c0, r1, c1) = groups[gi]
            b = (min(r0, r), min(c0, c), max(r1, r), max(c1, c))
            box = [rr * C + cc for rr in range(b[0], b[2] + 1) for cc in range(b[1], b[3] + 1)]
            add = [x for x in box if not g[x]]
            if inside(gi, r, c) or len(cells) + len(add) > 6 or any(g[x] and t[x] < gi for x in box): continue
            if any(inside(gi, x // C, x % C) for x in add): continue
            cells.extend(add); groups[gi][1] = b
            for x, v in zip(cells, _split10(len(cells), rng)): g[x] = v; t[x] = gi
            ok = True; break
        if not ok: g[i] = rng.randint(1, 9)
    return g

def m10_board(seed, day):
    # seed: 날짜와 서버 비밀 키로 만든 값 (api/games.py). 키를 모르면 내일 판을 미리 알 수 없음
    rng = random.Random(seed)
    if day >= M10_V2_FROM: return m10_layered(rng)
    while True:
        g = [rng.randint(1, 9) for _ in range(M10_COLS * M10_ROWS)]
        r = sum(g) % 10
        if r:
            i = rng.randrange(len(g)); g[i] = (g[i] - r - 1) % 9 + 1
            if sum(g) % 10: continue
        return g

def m10_replay(seed, day, moves):
    """낸 수(묶은 네모 [r0, c0, r1, c1] 목록)를 오늘의 판에 다시 두어 지운 칸 수. 규칙에 어긋나면 None"""
    g = m10_board(seed, day)
    if not isinstance(moves, list) or len(moves) > 96: return None
    score = shuf = 0
    for m in moves:
        if not (isinstance(m, list) and len(m) == 4 and all(type(x) is int for x in m)): return None
        r0, c0, r1, c1 = m
        if not (0 <= r0 <= r1 < M10_ROWS and 0 <= c0 <= c1 < M10_COLS): return None
        idx = [r * M10_COLS + c for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]
        if sum(g[i] for i in idx) != 10: return None
        n = sum(1 for i in idx if g[i]); score += n
        for i in idx: g[i] = 0
        if any(g) and not m10_has_move(g): shuf += 1; m10_reshuffle(g, day, shuf)
    return score

def m10_has_move(g):
    C, R = M10_COLS, M10_ROWS
    P = [[0] * (C + 1) for _ in range(R + 1)]
    for r in range(R):
        for c in range(C): P[r + 1][c + 1] = g[r * C + c] + P[r][c + 1] + P[r + 1][c] - P[r][c]
    for r0 in range(R):
        for c0 in range(C):
            for r1 in range(r0, R):
                for c1 in range(c0, C):
                    t = P[r1 + 1][c1 + 1] - P[r0][c1 + 1] - P[r1 + 1][c0] + P[r0][c0]
                    if t == 10: return True
                    if t > 10: break
    return False

def m10_reshuffle(g, day, k):
    # make10.js reshuffle()와 같은 순서: 남은 숫자만 섞고 빈칸은 그대로, 지울 네모가 생길 때까지 최대 20번
    r, live = Rng(fnv1a(f"make10|{day}|{k}")), [i for i, v in enumerate(g) if v]
    for _ in range(20):
        vals = [g[i] for i in live]
        for i in range(len(vals) - 1, 0, -1):
            j = int(r() * (i + 1)); vals[i], vals[j] = vals[j], vals[i]
        for i, v in zip(live, vals): g[i] = v
        if m10_has_move(g): return True
    return False
