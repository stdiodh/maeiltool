# 사이트 설정. 값을 바꾼 뒤 `python3 build.py`로 다시 만들면 반영됩니다.
import os

SITE_NAME = "매일툴"
# 실제 도메인이 정해지면 바꾸세요 (끝에 / 없이). canonical·공유 미리보기·sitemap에 쓰입니다.
SITE_URL = os.environ.get("SITE_URL", "https://maeiltool.com")
# AdSense 게시자 ID (예: ca-pub-1234567890123456). 비워 두면 광고 코드가 들어가지 않습니다.
ADSENSE_CLIENT = os.environ.get("ADSENSE_CLIENT", "ca-pub-9941884395591385")
# 수동 광고 단위 ID (AdSense > 광고 > 광고 단위별 > 디스플레이 광고). 자리마다 하나씩 만들어 넣습니다.
ADSENSE_SLOTS = {"top": "5251487242", "mid": "1715887716", "side": "3938405572"}   # top: 결과 아래, mid: 설명 중간, side: PC 오른쪽
# 광고 위치를 점선 상자로 미리 보기 (개발용). ADS_PREVIEW=1 python3 build.py
ADS_PREVIEW = os.environ.get("ADS_PREVIEW") == "1"
# 문의 이메일 (소개·개인정보처리방침 페이지에 표시)
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "contact@maeiltool.com")
# 서버 포트
PORT = int(os.environ.get("PORT", "8090"))

# 검색엔진 소유 확인 코드 (구글 서치 콘솔·네이버 서치어드바이저·빙 웹마스터에서 받은 meta content 값)
DAUM_VERIFY = "#DaumWebMasterTool:30bbecbc85f0959aae7350aadcd5f95b7c048645b7543fa8713bf1d22af6a1f6:gF204Is8/X13k/s8CuODvQ=="   # 다음 웹마스터도구 소유 확인 (robots.txt에 들어감)
VERIFY = {"google-site-verification": "", "naver-site-verification": "", "msvalidate.01": ""}
# IndexNow(빙·네이버·얀덱스에 새 페이지 알림) 키. 공개돼도 되는 값
INDEXNOW_KEY = "7dfc74fac3218cbced41a8671bfea331"
# 연봉별·출생 연도별 개별 페이지(pages/value_pages.py)를 검색에 공개할지.
# 애드센스 검토 중에는 False: 페이지는 열리지만 검색 제외(noindex)·광고 없음·사이트맵과 목록 링크에서 빠짐.
# 승인 후 True로 바꾸고 다시 빌드하면 공개됩니다. VALUE_PAGES=1 python3 build.py 로도 켤 수 있습니다.
VALUE_PAGES = os.environ.get("VALUE_PAGES") == "1"
