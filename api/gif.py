"""동영상 → GIF (POST /api/gif). 파일은 임시 폴더에서 바꾸고 바로 지움."""
import collections, os, pathlib, subprocess, tempfile, threading, time, urllib.parse
from api.common import ORIGINS, client_ip, lock
from api.visits import log_hit

MAX_UPLOAD = 50 * 1024 * 1024
GIF_SLOTS = threading.BoundedSemaphore(2)      # 동시에 2건까지만 변환
FFMPEG = "/opt/homebrew/bin/ffmpeg"
HOURLY = 30                                   # 한 사람(IP)당 시간당 GIF 변환 횟수
UPLOAD_SECONDS = 300                          # 영상 업로드에 허용하는 최대 시간
_hits, _busy = collections.defaultdict(list), set()

class GifApi:
    def gif_post(self, u):
        origin = self.headers.get("Origin")
        if origin not in ORIGINS:                     # 다른 사이트·스크립트가 이 변환기를 가져다 쓰는 것 차단 (브라우저는 항상 Origin을 보냄)
            return self.fail(403, "이 사이트에서만 쓸 수 있습니다.")
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: n = 0
        if n <= 0 or n > MAX_UPLOAD:
            return self.fail(413, "50MB 이하 영상만 변환할 수 있습니다.")
        ip, now = client_ip(self), time.time()
        with lock:                                   # 한 사람은 동시에 1건, 시간당 HOURLY건까지
            if len(_hits) > 5000: _hits.clear()       # 기록이 무한히 쌓이지 않게
            hits = _hits[ip] = [t for t in _hits[ip] if now - t < 3600]
            ok = ip not in _busy and len(hits) < HOURLY
            if ok: hits.append(now); _busy.add(ip)
        if not ok:
            return self.fail(429, "변환 횟수가 많습니다. 잠시 후 다시 시도하세요.")
        try:
            self.convert(u, n)
        finally:
            with lock: _busy.discard(ip)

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
