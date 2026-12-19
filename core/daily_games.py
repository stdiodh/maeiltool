"""오늘의 판 랭킹 (블록 채우기·숫자 합치기·색 정렬): 브라우저와 똑같은 규칙으로 낸 수를 다시 두어 점수를 계산.

- 숫자 합치기·블록 채우기: 오늘의 씨앗(seed)으로 만든 난수를 브라우저와 같은 순서로 써서, 모두에게 같은 숫자·조각이 나옴
- 색 정렬: 서버가 오늘의 병 배치를 만들어 내려 주고, 낸 수로 다 모았는지와 옮긴 횟수를 확인
브라우저 쪽은 assets/merge.js · blocks.js · sort.js. 규칙을 바꾸면 양쪽을 함께 바꿔야 함.
"""
import functools, random, re


def _u32(x): return x & 0xFFFFFFFF
def _imul(a, b): return _u32(_u32(a) * _u32(b))


class Rng:
    """mulberry32 (site.js T.rng와 같은 값). s를 저장했다가 되돌리면 같은 수가 다시 나옴"""
    def __init__(self, seed): self.s = _u32(seed)
    def __call__(self):
        self.s = _u32(self.s + 0x6D2B79F5); x = self.s
        t = _imul(x ^ (x >> 15), 1 | x)
        t = _u32(t + _imul(t ^ (t >> 7), 61 | t)) ^ t
        return _u32(t ^ (t >> 14)) / 4294967296


def fnv1a(s):
    """글자(코드 포인트)마다 FNV-1a 32비트. 브라우저의 날짜 씨앗 만들기와 같은 값 (assets/sudoku.js·make10.js)"""
    h = 2166136261
    for ch in s: h = _imul(h ^ ord(ch), 16777619)
    return h


# ---- 숫자 합치기 (4×4) ----
MG_N, MG_UNDOS = 4, 3

def _mg_lines(d):
    N = MG_N
    if d == "L": return [[r * N + c for c in range(N)] for r in range(N)]
    if d == "R": return [[r * N + c for c in reversed(range(N))] for r in range(N)]
    if d == "U": return [[r * N + c for r in range(N)] for c in range(N)]
    return [[r * N + c for r in reversed(range(N))] for c in range(N)]

def mg_slide(g, d):
    out, gained = [0] * len(g), 0
    for line in _mg_lines(d):
        vals, merged, k = [g[i] for i in line if g[i]], [], 0
        while k < len(vals):
            if k + 1 < len(vals) and vals[k] == vals[k + 1]:
                merged.append(vals[k] * 2); gained += vals[k] * 2; k += 2
            else:
                merged.append(vals[k]); k += 1
        for i, v in zip(line, merged): out[i] = v
    return out, gained

def _mg_spawn(g, r):
    free = [i for i in range(len(g)) if not g[i]]
    if not free: return
    i = free[int(r() * len(free))]
    g[i] = 2 if int(r() * 10) else 4

def mg_start(seed):
    g, r = [0] * (MG_N * MG_N), Rng(seed)
    _mg_spawn(g, r); _mg_spawn(g, r)
    return g, r

def mg_replay(seed, moves):
    """moves: 'U' 'D' 'L' 'R' 밀기, 'Z' 되돌리기(한 판에 3번, 한 수 전까지만). 점수 또는 None"""
    if not isinstance(moves, str) or len(moves) > 20000 or not re.fullmatch(r"[UDLRZ]*", moves): return None
    g, r = mg_start(seed)
    score, undos, prev = 0, MG_UNDOS, None
    for m in moves:
        if m == "Z":
            if not prev or not undos: return None
            undos -= 1; g, score, r.s = prev[0][:], prev[1], prev[2]; prev = None
            continue
        new, gained = mg_slide(g, m)
        if new == g: return None
        prev = (g[:], score, r.s)
        g = new; score += gained; _mg_spawn(g, r)
    return score


# ---- 블록 채우기 (8×8) ----
BL_N, BL_SWAPS = 8, 2

def _rot(p): return [(c, -r) for r, c in p]
def _norm(p):
    r0, c0 = min(x[0] for x in p), min(x[1] for x in p)
    return [(r - r0, c - c0) for r, c in p]
