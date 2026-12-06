"""정적 페이지(dist/)를 내보내고 /api/gif 변환만 처리하는 작은 서버. python3 server.py"""
import functools
import sqlite3, random
import http.server, socketserver, subprocess, tempfile, threading, pathlib, urllib.parse, os, gzip, io, time, collections, json, hashlib, hmac, base64, secrets, re, datetime, ipaddress
from config import PORT
import namefilter, typing_texts, daily_games, puzzles, dailyset

DIST = pathlib.Path(__file__).parent / "dist"
MAX_UPLOAD = 50 * 1024 * 1024
GIF_SLOTS = threading.BoundedSemaphore(2)      # 동시에 2건까지만 변환
FFMPEG = "/opt/homebrew/bin/ffmpeg"
ORIGINS = ("https://maeiltool.com", "http://127.0.0.1:8090", "http://localhost:8090")
HOURLY = 30                                   # 한 사람(IP)당 시간당 GIF 변환 횟수
UPLOAD_SECONDS = 300                          # 영상 업로드에 허용하는 최대 시간
MAX_CONN = 512                                # 동시에 처리하는 연결 수 상한 (연결 폭주로 서버가 멈추지 않게)
_hits, _busy, _lock = collections.defaultdict(list), set(), threading.Lock()
EN = {'없는 주소입니다.': 'Not found.',
      '50MB 이하 영상만 변환할 수 있습니다.': 'Videos up to 50MB only.',
      '지금 변환 요청이 많습니다. 잠시 후 다시 시도하세요.': 'The server is busy. Please try again shortly.',
      '변환 시간이 너무 오래 걸립니다. 길이나 크기를 줄여 보세요.': 'Conversion took too long. Try a shorter clip or smaller size.',
      '이 영상은 변환하지 못했습니다. 시작 시간이 영상 길이 안에 있는지 확인하세요.': 'Could not convert this video. Check that the start time is within the video.',
      '변환 횟수가 많습니다. 잠시 후 다시 시도하세요.': 'Too many conversions. Please try again later.',
      '이 사이트에서만 쓸 수 있습니다.': 'Only available on this site.',
      '업로드가 너무 오래 걸립니다. 다시 시도하세요.': 'The upload took too long. Please try again.',
      '업로드가 중간에 끊겼습니다. 다시 시도하세요.': 'The upload was interrupted. Please try again.'}

HITS_LOG = pathlib.Path(__file__).parent / "logs" / "hits.jsonl"
HIT_HOURLY = 120                              # 한 사람(IP)당 시간당 방문 기록 수
HIT_GLOBAL_HOURLY = 30000                     # 전체 시간당 기록 상한 (여러 IP로 디스크를 채우는 공격 대비)
HIT_MAX_BYTES = 512 * 1024 * 1024             # 기록 파일이 이 크기를 넘으면 더 쓰지 않음
SAFE_PATH = re.compile(r"/[A-Za-z0-9/_.~%-]*")
SAFE_HOST = re.compile(r"[a-z0-9.-]+")
BOT = re.compile(r"bot|crawl|spider|slurp|headless", re.I)
MOBILE = re.compile(r"Mobi|Android|iPhone|iPad", re.I)
KST = datetime.timezone(datetime.timedelta(hours=9))
_hit_ips, _salt, _log_lock, _global = collections.defaultdict(list), ["", ""], threading.Lock(), [0, 0]

def visitor_id(ip, ua):
    # 같은 날 같은 방문자를 구분만 하고, IP·브라우저 원본은 남기지 않음. 임의값은 메모리에만 두고 한국 시간 자정마다 바꿈
    today = datetime.datetime.now(KST).strftime("%Y%m%d")
    with _lock:
        if _salt[0] != today: _salt[0], _salt[1] = today, secrets.token_hex(16)
        salt = _salt[1]
    return hashlib.sha256((salt + ip + ua).encode()).hexdigest()[:16]

