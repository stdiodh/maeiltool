"""api/ 파일들이 함께 쓰는 것: 폴더 자리, 한국 시간, 부를 수 있는 사이트, 방문자 IP, 횟수 제한."""
import datetime, pathlib, threading, time

ROOT = pathlib.Path(__file__).parent.parent
KST = datetime.timezone(datetime.timedelta(hours=9))
ORIGINS = ("https://maeiltool.com", "http://127.0.0.1:8090", "http://localhost:8090")
lock = threading.Lock()   # 메모리에 두는 횟수·임의값을 고칠 때

def kst_day():
    return datetime.datetime.now(KST).strftime("%Y%m%d")

def client_ip(h):
    # Cloudflare 터널을 거친 요청은 실제 방문자 IP가 이 헤더에 들어 있음 (서버는 127.0.0.1에만 열려 있음)
    return h.headers.get("CF-Connecting-IP") or h.client_address[0]

def over_limit(store, key, cap):
    """key가 최근 1시간에 cap번을 넘었으면 True, 아니면 한 번 더 세고 False. store는 쓰임마다 따로 둔 defaultdict(list)"""
    now = time.time()
    with lock:
        if len(store) > 20000: store.clear()   # 기록이 무한히 쌓이지 않게
        hits = store[key] = [t for t in store[key] if now - t < 3600]
        if len(hits) >= cap: return True
        hits.append(now)
    return False