def _rots(p, n):
    out, q = [_norm(p)], p
    for _ in range(1, n):
        q = _rot(q); out.append(_norm(q))
    return out
def _line(n): return [(0, i) for i in range(n)]

BL_SHAPES = []
def _add(lst, w):
    for p in lst: BL_SHAPES.append((tuple(p), w))
_add([[(0, 0)]], 2)
_add(_rots(_line(2), 2), 3); _add(_rots(_line(3), 2), 3); _add(_rots(_line(4), 2), 2); _add(_rots(_line(5), 2), 1)
_add([[(0, 0), (0, 1), (1, 0), (1, 1)]], 3)
_add([[(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)]], 1)
_add(_rots([(0, 0), (1, 0), (1, 1)], 4), 2)
_add(_rots([(0, 0), (1, 0), (2, 0), (2, 1)], 4), 1)
_add(_rots([(0, 0), (0, 1), (0, 2), (1, 1)], 4), 1)
_add(_rots([(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)], 2), 1)
BL_TOTAL = sum(w for _, w in BL_SHAPES)

def _bl_fits(g, p, r, c):
    N = BL_N
    return all(0 <= r + dr < N and 0 <= c + dc < N and not g[(r + dr) * N + c + dc] for dr, dc in p)

def _bl_any(g, s):
    p = BL_SHAPES[s][0]
    return any(_bl_fits(g, p, r, c) for r in range(BL_N) for c in range(BL_N))

def _bl_pick_shape(r):
    x = r() * BL_TOTAL
    for i, (_, w) in enumerate(BL_SHAPES):
        x -= w
        if x < 0: return i
    return 0

def bl_deal(g, r, want=(True, True, True)):
    """세 칸 중 want인 칸에 새 조각(모양 번호). 이미 나온 모양은 피하고, 놓을 수 있는 조각이 하나는 있게 30번까지 다시 뽑음"""
    out = [None, None, None]
    for _ in range(30):
        out = [None, None, None]
        for i, w in enumerate(want):
            if not w: continue
            have = [s for s in out if s is not None]
            s = _bl_pick_shape(r)
            k = 0
            while k < 8 and s in have:
                s = _bl_pick_shape(r); k += 1
            out[i] = s
        if any(s is not None and _bl_any(g, s) for s in out): break
    return out

def bl_lines(g):
    N = BL_N
    rows = [k for k in range(N) if all(g[k * N + x] for x in range(N))]
    cols = [k for k in range(N) if all(g[x * N + k] for x in range(N))]
    return rows, cols

def bl_bonus(lines, streak):
    """줄 지우기 보너스: 한꺼번에 지운 줄 수의 제곱 × 10, 연달아 지우면 연속 횟수마다 20점 더"""
    return 10 * lines * lines + 20 * (streak - 1) if lines else 0

def bl_replay(seed, moves):
    """moves: 's'(조각 바꾸기) 또는 '칸 행 열' 세 자리 숫자를 이어 붙인 글. 점수 또는 None"""
    if not isinstance(moves, str) or len(moves) > 6000 or not re.fullmatch(r"(s|[0-2][0-7][0-7])*", moves): return None
    N, r = BL_N, Rng(0)
    r.s = _u32(seed)
    g = [0] * (N * N)
    tray = bl_deal(g, r)
    score, swaps, streak, over, k = 0, BL_SWAPS, 0, False, 0
    while k < len(moves):
        if over: return None
        if moves[k] == "s":
            k += 1
            if not swaps: return None
            swaps -= 1
            tray = bl_deal(g, r, [s is not None for s in tray]) if any(s is not None for s in tray) else bl_deal(g, r)
        else:
            i, rr, cc = int(moves[k]), int(moves[k + 1]), int(moves[k + 2]); k += 3
            s = tray[i]
            if s is None: return None
            p = BL_SHAPES[s][0]
            if not _bl_fits(g, p, rr, cc): return None
            for dr, dc in p: g[(rr + dr) * N + cc + dc] = 1
            score += len(p); tray[i] = None
            rows, cols = bl_lines(g)
            lines = len(rows) + len(cols)
            for x in rows:
                for y in range(N): g[x * N + y] = 0
            for x in cols:
                for y in range(N): g[y * N + x] = 0
            streak = streak + 1 if lines else 0
            score += bl_bonus(lines, streak)
            if all(s is None for s in tray): tray = bl_deal(g, r)
        if not any(s is not None and _bl_any(g, s) for s in tray) and not swaps: over = True
    return score