def log_hit(rec):
    with _log_lock:
        hour = int(time.time() // 3600)
        if _global[0] != hour: _global[0], _global[1] = hour, 0
        if _global[1] >= HIT_GLOBAL_HOURLY: return
        if HITS_LOG.exists() and HITS_LOG.stat().st_size > HIT_MAX_BYTES: return
        _global[1] += 1
        HITS_LOG.parent.mkdir(exist_ok=True)
        with open(HITS_LOG, "a") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")

# 운영자 본인 IP: 이 주소에서 온 방문은 통계에 넣지 않음. 저장소에 올리지 않는 파일(data/exclude_ips.txt)에 한 줄에 하나씩, 192.168.0.0/24 같은 범위도 됨
EXCLUDE_FILE = pathlib.Path(__file__).parent / "data" / "exclude_ips.txt"
_excl = {"mtime": None, "nets": []}
_purged = set()   # 오늘 이미 지운 방문자 값 (한국 시간 날짜와 함께)

def excluded(ip):
    try: m = EXCLUDE_FILE.stat().st_mtime
    except OSError: m = 0
    if m != _excl["mtime"]:   # 파일을 고치면 서버를 다시 켜지 않아도 바로 적용
        nets = []
        if m:
            for line in EXCLUDE_FILE.read_text().splitlines():
                line = line.split("#")[0].strip()
                if line:
                    try: nets.append(ipaddress.ip_network(line, strict=False))
                    except ValueError: pass
        _excl["mtime"], _excl["nets"] = m, nets
    try: a = ipaddress.ip_address(ip)
    except ValueError: return False
    return any(a in n for n in _excl["nets"])

def purge_today(v):
    # 제외 IP에서 온 기기가 오늘 앞서 남긴 기록을 지움 (같은 날·같은 IP·같은 브라우저여야 같은 값이 나옴)
    day = datetime.datetime.now(KST)
    key = (day.strftime("%Y%m%d"), v)
    if key in _purged: return
    _purged.add(key)
    if len(_purged) > 1000: _purged.clear()
    start = int(day.replace(hour=0, minute=0, second=0, microsecond=0).timestamp())
    with _log_lock:
        if not HITS_LOG.exists() or HITS_LOG.stat().st_size > 64 * 1024 * 1024: return
        lines = HITS_LOG.read_text().splitlines(keepends=True)
        def mine(l):
            try: d = json.loads(l); return d.get("v") == v and d.get("t", 0) >= start
            except ValueError: return False
        keep = [l for l in lines if not mine(l)]
        if len(keep) != len(lines):
            tmp = HITS_LOG.with_suffix(".tmp")
            tmp.write_text("".join(keep)); os.replace(tmp, HITS_LOG)

INAPP = [("kakaotalk", re.compile(r"KAKAOTALK", re.I)), ("naver", re.compile(r"NAVER\(inapp")), ("instagram", re.compile(r"Instagram")),
         ("facebook", re.compile(r"FBAN|FBAV")), ("line", re.compile(r"\bLine/")), ("band", re.compile(r"BAND/")), ("daum", re.compile(r"DaumApps")),
         ("everytime", re.compile(r"everytimeApp", re.I)), ("threads", re.compile(r"Barcelona"))]
UTM = re.compile(r"[a-z0-9_.-]{1,40}")

# 친구 도전 링크: 기록을 서버가 서명해 주소를 고쳐 쓰면 맞지 않게 함. 서명 키는 저장소에 올리지 않는 파일에 처음 한 번 만들어 둠
CHALLENGE_KEY_FILE = pathlib.Path(__file__).parent / "data" / "challenge.key"
CHALLENGE_KINDS = {"reaction": (80, 2000), "make10": (1, 216),   # 도구별로 사람이 낼 수 있는 기록 범위
                   "sudoku-easy": (45, 14400), "sudoku-normal": (75, 14400), "sudoku-hard": (105, 14400), "nono": (20, 14400), "stroke": (15, 14400), "match": (10015, 99999), "words-ko": (20, 14400), "words-en": (20, 14400),   # 스도쿠는 초
                   "typing-ko": (10, 2500), "typing-ko-long": (10, 2500), "typing-en": (3, 300), "typing-en-long": (3, 300)}
CHALLENGE_HOURLY = 60
_ch_ips, _ch_key = collections.defaultdict(list), []

def challenge_key():
    if not _ch_key:
        with _lock:
            if not _ch_key:
                if not CHALLENGE_KEY_FILE.exists():
                    CHALLENGE_KEY_FILE.parent.mkdir(exist_ok=True)
                    fd = os.open(CHALLENGE_KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                    with os.fdopen(fd, "wb") as f: f.write(secrets.token_bytes(32))
                _ch_key.append(CHALLENGE_KEY_FILE.read_bytes())
    return _ch_key[0]

def challenge_sig(kind, v, t):
    mac = hmac.new(challenge_key(), f"{kind}|{v}|{t}".encode(), hashlib.sha256).digest()[:12]
    return base64.urlsafe_b64encode(mac).decode().rstrip("=")

def challenge_read(kind, token):
    # "268.1a2b3c.서명" 꼴. 맞으면 기록 숫자, 아니면 None
    m = re.fullmatch(r"(\d{1,5})\.([0-9a-f]{1,10})\.([A-Za-z0-9_-]{16})", token or "")
    if not m or kind not in CHALLENGE_KINDS: return None
    v, t, sig = int(m.group(1)), m.group(2), m.group(3)
    lo, hi = CHALLENGE_KINDS[kind]
    if not lo <= v <= hi or not hmac.compare_digest(sig, challenge_sig(kind, v, t)): return None
    return v

# ---------- 오늘의 판·랭킹 (10 만들기) ----------
# 모두가 같은 날 같은 판을 받고, 점수 대신 '어디를 묶었는지'를 받아 서버가 같은 판에서 다시 계산함 (점수 숫자를 고쳐 보내도 소용없음)
GAMES_DB = pathlib.Path(__file__).parent / "data" / "games.db"
M10_COLS, M10_ROWS, M10_TIME = 8, 12, 120
RANK_HOURLY = 40
KEEP_DAYS = 30            # 랭킹은 최근 30일만 보관 (기기당 하루 한 줄, 그보다 오래된 날은 자동 삭제)
DAY_CAP = 20000           # 하루 기록 수 상한 (넘으면 그날 꼴찌보다 높은 점수만 들어감)
_pruned = [""]
_db_lock, _rank_ips = threading.Lock(), collections.defaultdict(list)

def kst_day():
    return datetime.datetime.now(KST).strftime("%Y%m%d")

def db():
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

def m10_board(day):
    # 날짜와 비밀 키로 섞은 판: 키를 모르면 내일 판을 미리 알 수 없음
    rng = random.Random(hmac.new(challenge_key(), f"make10|{day}".encode(), hashlib.sha256).digest())
    if day >= M10_V2_FROM: return m10_layered(rng)
    while True:
        g = [rng.randint(1, 9) for _ in range(M10_COLS * M10_ROWS)]
        r = sum(g) % 10
        if r:
            i = rng.randrange(len(g)); g[i] = (g[i] - r - 1) % 9 + 1
            if sum(g) % 10: continue
        return g

def m10_replay(day, moves):
    g = m10_board(day)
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
    r, live = sd_prng(sd_hash(f"make10|{day}|{k}")), [i for i, v in enumerate(g) if v]
    for _ in range(20):
        vals = [g[i] for i in live]
        for i in range(len(vals) - 1, 0, -1):
            j = int(r() * (i + 1)); vals[i], vals[j] = vals[j], vals[i]
        for i, v in zip(live, vals): g[i] = v
        if m10_has_move(g): return True
    return False

# ---- 오늘의 스도쿠: 브라우저(sudoku.js)와 똑같은 방법으로 답을 만들어, 낸 답이 오늘 퍼즐의 답인지 확인 ----
SD_DIFFS = {"easy": 45, "normal": 75, "hard": 105}   # 난이도별로 사람이 풀 수 있는 가장 짧은 시간(초)
SD_MAX = 4 * 3600                                       # 시작 표는 4시간까지 (이어서 풀기 포함)
def _u32(x): return x & 0xFFFFFFFF
def _imul(a, b): return _u32(_u32(a) * _u32(b))
def sd_hash(s):
    h = 2166136261
    for ch in s: h = _imul(h ^ ord(ch), 16777619)
    return h
def sd_prng(seed):
    st = [_u32(seed)]
    def r():
        st[0] = _u32(st[0] + 0x6D2B79F5); x = st[0]
        t = _imul(x ^ (x >> 15), 1 | x)
        t = _u32(t + _imul(t ^ (t >> 7), 61 | t)) ^ t
        return _u32(t ^ (t >> 14)) / 4294967296
    return r
_SD_PEERS = []
for _i in range(81):
    _r, _c = divmod(_i, 9); _s = {_r * 9 + k for k in range(9)} | {k * 9 + _c for k in range(9)}
    _s |= {(_r - _r % 3 + a) * 9 + _c - _c % 3 + b for a in range(3) for b in range(3)}; _s.discard(_i); _SD_PEERS.append(tuple(_s))
@functools.lru_cache(maxsize=16)
def sd_solution(day, diff):
    r, a = sd_prng(sd_hash(day + diff + "maeiltool")), [0] * 81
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


def start_token(g, day):
    t = format(int(time.time() * 1000), "x"); body = f"{g}|{day}|{t}"
    return f"{day}.{t}.{base64.urlsafe_b64encode(hmac.new(challenge_key(), body.encode(), hashlib.sha256).digest()[:12]).decode().rstrip('=')}"

def read_start(g, tok):
    m = re.fullmatch(r"(\d{8})\.([0-9a-f]{1,14})\.([A-Za-z0-9_-]{16})", tok or "")
    if not m: return None
    day, t, sig = m.groups()
    ok = base64.urlsafe_b64encode(hmac.new(challenge_key(), f"{g}|{day}|{t}".encode(), hashlib.sha256).digest()[:12]).decode().rstrip("=")
    return (day, int(t, 16) / 1000) if hmac.compare_digest(ok, sig) else None

# ---- 오늘의 판 (블록 채우기·숫자 합치기·색 정렬): 판은 날짜와 비밀 키로 정하고, 낸 수를 daily_games로 다시 두어 확인 ----
PL_GAMES = {"merge": 0.05, "blocks": 0.2, "sort": 0.12}   # 게임별로 사람이 둘 수 있는 한 수당 가장 짧은 시간(초)
PL_MAX = 6 * 3600                                         # 시작 표는 6시간까지 (이어서 하기 포함)

def pl_seed(g, day):
    return int.from_bytes(hmac.new(challenge_key(), f"{g}|{day}".encode(), hashlib.sha256).digest()[:4], "big")

def pl_score(g, day, moves):
    seed = pl_seed(g, day)
    if g == "merge": return daily_games.mg_replay(seed, moves)
    if g == "blocks": return daily_games.bl_replay(seed, moves)
    return daily_games.st_replay(daily_games.st_board(seed), moves)

def pl_moves(moves):
    # 한 수에 몇 글자인지 게임마다 다르므로, 시간 검사에 쓸 대략의 수 개수
    return len(re.findall(r"[a-l]{2}|[0-2][0-7][0-7]|[A-Za-z]", moves))

# ---- 오늘의 퍼즐 (네모 로직 등): 서버가 오늘의 판을 내려 주고, 다 푼 답과 걸린 시간(초)을 확인. 빠를수록 위 ----
PZ_MIN = {"nono": 20, "stroke": 15, "match": 15, "words-ko": 20, "words-en": 20}       # 사람이 풀 수 있는 가장 짧은 시간(초). 한붓그리기는 세 판을 합친 시간
PZ_MAX = 4 * 3600           # 시작 표는 4시간까지 (이어서 풀기 포함)

@functools.lru_cache(maxsize=8)
def pz_board(g, day):
    seed = pl_seed(g, day)
    if g == "nono": return puzzles.nn_make(seed, 10)
    if g == "stroke": return puzzles.st_daily(seed)
    if g.startswith("words-"): return puzzles.ws_daily(seed, g[6:])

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

def pz_public(g, b, day=""):
    # 브라우저에 보내는 것: 답은 빼고 힌트만 (네모 로직은 하트 규칙이 시작된 판부터 답도 보냄: 틀린 칸을 바로 알려 주려고)
    if g == "nono": return {"n": b["n"], "rows": b["rows"], "cols": b["cols"]} | ({"sol": b["sol"], "lives": NN_LIVES, "pen": NN_PEN} if day >= NN_LIFE_DAY else {})
    if g == "stroke": return {"boards": [{k: x[k] for k in ("w", "h", "walls", "start")} for x in b]}
    if g.startswith("words-"): return b   # 낱말 목록은 보여 주는 문제라 그대로 (자리는 알려 주지 않음)

def pz_check(g, b, ans):
    if g == "nono": return isinstance(ans, str) and ans == b["sol"]
    if g == "stroke": return isinstance(ans, list) and len(ans) == len(b) and all(puzzles.st_check(x, a) for x, a in zip(b, ans))
    if g.startswith("words-"): return puzzles.ws_check(b, ans)
    return False

# ---- 짝 맞추기: 랭킹 판(20장)은 시작할 때마다 서버가 따로 섞고, 카드는 한 장씩 뒤집을 때만 알려 줌.
# 화면 코드를 들여다봐도 답을 알 수 없고, 뒤집은 횟수는 서버가 셈. 점수 = 맞춘 시도 횟수 × 1000 + 초 (적을수록 위)
MT_N = 20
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
        random.Random(hmac.new(challenge_key(), f"match|{tok}".encode(), hashlib.sha256).digest()).shuffle(f)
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
RX_MIN, RX_MAX = 100, 1500   # 한 판에 받는 범위 (100ms 미만은 신호를 보기 전에 누른 것으로 봄)

def rx_check(times, elapsed):
    """5판이 모두 사람이 낼 수 있는 범위이고, 시작 뒤 흐른 시간이 (판마다 최소 1초 기다림 + 반응 시간)보다 길어야 평균을 돌려줌"""
    if not isinstance(times, list) or len(times) != 5 or not all(type(x) is int and RX_MIN <= x <= RX_MAX for x in times): return None
    if elapsed + 2 < 5 * 1.0 + sum(times) / 1000: return None
    if len(set(times)) == 1: return None   # 다섯 판이 모두 같은 ms는 사람이 내기 어려움
    return round(sum(times) / 5)

def ty_lines(lang, day):
    # 날짜와 비밀 키로 고른 오늘의 글 (언어마다 하나, 모두에게 같음)
    pool = typing_texts.POOL[lang]
    return pool[int.from_bytes(hmac.new(challenge_key(), f"typing|{lang}|{day}".encode(), hashlib.sha256).digest()[:4], "big") % len(pool)]

def save_score(g, day, dev, name, score, now):
    """기기당 하루 한 줄: 더 좋은 기록일 때만 바꾸고, 이름은 늘 새 것으로. 하루 상한을 넘으면 꼴찌보다 좋은 기록만 받음"""
    asc = is_asc(g)
    better = (lambda a, b: a < b) if asc else (lambda a, b: a > b)
    GAMES_DB.parent.mkdir(exist_ok=True)
    with _db_lock, db() as c:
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
    _dist_cache.pop((g, day), None)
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

STAMP_FROM = "20261205"   # 도장이 생긴 날. 이보다 앞선 날짜는 받지 않음
CODE_ABC = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"   # 헷갈리는 0·O·1·I·L 뺌. 8자리 = 약 8,500억 가지
_code_ips = collections.defaultdict(list)
_code_fails = []          # 모든 곳에서 틀린 되살리기 (여러 IP로 나눠 맞히기를 막음)
CODE_FAIL_GLOBAL = 300    # 한 시간에 이보다 많이 틀리면 잠시 모두 막음
PIN_TRIES, PIN_LOCK = 5, 86400   # 한 코드에 비밀번호를 5번 틀리면 하루 잠금

def pin_hash(code, pin):
    return hmac.new(challenge_key(), f"pin|{code}|{pin}".encode(), hashlib.sha256).hexdigest()[:32]

def new_code(c):
    for _ in range(8):
        code = "".join(secrets.choice(CODE_ABC) for _ in range(8))
        if not c.execute("SELECT 1 FROM codes WHERE code=?", (code,)).fetchone(): return code
    raise RuntimeError("code")

def clean_days(v, today):
    """브라우저가 보낸 도장 날짜 목록(YYYYMMDD를 이어 붙인 글자)을 확인해 정렬된 겹치지 않는 목록으로"""
    if not isinstance(v, str) or len(v) > 8 * 400 or len(v) % 8 or (v and not v.isdigit()): return None   # 도장이 아직 없는 기기는 빈 글자
    out = set()
    for i in range(0, len(v), 8):
        d = v[i:i + 8]
        try: datetime.datetime.strptime(d, "%Y%m%d")
        except ValueError: return None
        if STAMP_FROM <= d <= today: out.add(d)
    return sorted(out)

def is_asc(g):
    # 스도쿠는 시간, 색 정렬은 옮긴 횟수, 반응속도는 ms가 적을수록 위
    return g.startswith("sudoku") or g in ("sort", "reaction") or g in PZ_MIN

_dist_cache = {}
def score_dist(c, g, day):
    """오늘 기록이 어떻게 퍼져 있는지: 아래위 2%를 뺀 범위를 8칸으로 나눈 사람 수. 5명 미만이면 None. 1분 동안 재사용"""
    k, now = (g, day), time.time()
    hit = _dist_cache.get(k)
    if hit and now - hit[0] < 60: return hit[1]
    v = sorted(r[0] for r in c.execute("SELECT score FROM scores WHERE g=? AND day=?", (g, day)))
    out = None
    if len(v) >= 5:
        lo, hi = v[int(len(v) * 0.02)], v[min(len(v) - 1, int(len(v) * 0.98))]
        if hi <= lo: hi = lo + 1
        n = [0] * 8
        for x in v: n[min(7, max(0, int((x - lo) / (hi - lo) * 8)))] += 1
        out = {"lo": lo, "hi": hi, "n": n}
    if len(_dist_cache) > 500: _dist_cache.clear()
    _dist_cache[k] = (now, out)
    return out

def ranking(g, day, dev=None):
    asc = is_asc(g)
    with _db_lock, db() as c:
        top = c.execute(f"SELECT s.name, s.score, st.n, st.best, st.wins FROM scores s LEFT JOIN stamps st ON st.dev = s.dev WHERE s.g=? AND s.day=? ORDER BY s.score {'ASC' if asc else 'DESC'}, s.t ASC LIMIT 50", (g, day)).fetchall()
        total = c.execute("SELECT COUNT(*) FROM scores WHERE g=? AND day=?", (g, day)).fetchone()[0]
        me = None
        if dev:
            row = c.execute("SELECT score, t, name FROM scores WHERE g=? AND day=? AND dev=?", (g, day, dev)).fetchone()
            if row:
                ahead = c.execute(f"SELECT COUNT(*) FROM scores WHERE g=? AND day=? AND (score{'<' if asc else '>'}? OR (score=? AND t<?))", (g, day, row[0], row[0], row[1])).fetchone()[0]
                me = {"rank": ahead + 1, "score": row[0], "name": namefilter.shown(row[2])}
        dist = score_dist(c, g, day)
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
            "year": {"y": yr, "top": [bt(*x) for x in ytop], "me": yme, "lv": g == "sort"}, "dist": dist, "asc": asc}

MOVED = {"/tools/make-10/": "/games/make-10/"}   # 게임을 /games/로 모으며 옮긴 주소

def client_ip(h):
    # Cloudflare 터널을 거친 요청은 실제 방문자 IP가 이 헤더에 들어 있음 (서버는 127.0.0.1에만 열려 있음)
    return h.headers.get("CF-Connecting-IP") or h.client_address[0]

class Handler(http.server.SimpleHTTPRequestHandler):
    server_version = "web"
    sys_version = ""
    timeout = 60   # 느리게 붙잡고 있는 연결은 끊음

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(DIST), **kw)

    def end_headers(self):
        p = self.path.split("?")[0]
        if (p.startswith("/assets/") or p.startswith("/og/")) and "v=" in self.path.partition("?")[2]:
            self.send_header("Cache-Control", "public, max-age=31536000, immutable")   # 주소의 ?v=는 내용이 바뀔 때만 바뀌므로 1년 동안 다시 묻지 않음
        elif p.startswith("/assets/") or p.startswith("/og/"):
            self.send_header("Cache-Control", "public, max-age=604800")       # 버전이 없는 주소는 1주일
        elif not p.startswith("/api/"):
            self.send_header("Cache-Control", "public, no-cache")   # 페이지는 매번 새로 확인 (고친 내용이 새로고침 한 번에 보이게). 파일 주소에 버전이 붙어 있어 부담 적음
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        # 다른 사이트가 이 페이지를 틀에 넣어 속이는 것(클릭재킹)과 스크립트 기준 주소 바꿔치기를 막음. 광고는 그대로 동작
        self.send_header("Content-Security-Policy", "frame-ancestors 'self'; base-uri 'self'; object-src 'none'; form-action 'self'")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if self.headers.get("CF-Visitor"):
            self.send_header("Strict-Transport-Security", "max-age=31536000")
        super().end_headers()

    def send_head(self):
        # 디렉터리 목록은 보여 주지 않고, 없는 주소는 404.html
        host = self.headers.get("Host", "")
        if host == "www.maeiltool.com" or '"http"' in self.headers.get("CF-Visitor", ""):   # www·http 주소는 https 기본 주소로 이동
            self.send_response(301)
            self.send_header("Location", "https://maeiltool.com" + self.path)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        moved = MOVED.get(self.path.split("?")[0])
        if moved:   # 옮긴 페이지는 새 주소로 영구 이동
            self.send_response(301)
            self.send_header("Location", moved)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        path = self.translate_path(self.path)
        if os.path.isdir(path):
            if not self.path.split("?")[0].endswith("/"):
                return super().send_head()   # /calc → /calc/ 로 이동
            path = os.path.join(path, "index.html")
        if not os.path.isfile(path):
            body = (DIST / "404.html").read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return io.BytesIO(body)
        # HTML·CSS·JS·SVG는 gzip
        ctype = self.guess_type(path)
        if "gzip" in self.headers.get("Accept-Encoding", "") and (
                ctype.startswith("text/") or ctype in ("application/javascript", "image/svg+xml", "application/xml")):
            data = gzip.compress(pathlib.Path(path).read_bytes(), 6)
            self.send_response(200)
            self.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.startswith("text/") else ""))
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            return io.BytesIO(data)
        return super().send_head()

    def log_message(self, fmt, *args):
        pass   # 접속 기록을 남기지 않음 (오류만 stderr)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/api/challenge":
            return self.challenge_get(u)
        if u.path == "/api/rank":
            q = urllib.parse.parse_qs(u.query)
            dev = (q.get("d") or [""])[0]
            g = (q.get("g") or ["make10"])[0]
            if g not in ("make10", "typing-ko", "typing-en", "reaction", *PL_GAMES, *PZ_MIN) and g.removeprefix("sudoku-") not in SD_DIFFS: return self.send_json(400, {})
            return self.send_json(200, ranking(g, kst_day(), dev if re.fullmatch(r"[0-9a-f]{16}", dev) else None))
        return super().do_GET()

    def send_json(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def challenge_limited(self):
        ip, now = client_ip(self), time.time()
        with _lock:
            if len(_ch_ips) > 20000: _ch_ips.clear()
            hits = _ch_ips[ip] = [t for t in _ch_ips[ip] if now - t < 3600]
            if len(hits) >= CHALLENGE_HOURLY: return True
            hits.append(now)
        return False

    def challenge_get(self, u):
        # 링크의 기록 확인: GET /api/challenge?k=reaction&c=토큰 → {"v": 268}
        q = urllib.parse.parse_qs(u.query)
        v = challenge_read((q.get("k") or [""])[0], (q.get("c") or [""])[0][:64])
        return self.send_json(200, {"v": v}) if v else self.send_json(400, {})

    def challenge_post(self):
        # 기록 서명: POST /api/challenge {"k": "reaction", "v": 268} → {"c": 토큰}. 이 사이트에서만, IP당 시간당 60번
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: n = -1
        if self.headers.get("Origin") not in ORIGINS or not 0 < n <= 256: return self.send_json(403, {})
        if self.challenge_limited(): return self.send_json(429, {})
        try: d = json.loads(self.rfile.read(n))
        except ValueError: return self.send_json(400, {})
        k, v = (d.get("k"), d.get("v")) if isinstance(d, dict) else (None, None)
        if k not in CHALLENGE_KINDS or type(v) is not int or not CHALLENGE_KINDS[k][0] <= v <= CHALLENGE_KINDS[k][1]:
            return self.send_json(400, {})
        t = format(int(time.time()), "x")
        return self.send_json(200, {"c": f"{v}.{t}.{challenge_sig(k, v, t)}"})

    def daily_post(self, path):
        # /api/daily {} → 오늘의 판과 시작 표. /api/score {tok, moves, name, d} → 다시 계산한 점수를 저장하고 순위를 돌려줌
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: n = -1
        if self.headers.get("Origin") not in ORIGINS or not 0 < n <= (24576 if path == "/api/pl" else 8192): return self.send_json(403, {})
        try: d = json.loads(self.rfile.read(n))
        except ValueError: return self.send_json(400, {})
        if not isinstance(d, dict): return self.send_json(400, {})
        if path == "/api/daily":
            day = kst_day()
            return self.send_json(200, {"day": day, "board": m10_board(day), "tok": start_token("make10", day)})
        if path == "/api/ty" and "tok" not in d: return self.typing_post(d, time.time())   # 글·시작 표 받기는 횟수 제한 없이
        if path == "/api/pl" and "tok" not in d and d.get("g") != "stage": return self.play_post(d, time.time())
        if path == "/api/rx" and "tok" not in d: return self.send_json(200, {"tok": start_token("reaction", kst_day())})
        if path == "/api/pz" and "tok" not in d: return self.puzzle_post(d, time.time())   # 오늘의 판·시작 표 받기는 횟수 제한 없이
        if path == "/api/mt": return self.match_post(d, time.time())   # 카드 뒤집기 (횟수는 판마다 서버가 셈)
        if path == "/api/stamp": return self.stamp_post(d, time.time())   # 도장·이어받기 코드 (따로 횟수 제한)
        ip, now = client_ip(self), time.time()
        with _lock:
            if len(_rank_ips) > 20000: _rank_ips.clear()
            hits = _rank_ips[ip] = [t for t in _rank_ips[ip] if now - t < 3600]
            if len(hits) >= RANK_HOURLY: return self.send_json(429, {})
            hits.append(now)
        if path == "/api/name":
            # 닉네임만 바꿈: 오늘 이 기기의 기록이 있으면 랭킹의 이름도 바로 바뀜
            dev = d.get("d")
            if not isinstance(dev, str) or not re.fullmatch(r"[0-9a-f]{16}", dev): return self.send_json(400, {"e": "bad"})
            name, why = namefilter.check(d.get("name"))
            if not name: return self.send_json(400, {"e": "name", "why": why})
            day = kst_day()
            if GAMES_DB.exists():
                with _db_lock, db() as c:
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
            st, dev = read_start("reaction", d.get("tok")), d.get("d")
            if not st or not isinstance(dev, str) or not re.fullmatch(r"[0-9a-f]{16}", dev): return self.send_json(400, {"e": "bad"})
            day, t0 = st
            avg = rx_check(d.get("times"), now - t0)
            if avg is None or now - t0 > 3600: return self.send_json(400, {"e": "bad"})
            name, why = namefilter.check(d.get("name"))
            if not name: return self.send_json(400, {"e": "name", "why": why})
            if day != kst_day(): return self.send_json(200, {"old": True})
            return self.send_json(200, save_score("reaction", day, dev, name, avg, now) | {"avg": avg})
        st = read_start("make10", d.get("tok"))
        dev = d.get("d")
        if not st or not isinstance(dev, str) or not re.fullmatch(r"[0-9a-f]{16}", dev): return self.send_json(400, {"e": "bad"})
        day, t0 = st
        moves = d.get("moves")
        score = m10_replay(day, moves)
        # 2분 판이라 시작 뒤 2분+여유 안에 끝나야 하고, 사람이 끌 수 있는 속도여야 함
        if score is None or not (now - t0 <= M10_TIME + 20) or (moves and now - t0 < len(moves) * 0.35): return self.send_json(400, {"e": "bad"})
        # 다 지우면 남은 초만큼 보너스: 브라우저가 잰 남은 시간과, 시작 표 뒤 실제로 흐른 시간으로 본 남은 시간(+여유) 중 작은 쪽
        left = d.get("left")
        if day >= M10_V2_FROM and score == M10_COLS * M10_ROWS and type(left) is int and left > 0:
            score += max(0, min(left, M10_TIME, int(M10_TIME - (now - t0)) + 20))
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        if day != kst_day(): return self.send_json(200, {"old": True, "score": score})   # 자정을 넘겨 끝난 판은 랭킹에 넣지 않음
        return self.send_json(200, save_score("make10", day, dev, name, score, now) | {"score": score})

    def typing_post(self, d, now):
        # {lang} → 오늘의 글과 시작 표. {tok, lang, typed, ms, name, d} → 친 글·시간으로 속도를 다시 계산해 랭킹에 올림
        lang = d.get("lang")
        if lang not in typing_texts.POOL: return self.send_json(400, {"e": "bad"})
        g = "typing-" + lang
        if "tok" not in d:
            day = kst_day()
            return self.send_json(200, {"day": day, "lines": ty_lines(lang, day), "tok": start_token(g, day)})
        st, dev = read_start(g, d.get("tok")), d.get("d")
        if not st or not isinstance(dev, str) or not re.fullmatch(r"[0-9a-f]{16}", dev): return self.send_json(400, {"e": "bad"})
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
        if not st or not isinstance(dev, str) or not re.fullmatch(r"[0-9a-f]{16}", dev) or not isinstance(moves, str) or not moves: return self.send_json(400, {"e": "bad"})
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
        if type(lv) is not int or not 1 <= lv <= 999 or type(seed) is not int or not -2**31 <= seed < 2**32 or not isinstance(dev, str) or not re.fullmatch(r"[0-9a-f]{16}", dev):
            return self.send_json(400, {"e": "bad"})
        if daily_games.st_replay(daily_games.st_make(lv, seed), moves) is None: return self.send_json(400, {"e": "bad"})
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        yr = kst_day()[:4]
        GAMES_DB.parent.mkdir(exist_ok=True)
        with _db_lock, db() as c:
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
        if not st or not isinstance(dev, str) or not re.fullmatch(r"[0-9a-f]{16}", dev) or type(t) is not int: return self.send_json(400, {"e": "bad"})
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
            if g == "nono" and day >= NN_LIFE_DAY:     # 하트 판: 기록으로 실수를 세어 벌점
                miss = nn_replay(b["sol"], d.get("log"))
                if miss is None: return self.send_json(400, {"e": "bad"})
                score = t + NN_PEN * miss
        if not (PZ_MIN[g] <= t <= now - t0 + 5) or now - t0 > PZ_MAX: return self.send_json(400, {"e": "time"})
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        return self.send_json(200, save_score(g, day, dev, name, score, now) | {"t": t, "s": score})

    def stamp_post(self, d, now):
        """도장과 이어받기 코드.
        {op: get, d} → 서버가 센 도장 {n, run, tier, code}. {op: code, d, days} → 코드를 만들거나 있던 코드를 돌려줌(이 기기 도장 날짜도 저장).
        {op: sync, d, days} → 코드가 있는 기기의 도장 날짜를 합침. {op: restore, code, pin} → 그 코드의 기기 번호·도장 날짜·닉네임 (IP당 시간당 10번)
        {op: rotate, d, pin, days} → 새 코드와 새 비밀번호로 바꿈 (예전 코드는 바로 못 씀).
        코드를 새로 만들 때와 바꿀 때는 비밀번호 4자리가 꼭 있어야 하고, 되살릴 때 코드와 비밀번호가 둘 다 맞아야 함"""
        op, dev, today = d.get("op"), d.get("d"), kst_day()
        if op == "restore":
            ip = client_ip(self)
            with _lock:
                if len(_code_ips) > 20000: _code_ips.clear()
                hits = _code_ips[ip] = [t for t in _code_ips[ip] if now - t < 3600]
                if len(hits) >= 10: return self.send_json(429, {})
                _code_fails[:] = [t for t in _code_fails if now - t < 3600]
                if len(_code_fails) >= CODE_FAIL_GLOBAL: return self.send_json(429, {})
                hits.append(now)
            code = re.sub(r"[\s-]", "", str(d.get("code") or "")).upper()
            pin = str(d.get("pin") or "")
            fail = lambda st, body: (_code_fails.append(now), self.send_json(st, body))[1]
            if not re.fullmatch(f"[{CODE_ABC}]{{8}}", code) or not re.fullmatch(r"\d{4}", pin): return fail(404, {})
            with _db_lock, db() as c:
                row = c.execute("SELECT dev, days, pin, fails, flast FROM codes WHERE code=?", (code,)).fetchone()
                if not row: return fail(404, {})
                if (row[3] or 0) >= PIN_TRIES and now - (row[4] or 0) < PIN_LOCK: return self.send_json(423, {})
                if not row[2] or not hmac.compare_digest(row[2], pin_hash(code, pin)):
                    fails = 1 if now - (row[4] or 0) >= PIN_LOCK else (row[3] or 0) + 1
                    c.execute("UPDATE codes SET fails=?, flast=? WHERE code=?", (fails, int(now), code))
                    c.commit()
                    return fail(404, {})   # 코드가 없는 것과 같은 답 (코드가 맞았는지 알려 주지 않음)
                c.execute("UPDATE codes SET fails=0 WHERE code=?", (code,))
                st = c.execute("SELECT n, run, last FROM stamps WHERE dev=?", (row[0],)).fetchone()
                nm = c.execute("SELECT name FROM yearly WHERE dev=? ORDER BY t DESC LIMIT 1", (row[0],)).fetchone()
            name = namefilter.check(nm[0])[0] if nm else None
            return self.send_json(200, {"d": row[0], "days": row[1], "n": st[0] if st else 0, "name": name or ""})
        if not isinstance(dev, str) or not re.fullmatch(r"[0-9a-f]{16}", dev): return self.send_json(400, {})
        if op == "get":
            if not GAMES_DB.exists(): return self.send_json(200, {"n": 0, "run": 0, "tier": 0})
            with _db_lock, db() as c:
                st = c.execute("SELECT n, run, last, best, wins FROM stamps WHERE dev=?", (dev,)).fetchone()
                code = c.execute("SELECT code FROM codes WHERE dev=?", (dev,)).fetchone()
            n = st[0] if st else 0
            prev = (datetime.datetime.strptime(today, "%Y%m%d") - datetime.timedelta(days=1)).strftime("%Y%m%d")
            return self.send_json(200, {"n": n, "run": st[1] if st and st[2] in (today, prev) else 0, "tier": dailyset.tier(n), "code": code[0] if code else "",
                                        "best": (st[3] or 0) if st else 0, "wins": (st[4] or 0) if st else 0, "rare": rare(st[3], st[4]) if st else ""})
        if op not in ("code", "sync", "rotate"): return self.send_json(400, {})
        pin = str(d.get("pin") or "")
        days = clean_days(d.get("days", ""), today)
        if days is None: return self.send_json(400, {})
        ip = client_ip(self)
        with _lock:
            hits = _code_ips["w" + ip] = [t for t in _code_ips["w" + ip] if now - t < 3600]
            if len(hits) >= 30: return self.send_json(429, {})
            hits.append(now)
        GAMES_DB.parent.mkdir(exist_ok=True)
        with _db_lock, db() as c:
            row = c.execute("SELECT code, days FROM codes WHERE dev=?", (dev,)).fetchone()
            if op == "sync" and not row: return self.send_json(200, {"code": ""})
            have = set(row[1][i:i + 8] for i in range(0, len(row[1]), 8)) if row else set()
            merged = "".join(sorted(have | set(days)))[-8 * 400:]
            if row and op != "rotate":
                c.execute("UPDATE codes SET days=?, t=? WHERE dev=?", (merged, int(now), dev))
                return self.send_json(200, {"code": row[0]})
            if not re.fullmatch(r"\d{4}", pin): return self.send_json(400, {"pin": True})   # 새 코드에는 비밀번호가 꼭 있어야 함
            code = new_code(c)
            if row: c.execute("DELETE FROM codes WHERE dev=?", (dev,))   # 새 코드로 바꾸면 예전 코드는 바로 사라짐
            c.execute("INSERT INTO codes (code, dev, days, t, pin, fails, flast) VALUES (?,?,?,?,?,0,0)", (code, dev, merged, int(now), pin_hash(code, pin)))
        return self.send_json(200, {"code": code})

    def match_post(self, d, now):
        # {tok} → 지금까지 맞춘 카드(이어서 하기). {tok, i} → i번 카드 그림, 두 번째 장이면 맞았는지와 횟수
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
        if not st or not isinstance(dev, str) or not re.fullmatch(r"[0-9a-f]{16}", dev) or type(t) is not int: return self.send_json(400, {"e": "bad"})
        day, t0 = st
        if day != kst_day(): return self.send_json(200, {"old": True})      # 자정을 넘긴 판은 랭킹에 넣지 않음
        # 낸 답이 오늘 퍼즐의 답이어야 하고, 시간은 시작 표 이후 실제로 흐른 시간 이하·사람이 풀 수 있는 시간 이상
        if not isinstance(grid, list) or tuple(grid) != sd_solution(day, diff): return self.send_json(400, {"e": "bad"})
        if not (SD_DIFFS[diff] <= t <= now - t0 + 5) or now - t0 > SD_MAX: return self.send_json(400, {"e": "time"})
        name, why = namefilter.check(d.get("name"))
        if not name: return self.send_json(400, {"e": "name", "why": why})
        return self.send_json(200, save_score(g, day, dev, name, t, now) | {"t": t})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/api/hit":
            return self.hit()
        if u.path == "/api/challenge":
            return self.challenge_post()
        if u.path in ("/api/daily", "/api/score", "/api/name", "/api/sd", "/api/ty", "/api/pl", "/api/rx", "/api/pz", "/api/mt", "/api/stamp"):
            return self.daily_post(u.path)
        if u.path != "/api/gif":
            return self.fail(404, "없는 주소입니다.")
        origin = self.headers.get("Origin")
        if origin not in ORIGINS:                     # 다른 사이트·스크립트가 이 변환기를 가져다 쓰는 것 차단 (브라우저는 항상 Origin을 보냄)
            return self.fail(403, "이 사이트에서만 쓸 수 있습니다.")
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: n = 0
        if n <= 0 or n > MAX_UPLOAD:
            return self.fail(413, "50MB 이하 영상만 변환할 수 있습니다.")
        ip, now = client_ip(self), time.time()
        with _lock:                                   # 한 사람은 동시에 1건, 시간당 HOURLY건까지
            if len(_hits) > 5000: _hits.clear()       # 기록이 무한히 쌓이지 않게
            hits = _hits[ip] = [t for t in _hits[ip] if now - t < 3600]
            ok = ip not in _busy and len(hits) < HOURLY
            if ok: hits.append(now); _busy.add(ip)
        if not ok:
            return self.fail(429, "변환 횟수가 많습니다. 잠시 후 다시 시도하세요.")
        try:
            self.convert(u, n)
        finally:
            with _lock: _busy.discard(ip)

    def hit(self):
        # 방문 기록 (sendBeacon). 응답은 항상 204, 잘못된 요청은 조용히 버림
        try:
            ua = self.headers.get("User-Agent", "")
            try: n = int(self.headers.get("Content-Length") or 0)
            except ValueError: n = -1
            if self.headers.get("Origin") not in ORIGINS or not 0 < n <= 2048 or not ua or BOT.search(ua):
                return
            body = self.rfile.read(n)
            ip, now = client_ip(self), time.time()
            with _lock:
                if len(_hit_ips) > 20000: _hit_ips.clear()
                hits = _hit_ips[ip] = [t for t in _hit_ips[ip] if now - t < 3600]
                if len(hits) >= HIT_HOURLY: return
                hits.append(now)
            if excluded(ip):   # 운영자 본인 방문: 남기지 않고, 이 기기가 오늘 앞서 남긴 기록도 지움
                purge_today(visitor_id(ip, ua)); return
            d = json.loads(body)
            p = d.get("p") if isinstance(d, dict) else None
            if not isinstance(p, str) or not SAFE_PATH.fullmatch(p[:200]): return   # 주소에 쓰는 글자만 (대시보드에 이상한 값이 들어가지 않게)
            r = d.get("r") if isinstance(d.get("r"), str) else ""
            host = (urllib.parse.urlparse(r).hostname or "")[:100] if r else ""
            if host == "maeiltool.com" or host.endswith(".maeiltool.com") or host in ("127.0.0.1", "localhost") or not SAFE_HOST.fullmatch(host or "x"): host = ""
            c = self.headers.get("CF-IPCountry", "")
            rec = {"t": int(now), "p": p[:200], "r": host, "v": visitor_id(ip, ua), "m": int(bool(MOBILE.search(ua))),
                   "c": c if re.fullmatch(r"[A-Z0-9]{2}", c) else ""}
            # 아래는 있을 때만 남기는 값: 광고 자리 수, 홈 화면 앱, 첫 페이지, utm 태그, 인앱 브라우저 이름 (UA 원본은 남기지 않음)
            ad = d.get("ad")
            if type(ad) is int and 0 <= ad <= 5: rec["ad"] = ad
            for k in ("a", "l"):
                if d.get(k) in (0, 1) and type(d.get(k)) is int: rec[k] = d[k]
            for k in ("us", "um", "uc"):
                v = d.get(k)
                if isinstance(v, str) and UTM.fullmatch(v): rec[k] = v
            if d.get("nt") in ("n", "r", "b"): rec["nt"] = d["nt"]   # 들어온 방식: 새로 열기·새로 고침·뒤로/앞으로
            ia = next((name for name, rx in INAPP if rx.search(ua)), None)
            if ia: rec["ia"] = ia
            log_hit(rec)
        except Exception:
            pass
        finally:
            self.send_response(204)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", "0")
            self.send_header("Connection", "close")   # 읽지 않고 버린 본문이 다음 요청과 섞이지 않게
            self.end_headers()
            self.close_connection = True

    def convert(self, u, n):
        q = urllib.parse.parse_qs(u.query)
        def num(k, d, lo, hi):
            try: return min(hi, max(lo, float(q.get(k, [d])[0])))
            except ValueError: return d
        start, dur = num("start", 0, 0, 36000), num("dur", 3, 0.5, 15)
        width, fps = int(num("width", 480, 160, 640)), int(num("fps", 15, 5, 20))
        with tempfile.TemporaryDirectory(prefix="gif-") as d:
            src, out = os.path.join(d, "in"), os.path.join(d, "out.gif")
            # 업로드를 먼저 다 받은 뒤에 변환 자리를 잡음: 아주 느리게 보내며 자리를 붙잡는 공격 차단
            left, deadline = n, time.time() + UPLOAD_SECONDS
            with open(src, "wb") as f:
                while left:
                    if time.time() > deadline:
                        return self.fail(408, "업로드가 너무 오래 걸립니다. 다시 시도하세요.")
                    chunk = self.rfile.read1(min(1 << 20, left))
                    if not chunk: break
                    f.write(chunk); left -= len(chunk)
            if left:
                return self.fail(400, "업로드가 중간에 끊겼습니다. 다시 시도하세요.")
            if not GIF_SLOTS.acquire(timeout=30):
                return self.fail(503, "지금 변환 요청이 많습니다. 잠시 후 다시 시도하세요.")
            try:
                vf = (f"fps={fps},scale={width}:-2:flags=lanczos,split[a][b];"
                      f"[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
                cmd = [FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-ss", f"{start:.2f}", "-t", f"{dur:.2f}",
                       # 일반 동영상 형식만 열도록 제한 (재생목록 형식으로 다른 파일을 읽는 공격 차단)
                       "-protocol_whitelist", "file", "-format_whitelist", "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi",
                       "-i", src, "-vf", vf, "-loop", "0", "-f", "gif", out]
                try:
                    r = subprocess.run(cmd, capture_output=True, timeout=90, preexec_fn=lambda: os.nice(10))   # 다른 서비스보다 낮은 우선순위
                except subprocess.TimeoutExpired:
                    return self.fail(504, "변환 시간이 너무 오래 걸립니다. 길이나 크기를 줄여 보세요.")
                if r.returncode or not os.path.exists(out) or os.path.getsize(out) == 0:
                    return self.fail(422, "이 영상은 변환하지 못했습니다. 시작 시간이 영상 길이 안에 있는지 확인하세요.")
                data = pathlib.Path(out).read_bytes()
                try: log_hit({"t": int(time.time()), "p": "/api/gif", "k": "gif"})
                except OSError: pass
            finally:
                GIF_SLOTS.release()
        self.send_response(200)
        self.send_header("Content-Type", "image/gif")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def fail(self, code, msg):
        if "lang=en" in self.path:
            msg = EN.get(msg, msg)
        b = msg.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(b)
        self.close_connection = True

class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    _slots = threading.BoundedSemaphore(MAX_CONN)

    def process_request(self, request, client_address):
        if not self._slots.acquire(blocking=False):   # 연결이 너무 많으면 새 연결은 바로 끊음
            self.shutdown_request(request); return
        try: super().process_request(request, client_address)
        except Exception: self._slots.release(); raise

    def process_request_thread(self, request, client_address):
        try: super().process_request_thread(request, client_address)
        finally: self._slots.release()

if __name__ == "__main__":
    import resource   # 기본 파일 열기 한도(256)로는 연결이 조금만 몰려도 새 접속을 못 받음
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    resource.setrlimit(resource.RLIMIT_NOFILE, (min(4096, hard), hard))
    print(f"http://127.0.0.1:{PORT}")
    Server(("127.0.0.1", PORT), Handler).serve_forever()
