"""비밀 키로 만드는 값: 판 씨앗, 게임 시작 표, 도전장 서명. 키를 읽는 곳은 이 파일뿐임."""
import base64, collections, hashlib, hmac, json, os, re, secrets, time, urllib.parse
from api.common import ORIGINS, ROOT, client_ip, lock, over_limit

# 친구 도전 링크: 기록을 서버가 서명해 주소를 고쳐 쓰면 맞지 않게 함. 서명 키는 저장소에 올리지 않는 파일에 처음 한 번 만들어 둠
CHALLENGE_KEY_FILE = ROOT / "data" / "challenge.key"
CHALLENGE_KINDS = {"reaction": (80, 2000), "make10": (1, 216),   # 도구별로 사람이 낼 수 있는 기록 범위
                   "sudoku-easy": (45, 14400), "sudoku-normal": (75, 14400), "sudoku-hard": (105, 14400), "nono": (20, 14400), "stroke": (15, 14400), "match": (10015, 99999), "words-ko": (20, 14400), "words-en": (20, 14400),   # 스도쿠는 초
                   "typing-ko": (10, 2500), "typing-ko-long": (10, 2500), "typing-en": (3, 300), "typing-en-long": (3, 300)}
CHALLENGE_HOURLY = 60
_ch_ips, _ch_key = collections.defaultdict(list), []

def challenge_key():
    if not _ch_key:
        with lock:
            if not _ch_key:
                if not CHALLENGE_KEY_FILE.exists():
                    CHALLENGE_KEY_FILE.parent.mkdir(exist_ok=True)
                    fd = os.open(CHALLENGE_KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                    with os.fdopen(fd, "wb") as f: f.write(secrets.token_bytes(32))
                _ch_key.append(CHALLENGE_KEY_FILE.read_bytes())
    return _ch_key[0]

def keyed(msg):
    # 서버 비밀 키로 만든 HMAC-SHA256 32바이트. 판 씨앗·시작 표·도전장 서명·비밀번호 모두 여기서 (msg 앞머리로 쓰임을 나눔)
    return hmac.new(challenge_key(), msg.encode(), hashlib.sha256).digest()

DEV = re.compile(r"[0-9a-f]{16}")   # 브라우저가 만든 기기 번호

def dev_ok(dev):
    return isinstance(dev, str) and DEV.fullmatch(dev)

def challenge_sig(kind, v, t):
    mac = keyed(f"{kind}|{v}|{t}")[:12]
    return base64.urlsafe_b64encode(mac).decode().rstrip("=")

def challenge_read(kind, token):
    # "268.1a2b3c.서명" 꼴. 맞으면 기록 숫자, 아니면 None
    m = re.fullmatch(r"(\d{1,5})\.([0-9a-f]{1,10})\.([A-Za-z0-9_-]{16})", token or "")
    if not m or kind not in CHALLENGE_KINDS: return None
    v, t, sig = int(m.group(1)), m.group(2), m.group(3)
    lo, hi = CHALLENGE_KINDS[kind]
    if not lo <= v <= hi or not hmac.compare_digest(sig, challenge_sig(kind, v, t)): return None
    return v
def start_token(g, day):
    t = format(int(time.time() * 1000), "x"); body = f"{g}|{day}|{t}"
    return f"{day}.{t}.{base64.urlsafe_b64encode(keyed(body)[:12]).decode().rstrip('=')}"

def read_start(g, tok):
    m = re.fullmatch(r"(\d{8})\.([0-9a-f]{1,14})\.([A-Za-z0-9_-]{16})", tok or "")
    if not m: return None
    day, t, sig = m.groups()
    ok = base64.urlsafe_b64encode(keyed(f"{g}|{day}|{t}")[:12]).decode().rstrip("=")
    return (day, int(t, 16) / 1000) if hmac.compare_digest(ok, sig) else None

class ChallengeApi:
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
        if over_limit(_ch_ips, client_ip(self), CHALLENGE_HOURLY): return self.send_json(429, {})
        try: d = json.loads(self.rfile.read(n))
        except ValueError: return self.send_json(400, {})
        k, v = (d.get("k"), d.get("v")) if isinstance(d, dict) else (None, None)
        if k not in CHALLENGE_KINDS or type(v) is not int or not CHALLENGE_KINDS[k][0] <= v <= CHALLENGE_KINDS[k][1]:
            return self.send_json(400, {})
        t = format(int(time.time()), "x")
        return self.send_json(200, {"c": f"{v}.{t}.{challenge_sig(k, v, t)}"})
