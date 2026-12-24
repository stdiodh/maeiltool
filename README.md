# 매일툴 (MaeilTool) · https://maeiltool.com

매일 쓰는 계산기·도구·파일 도구·두뇌 게임과 매일 갱신 환율을 한 사이트에 모은 광고 수익용 사이트입니다. Mac mini에서 직접 서비스합니다 (Cloudflare Tunnel).

- 무엇을 할지, 방문 목표와 실험 기록: [GROWTH.md](GROWTH.md)
- 폴더 구조, 이름 규칙, 새 계산기·도구·게임 만드는 법: [GUIDE.md](GUIDE.md)
- 아이콘·칭호 배지 그리는 법: [ICONS.md](ICONS.md)

## 무엇이 어디서 돌아가나

| 경로 | 내용 | 처리 위치 |
|---|---|---|
| `/calc/…` | 돈 계산(연봉 실수령액·대출·퇴직금·전월세·연말정산·부가세·예적금), 날짜·생활 계산 | 브라우저 |
| `/tools/…` | 글자수·사다리·뽑기·룰렛·QR·타이머, 반응속도·타자·짤 만들기 | 브라우저 (랭킹만 서버) |
| `/tools/image-compress/` 등 | 이미지 압축·크기·형식, PDF 합치기·나누기 | 브라우저 (파일을 올리지 않음) |
| `/tools/video-to-gif/` | 동영상 → GIF | Mac mini (ffmpeg, `/api/gif`) |
| `/games/…` | 10 만들기, 색 정렬, 블록, 숫자 합치기, 스도쿠, 네모 로직, 한붓그리기, 짝 맞추기, 단어 찾기 | 브라우저 + 오늘의 판·랭킹은 서버 |
| `/rates/`, `/rates/<통화>/` | 15개 통화 환율 (매일 09:20 갱신) | 빌드 때 만듦 |
| `/en/…` | 영문판 (해외 유입용, 한국어 짝 페이지와 hreflang 연결) | 위와 같음 |

어떤 페이지가 어느 묶음에 어떤 순서로 나오는지는 `pages/catalog.py` 한 파일에 있습니다.

## 실행 (launchd로 등록돼 있음)

- `kr.sseulmo.web`: 서버(`server.py`, 127.0.0.1:8090). 부팅 때 켜지고 꺼지면 다시 켬
- `kr.sseulmo.update`: 매일 09:20 `update.sh` (랭킹 DB·서명 키 사본 만들기 → 환율 받기 → 다시 빌드, 로그 `logs/update.log`). 사본은 `backups/`에 7일 치

이 폴더가 곧 운영본입니다. 매일 자동 빌드가 돌기 때문에 작업 중에도 `build.py`가 늘 성공하는 상태로 둡니다.

```bash
.venv/bin/python build.py
```

```bash
launchctl kickstart -k gui/$(id -u)/kr.sseulmo.web
```

```bash
ADS_PREVIEW=1 .venv/bin/python build.py
```

- 첫 줄: 문구·JS·CSS를 고친 뒤 다시 만들기
- 둘째 줄: `server.py`, `api/`, `core/`를 고친 뒤 서버 다시 켜기
- 셋째 줄: 광고 ID 없이 광고 자리를 점선 상자로 미리 보기

`.venv`에는 공유 이미지용 Pillow가 있습니다. 시스템 python3로 빌드하면 공유 이미지 만들기만 건너뜁니다.

## 설정 (`config.py`)

- `SITE_URL`: https://maeiltool.com
- `ADSENSE_CLIENT`, `ADSENSE_SLOTS`: 수동 광고 단위(top 결과 아래, mid 설명 중간, side PC 오른쪽). 자동 광고는 쓰지 않습니다
- `VALUE_PAGES`: `True`면 숨겨 둔 쪽(학점·전기요금·주유비·수면·세계 시간, 타이머·QR·룰렛·BMI, 연봉별·연도별 쪽)이 **모두 한꺼번에** 공개됩니다. 애드센스 승인 뒤에도 바로 켜지 말고, GROWTH.md 달력대로 나눠 열 수 있게 고친 다음 씁니다
- `VERIFY`, `DAUM_VERIFY`, `verify/*.html`: 검색엔진 소유 확인 (지우지 않음)
- 빙·네이버·얀덱스 빠른 색인: `python3 scripts/indexnow.py` (새 페이지를 만든 뒤 한 번)

## 보안 (server.py, api/)

- 127.0.0.1에만 열리고 Cloudflare 터널로만 외부 접속. `dist/` 밖 파일은 못 읽음(경로 탈출 차단).
- 헤더: CSP `frame-ancestors 'self'`, X-Frame-Options, nosniff, Referrer-Policy, Permissions-Policy, HSTS. http·www → https 기본 주소로 301.
- `/api/gif`: 50MB 제한, 다른 사이트(Origin)에서 호출 차단, 방문자 IP당 동시 1건·시간당 30건, 전체 동시 2건, 90초 제한, 임시 파일 즉시 삭제. ffmpeg는 `brew upgrade ffmpeg`로 가끔 업데이트.
- 랭킹 API: 다른 사이트에서 호출 차단, 시작 표(서명)로 시간 확인, 점수는 낸 수를 서버가 다시 두어 계산, 닉네임 검사(`core/namefilter.py`, 운영자 추가는 `scripts/names.py`).
- 화면 코드: 사용자가 입력한 글은 HTML이 아닌 글자로만 넣음(XSS 차단).
- 저장소가 공개이므로 비밀 키·DB·로그·터널 정보는 `.gitignore`에 둡니다.

## 매년 확인할 것

- 1월: 국민연금·건강보험·장기요양·고용보험 요율, 소득세 간이세액표 개정 여부 (`core/salary.py`와 `assets/salarycalc.js`를 같이 고침. `node scripts/check_salary.js`가 둘이 같은지 확인)
- 1월, 최저임금 고시 때: 실업급여 하루 상한·하한 (`assets/unemp.js`의 `UB_YEAR`, `pages/calc_money.py`의 `UNEMP` 문구)
- 소득세법이 바뀔 때: 퇴직소득 공제·세율 (`assets/severance.js`의 `RT_YEARS`·`RT_PAY`·`RT_RATE`)
- 계산을 고친 뒤: `scripts/check.sh` (계산·서버·구조를 한 번에 확인)
- 7월: 국민연금 기준소득월액 상·하한 (현재 41만~659만, 2026.7~2027.6)
- 최저임금 고시 때(8월): `pages/value_pages.py`의 `MIN_WAGE`, `pages/calc_life.py` 주휴수당 문구, `assets/wage.js`
- 기준금리 변경 때: `pages/calc_money.py`의 `RENT_RATE`, `BASE_RATE_NOTE` (현재 3.25% → 전환율 5.25%)
