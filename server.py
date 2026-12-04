"""정적 페이지(dist/)를 내보내고 /api/gif 변환만 처리하는 작은 서버. python3 server.py"""
import http.server, socketserver, subprocess, tempfile, threading, pathlib, urllib.parse, os, gzip, io, time, collections
from config import PORT

DIST = pathlib.Path(__file__).parent / "dist"
MAX_UPLOAD = 50 * 1024 * 1024
GIF_SLOTS = threading.BoundedSemaphore(2)      # 동시에 2건까지만 변환
FFMPEG = "/opt/homebrew/bin/ffmpeg"
ORIGINS = ("https://maeiltool.com", "http://127.0.0.1:8090", "http://localhost:8090")
HOURLY = 30                                   # 한 사람(IP)당 시간당 GIF 변환 횟수
_hits, _busy, _lock = collections.defaultdict(list), set(), threading.Lock()
EN = {'없는 주소입니다.': 'Not found.',
      '50MB 이하 영상만 변환할 수 있습니다.': 'Videos up to 50MB only.',
      '지금 변환 요청이 많습니다. 잠시 후 다시 시도하세요.': 'The server is busy. Please try again shortly.',
      '변환 시간이 너무 오래 걸립니다. 길이나 크기를 줄여 보세요.': 'Conversion took too long. Try a shorter clip or smaller size.',
      '이 영상은 변환하지 못했습니다. 시작 시간이 영상 길이 안에 있는지 확인하세요.': 'Could not convert this video. Check that the start time is within the video.',
      '변환 횟수가 많습니다. 잠시 후 다시 시도하세요.': 'Too many conversions. Please try again later.',
      '이 사이트에서만 쓸 수 있습니다.': 'Only available on this site.'}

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
        if p.startswith("/assets/") or p.startswith("/og/"):
            self.send_header("Cache-Control", "public, max-age=604800")       # 주소에 ?v=가 붙어 바뀌면 새로 받음
        elif not p.startswith("/api/"):
            self.send_header("Cache-Control", "public, max-age=300, s-maxage=300")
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

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path != "/api/gif":
            return self.fail(404, "없는 주소입니다.")
        origin = self.headers.get("Origin")
        if origin and origin not in ORIGINS:          # 다른 사이트가 이 변환기를 가져다 쓰는 것 차단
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

    def convert(self, u, n):
        q = urllib.parse.parse_qs(u.query)
        def num(k, d, lo, hi):
            try: return min(hi, max(lo, float(q.get(k, [d])[0])))
            except ValueError: return d
        start, dur = num("start", 0, 0, 36000), num("dur", 3, 0.5, 15)
        width, fps = int(num("width", 480, 160, 640)), int(num("fps", 15, 5, 20))
        if not GIF_SLOTS.acquire(timeout=30):
            return self.fail(503, "지금 변환 요청이 많습니다. 잠시 후 다시 시도하세요.")
        try:
            with tempfile.TemporaryDirectory(prefix="gif-") as d:
                src, out = os.path.join(d, "in"), os.path.join(d, "out.gif")
                left = n
                with open(src, "wb") as f:
                    while left:
                        chunk = self.rfile.read(min(1 << 20, left))
                        if not chunk: break
                        f.write(chunk); left -= len(chunk)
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

if __name__ == "__main__":
    print(f"http://127.0.0.1:{PORT}")
    Server(("127.0.0.1", PORT), Handler).serve_forever()