# ---- 색 정렬 ----
ST_CAP, ST_COLORS, ST_EMPTY, ST_EXTRA_COST = 4, 6, 2, 5   # 오늘의 판: 6색 + 빈 병 2개 (8병, 휴대폰 한 화면에 두 줄)

def _st_top_run(t):
    n = 0
    for x in reversed(t):
        if x != t[-1]: break
        n += 1
    return n

def _st_can(T, a, b):
    return a != b and T[a] and len(T[b]) < ST_CAP and (not T[b] or T[b][-1] == T[a][-1])

def _st_solved(t): return not t or (len(t) == ST_CAP and len(set(t)) == 1)

def st_solvable(T0, limit=200000):
    seen, nodes = set(), [0]
    def key(T): return "|".join(sorted(",".join(map(str, t)) for t in T))
    def dfs(T):
        if all(_st_solved(t) for t in T): return True
        k = key(T)
        if k in seen or nodes[0] > limit: return False
        seen.add(k); nodes[0] += 1
        for a in range(len(T)):
            if not T[a] or _st_solved(T[a]): continue
            for b in range(len(T)):
                if not _st_can(T, a, b): continue
                if not T[b] and _st_top_run(T[a]) == len(T[a]): continue   # 한 색뿐인 병을 빈 병으로 옮기는 건 의미 없음
                n = min(_st_top_run(T[a]), ST_CAP - len(T[b]))
                U = [t[:] for t in T]; U[b] += U[a][-n:]; del U[a][-n:]
                if dfs(U): return True
        return False
    return dfs([t[:] for t in T0])

@functools.lru_cache(maxsize=8)
def st_board(seed):
    rng = random.Random(seed)
    for _ in range(200):
        balls = [c for c in range(ST_COLORS) for _ in range(ST_CAP)]
        rng.shuffle(balls)
        T = [balls[i * ST_CAP:(i + 1) * ST_CAP] for i in range(ST_COLORS)]
        if any(len(set(t)) == 1 for t in T): continue
        if any(t[-1] == t[-2] == t[-3] for t in T): continue   # 처음부터 거의 모인 병이 없게
        T += [[] for _ in range(ST_EMPTY)]
        if st_solvable(T): return tuple(tuple(t) for t in T)
    return tuple(tuple([c] * ST_CAP) for c in range(ST_COLORS)) + ((),) * ST_EMPTY

def st_replay(board, moves):
    """moves: 두 글자(a~l: 옮길 병, 받을 병), 'Z' 되돌리기, 'X' 빈 병 추가(+5번).
    다 모았으면 옮긴 횟수(되돌리기도 한 번으로 셈), 아니면 None"""
    if not isinstance(moves, str) or len(moves) > 4000 or not re.fullmatch(r"([a-l]{2}|Z|X)*", moves): return None
    T = [list(t) for t in board]
    hist, count, extra, k = [], 0, False, 0
    while k < len(moves):
        if all(_st_solved(t) for t in T): return None   # 다 모은 뒤에 수를 더 둘 수 없음
        m = moves[k]
        if m == "Z":
            k += 1
            if not hist: return None
            T = hist.pop(); count += 1
        elif m == "X":
            k += 1
            if extra: return None
            extra = True; T.append([]); hist = [h + [[]] for h in hist]; count += ST_EXTRA_COST
        else:
            a, b = ord(m) - 97, ord(moves[k + 1]) - 97; k += 2
            if a >= len(T) or b >= len(T) or not _st_can(T, a, b): return None
            hist.append([t[:] for t in T])
            if len(hist) > 200: hist.pop(0)
            n = min(_st_top_run(T[a]), ST_CAP - len(T[b]))
            T[b] += T[a][-n:]; del T[a][-n:]
            count += 1
    return count if all(_st_solved(t) for t in T) else None


