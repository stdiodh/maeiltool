# 매일툴 (MaeilTool) · https://maeiltool.com

매일 쓰는 도구 + 생활·돈 계산기 + 파일 도구 + 매일 갱신 환율을 한 사이트에 모은 광고 수익용 사이트. Mac mini에서 직접 서비스합니다 (Cloudflare Tunnel).

## 구성

| 경로 | 내용 | 처리 위치 |
|---|---|---|
| `/tools/counter/`, `ladder/`, `random/`, `qr/`, `timer/` | 글자수 세기, 사다리타기, 랜덤 뽑기, QR 코드, 타이머 (`daily.py` DAILY) | 브라우저 |
| `/calc/age/`, `dday/`, `wage/`, `percent/`, `dutch/`, `unit/`, `pyeong/` | 만 나이, D-day, 주휴수당, 퍼센트, 더치페이, 단위 변환, 평수 (`daily.py` LIFE) | 브라우저 |
| `/calc/salary/`, `/calc/salary-table/` | 연봉 실수령액 계산기, 연봉별 표 | 브라우저 |
| `/calc/loan/` | 대출 이자 (원리금균등·원금균등·만기일시) | 브라우저 |
| `/calc/severance/` | 퇴직금 | 브라우저 |
| `/calc/rent/` | 전월세 전환 (전환율 상한 5.25%) | 브라우저 |
| `/tools/image-compress/` | 이미지 압축·WebP 변환 | 브라우저 (업로드 없음) |
| `/tools/pdf-merge/` | PDF 합치기 (pdf-lib) | 브라우저 (업로드 없음) |
| `/tools/video-to-gif/` | 동영상 → GIF | Mac mini (ffmpeg, `/api/gif`) |
| `/rates/`, `/rates/<통화>/` | 15개 통화 환율 (매일 09:20 갱신) | 빌드 시 생성 |
| `/en/...` | 글자수·QR·타이머·파일 도구 3종 영어판 (해외 유입용, 한국어 쪽과 hreflang 연결) | 위와 같음 |

## 파일

- `build.py` — `dist/`에 전체 사이트 생성 (페이지, sitemap, robots, ads.txt, 공유 미리보기 이미지)
- `content.py`, `daily.py`, `content_en.py` — 페이지 문구·화면. **요율이 바뀌면 여기와 `assets/salary.js` 상수를 같이 고칠 것**
- `assets/` — CSS, 페이지별 JS, `vendor/pdf-lib.min.js` (1.17.1)
- `data/taxtable.json` — 근로소득 간이세액표 원문 데이터 (소득세법 시행령 별표2, 법제처 PDF에서 추출)
- `fetch_rates.py` — 환율 받기 (ExchangeRate-API 공개 엔드포인트, 키 없음)
- `server.py` — 127.0.0.1:8090에서 `dist/` 제공 + `/api/gif`
- `update.sh` — 환율 받기 + 다시 빌드

## 실행 (launchd로 등록돼 있음)

- `kr.sseulmo.web` — 서버, 부팅 시 자동 실행·꺼지면 다시 켬
- `kr.sseulmo.update` — 매일 09:20 `update.sh` (로그: `logs/update.log`)

```bash
launchctl kickstart -k gui/$(id -u)/kr.sseulmo.web      # 서버 재시작 (server.py 고친 뒤)
.venv/bin/python build.py                               # 문구·JS 고친 뒤 다시 만들기
ADS_PREVIEW=1 .venv/bin/python build.py                 # 광고 자리를 점선 상자로 미리 보기
```

`.venv`에는 공유 이미지용 Pillow가 있습니다. 시스템 python3로 빌드하면 이미지 생성만 건너뜁니다.

## 공개할 때 할 일

1. (완료) `config.py`의 `SITE_URL` = https://maeiltool.com.
2. (완료) 기존 Cloudflare Tunnel(`~/.cloudflared/config.yml`)에 maeiltool.com·www → `http://127.0.0.1:8090`. DNS는 Cloudflare 대시보드에서 CNAME `@`, `www` → `<터널ID>.cfargotunnel.com` (프록시 켬). `cloudflared tunnel route dns`는 cert.pem이 다른 영역용이라 쓰지 말 것.
3. Cloudflare 캐시 규칙(선택): `/api/*` 제외 전체를 "Eligible for cache"로 두면 HTML도 `s-maxage=300`대로 캐시됩니다.
4. AdSense 승인 후 `ADSENSE_CLIENT`(ca-pub-…)를 넣고 다시 빌드하면 `<head>` 광고 코드와 `ads.txt`가 생깁니다. 수동 광고 단위를 만들었다면 `ADSENSE_SLOTS`에 ID를 넣으세요. 비워 두면 자동 광고에 맡깁니다.
5. `CONTACT_EMAIL`을 넣어 소개·개인정보처리방침에 문의처 표시.
6. Google Search Console·네이버 서치어드바이저에 사이트 등록 후 `sitemap.xml` 제출. HTML 태그 확인 코드는 `config.py`의 `VERIFY`에 넣고 다시 빌드 (홈 `<head>`에 들어감).
7. 빙·네이버·얀덱스 빠른 색인: `python3 scripts/indexnow.py` (IndexNow, 키 파일은 빌드가 만듦). 페이지를 새로 만들면 한 번 실행.

## 보안 (server.py)

- 127.0.0.1에만 열림, Cloudflare 터널로만 외부 접속. `dist/` 밖 파일은 못 읽음(경로 탈출 차단), 접속 기록 안 남김.
- 헤더: CSP `frame-ancestors 'self'`(클릭재킹 차단), X-Frame-Options, nosniff, Referrer-Policy, Permissions-Policy, HSTS. http·www → https 기본 주소로 301.
- `/api/gif`: 50MB 제한, 다른 사이트(Origin)에서 호출 차단, 방문자 IP(CF-Connecting-IP)당 동시 1건·시간당 30건, 전체 동시 2건, 90초 제한, ffmpeg는 일반 영상 형식만 열고 낮은 우선순위로 실행, 임시 파일 즉시 삭제.
- 화면 코드: 사용자가 입력한 글은 HTML이 아닌 글자로만 넣음(XSS 차단). ffmpeg는 `brew upgrade ffmpeg`로 가끔 업데이트.

## 매년 확인할 것

- 1월: 국민연금·건강보험·장기요양·고용보험 요율, 소득세 간이세액표 개정 여부
- 7월: 국민연금 기준소득월액 상·하한 (현재 41만~659만, 2026.7~2027.6)
- 기준금리 변경 시: `content.py`의 `RENT_RATE`, `BASE_RATE_NOTE` (현재 3.25% → 전환율 5.25%)
