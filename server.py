"""정적 페이지(dist/)를 내보내고 /api/*를 맡은 파일로 넘기는 서버. python3 server.py
주소를 나누는 일만 하고, 하는 일은 api/ (방문 기록·랭킹·게임·이어받기 코드·GIF)에 둠."""
import functools, gzip, http.server, io, json, os, pathlib, socketserver, threading, urllib.parse
from api.codes import CodeApi
from api.games import GameApi
from api.gif import GifApi
from api.sign import ChallengeApi
from api.visits import VisitApi
from config import PORT

DIST = pathlib.Path(__file__).parent / "dist"
MAX_CONN = 512                                # 동시에 처리하는 연결 수 상한 (연결 폭주로 서버가 멈추지 않게)
EN = {'없는 주소입니다.': 'Not found.',
      '50MB 이하 영상만 변환할 수 있습니다.': 'Videos up to 50MB only.',
      '지금 변환 요청이 많습니다. 잠시 후 다시 시도하세요.': 'The server is busy. Please try again shortly.',
      '변환 시간이 너무 오래 걸립니다. 길이나 크기를 줄여 보세요.': 'Conversion took too long. Try a shorter clip or smaller size.',
      '이 영상은 변환하지 못했습니다. 시작 시간이 영상 길이 안에 있는지 확인하세요.': 'Could not convert this video. Check that the start time is within the video.',
      '변환 횟수가 많습니다. 잠시 후 다시 시도하세요.': 'Too many conversions. Please try again later.',
      '이 사이트에서만 쓸 수 있습니다.': 'Only available on this site.',
      '업로드가 너무 오래 걸립니다. 다시 시도하세요.': 'The upload took too long. Please try again.',
      '업로드가 중간에 끊겼습니다. 다시 시도하세요.': 'The upload was interrupted. Please try again.'}

MOVED = {"/tools/make-10/": "/games/make-10/"}   # 게임을 /games/로 모으며 옮긴 주소

@functools.lru_cache(maxsize=64)
def _gzip_static(path, file_version):
    # 빌드가 dist를 바꿔치기하면 새 파일 버전으로 압축한다.
    return gzip.compress(path.read_bytes(), 6)

class Handler(VisitApi, ChallengeApi, GameApi, CodeApi, GifApi, http.server.SimpleHTTPRequestHandler):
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
            file = pathlib.Path(path)
            stat = file.stat()
            if stat.st_size <= 4 * 1024 * 1024:
                data = _gzip_static(file, (stat.st_ino, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size))
            else:
                data = gzip.compress(file.read_bytes(), 6)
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
            return self.rank_get(u)
        return super().do_GET()

    def send_json(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/api/hit":
            return self.hit()
        if u.path == "/api/challenge":
            return self.challenge_post()
        if u.path in ("/api/daily", "/api/score", "/api/name", "/api/sd", "/api/ty", "/api/pl", "/api/rx", "/api/pz", "/api/mt", "/api/stamp", "/api/jm"):
            return self.daily_post(u.path)
        if u.path == "/api/gif":
            return self.gif_post(u)
        return self.fail(404, "없는 주소입니다.")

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
