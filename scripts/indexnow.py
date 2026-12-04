"""사이트맵의 모든 주소를 IndexNow(빙·네이버·얀덱스 공용)에 알립니다. python3 scripts/indexnow.py"""
import json, re, sys, urllib.request, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from config import SITE_URL, INDEXNOW_KEY
sm = (pathlib.Path(__file__).resolve().parent.parent / "dist" / "sitemap.xml").read_text()
urls = re.findall(r"<loc>([^<]+)</loc>", sm)
host = SITE_URL.split("//")[1]
body = json.dumps({"host": host, "key": INDEXNOW_KEY, "keyLocation": f"{SITE_URL}/{INDEXNOW_KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", body, {"Content-Type": "application/json; charset=utf-8"})
with urllib.request.urlopen(req, timeout=20) as r:
    print(r.status, len(urls), "개 주소 전송")