# ---- 색 정렬 단계 (자유 플레이): 브라우저 sort.js make()와 똑같이 단계·씨앗으로 판을 만들어, 그 단계를 깼는지 확인 ----
def _st_solvable_js(T0):
    """sort.js solvable()과 같은 순서·같은 노드 제한 (판 고르기가 브라우저와 똑같아야 함)"""
    seen, nodes = set(), [0]
    def key(T): return "|".join(sorted(",".join(map(str, t)) for t in T))
    def dfs(T):
        if all(_st_solved(t) for t in T): return True
        nodes[0] += 1
        if nodes[0] > 40000: return False
        k = key(T)
        if k in seen: return False
        seen.add(k)
        for a in range(len(T)):
            if not T[a] or _st_solved(T[a]): continue
            r = _st_top_run(T[a])
            for b in range(len(T)):
                if not _st_can(T, a, b): continue
                if not T[b] and r == len(T[a]): continue
                n = min(r, ST_CAP - len(T[b]))
                U = [t[:] for t in T]; U[b] += U[a][-n:]; del U[a][-n:]
                if dfs(U): return True
        return False
    return dfs([t[:] for t in T0])

def st_colors(lv): return min(12, 3 + (lv - 1) // 2)

@functools.lru_cache(maxsize=256)
def st_make(lv, seed):
    k = st_colors(lv)
    for v in range(50):
        r = Rng(seed + v * 104729)
        balls = [c for c in range(k) for _ in range(ST_CAP)]
        for i in range(len(balls) - 1, 0, -1):
            j = int(r() * (i + 1)); balls[i], balls[j] = balls[j], balls[i]
        T = [balls[c * ST_CAP:(c + 1) * ST_CAP] for c in range(k)]
        if any(_st_solved(t) for t in T): continue
        T += [[], []]
        if _st_solvable_js(T): return tuple(tuple(t) for t in T)
    return tuple(tuple([c] * ST_CAP) for c in range(k)) + ((), ())


# ---- 똑똑 타일 (4×4, 20초): 진한 칸 3개 중 하나를 누르면 다른 빈 자리에 새 진한 칸이 생김. 브라우저는 assets/tiles.js ----
TT_N, TT_DARK, TT_SECS = 16, 3, 20
TT_CAP = 300   # shortcut: 20초에 초당 15번이 사람 한계라고 봄, 실제 기록이 가까워지면 올림

def tt_start(seed):
    r, dark = Rng(seed), []
    for _ in range(TT_DARK): tt_spawn(dark, r, None)
    return dark, r

def tt_spawn(dark, r, last):
    # 진한 칸도, 방금 누른 칸도 아닌 자리 중 하나 (브라우저와 같은 순서로 고름)
    free = [i for i in range(TT_N) if i not in dark and i != last]
    dark.append(free[int(r() * len(free))])

def tt_replay(seed, moves):
    """moves: 누른 칸 'A'~'P' (왼쪽 위부터 줄마다). 모두 진한 칸을 눌렀으면 누른 수, 아니면 None"""
    if not isinstance(moves, str) or len(moves) > TT_CAP or not re.fullmatch(r"[A-P]*", moves): return None
    dark, r = tt_start(seed)
    for m in moves:
        i = ord(m) - 65
        if i not in dark: return None
        dark.remove(i); tt_spawn(dark, r, i)
    return len(moves)


if __name__ == "__main__":
    d, _ = tt_start(7)
    assert len(set(d)) == TT_DARK and tt_replay(7, "") == 0
    assert tt_replay(7, chr(65 + d[1])) == 1 and tt_replay(7, chr(65 + [i for i in range(16) if i not in d][0])) is None
    dark, r, s = list(d), Rng(7), ""
    for _ in range(TT_DARK): r()
    for _ in range(50): i = dark[0]; s += chr(65 + i); dark.remove(i); tt_spawn(dark, r, i)
    assert tt_replay(7, s) == 50 and tt_replay(7, "a") is None and tt_replay(7, "A" * 301) is None
    print("ok")
