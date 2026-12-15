"""오늘의 스도쿠 답: 브라우저(assets/sudoku.js)와 똑같은 방법으로 날짜·난이도마다 같은 답을 만듦.
서버는 낸 답이 이 답과 같은지만 확인함. 만드는 방법을 바꾸면 양쪽을 함께 바꿔야 함."""
import functools
from core.daily_games import Rng, fnv1a

_SD_PEERS = []
for _i in range(81):
    _r, _c = divmod(_i, 9); _s = {_r * 9 + k for k in range(9)} | {k * 9 + _c for k in range(9)}
    _s |= {(_r - _r % 3 + a) * 9 + _c - _c % 3 + b for a in range(3) for b in range(3)}; _s.discard(_i); _SD_PEERS.append(tuple(_s))
@functools.lru_cache(maxsize=16)
def sd_solution(day, diff):
    r, a = Rng(fnv1a(day + diff + "maeiltool")), [0] * 81
    def fill(i):
        if i == 81: return True
        vs = list(range(1, 10))
        for k in range(8, 0, -1):
            j = int(r() * (k + 1)); vs[k], vs[j] = vs[j], vs[k]
        for v in vs:
            if all(a[j] != v for j in _SD_PEERS[i]):
                a[i] = v
                if fill(i + 1): return True
                a[i] = 0
        return False
    fill(0)
    return tuple(a)

