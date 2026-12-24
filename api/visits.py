"""방문 기록 (POST /api/hit → logs/hits.jsonl). 운영 대시보드가 이 파일을 읽으므로 칸 이름을 바꾸면 대시보드·개인정보처리방침도 같이 고침."""
import collections, datetime, hashlib, ipaddress, json, os, re, secrets, threading, time, urllib.parse
from api.common import KST, ORIGINS, ROOT, client_ip, lock, over_limit

HITS_LOG = ROOT / "logs" / "hits.jsonl"
HIT_HOURLY = 120                              # 한 사람(IP)당 시간당 방문 기록 수
HIT_GLOBAL_HOURLY = 30000                     # 전체 시간당 기록 상한 (여러 IP로 디스크를 채우는 공격 대비)
HIT_MAX_BYTES = 512 * 1024 * 1024             # 기록 파일이 이 크기를 넘으면 더 쓰지 않음
SAFE_PATH = re.compile(r"/[A-Za-z0-9/_.~%-]*")
SAFE_HOST = re.compile(r"[a-z0-9.-]+")
BOT = re.compile(r"bot|crawl|spider|slurp|headless", re.I)
MOBILE = re.compile(r"Mobi|Android|iPhone|iPad", re.I)
_hit_ips, _salt, _log_lock, _global = collections.defaultdict(list), ["", ""], threading.Lock(), [0, 0]

def visitor_id(ip, ua):
    # 같은 날 같은 방문자를 구분만 하고, IP·브라우저 원본은 남기지 않음. 임의값은 메모리에만 두고 한국 시간 자정마다 바꿈
    today = datetime.datetime.now(KST).strftime("%Y%m%d")
    with lock:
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
EXCLUDE_FILE = ROOT / "data" / "exclude_ips.txt"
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

class VisitApi:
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
            if over_limit(_hit_ips, ip, HIT_HOURLY): return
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
