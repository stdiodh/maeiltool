# 애드센스 재심사 기능 강화 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 흔한 도구 5쪽을 검색에서 빼고, 매일툴에만 있는 계산(명세서 검사·이직 비교·계산 과정·2027 변경)과 기록 쪽을 더해 재심사를 통과한다.

**Architecture:** 기존 정적 빌드(`build.py` → `dist/`) 안에서만 바꾼다. 새 계산은 `assets/salarycalc.js`의 `salary()`·`RATES`를 그대로 불러 쓰는 새 JS 두 개. 숨김은 `pages/catalog.py`의 `HIDDEN_*` 목록. 새 서버 기능 없음.

**Tech Stack:** Python 3 정적 생성, 순수 JS(`window.T` 도우미), Playwright(확인).

**Spec:** `docs/superpowers/specs/2026-12-15-adsense-features-design.md`

## Global Constraints

- 광고 코드·자리(`config.py` `ADSENSE_*`, `build.py` `ad()`·`tool_page()`의 광고 규칙) 바꾸지 않음. `VALUE_PAGES` 켜지 않음.
- 제목 꼴 "이름 – 무엇을 해 주는지" (`| 매일툴`은 빌드가 붙임). 합니다체.
- 요율·세액은 `salarycalc.js`·`data/taxtable.json`만 씀. 새 숫자는 공식 발표 원문 확인분만, 미발표는 "발표 전".
- 360px~PC, 라이트/다크, 키보드, 결과는 `aria-live`.
- 한 커밋 한 목적, 내가 바꾼 파일만 `git add`.

## Review Focus

1. 명세서 칸을 비워 둔 줄 → 그 줄은 "입력 안 함"으로 빼고 나머지만 비교 (0원과 구분).
2. 비과세가 지급액보다 큼 / 지급액 0 → 결과 대신 안내 한 줄.
3. 명세서 소득세가 법정값의 80%·120%와 10원 안쪽 → 그 이유를 그 줄에 표시.
4. 숨긴 쪽을 가리키는 `NEXT`·영문 `next` 링크 → 빌드가 KeyError 없이 끝나고, 보이는 쪽에서 숨긴 쪽 링크 0개.
5. 이직 비교에서 '퇴직금 포함' 연봉 → 월급은 ÷13, 퇴직금 1년치는 연봉/13로 표시.

---

### Task 1: 흔한 도구 5쪽 숨기기 + 설명 보강

**Files:** Modify `pages/catalog.py`, `pages/en.py`, `build.py`(영문 숨김 연결·사이트맵 hreflang만), `pages/static.py`(HUB_GUIDE), `pages/tools_file.py`, `pages/calc_money.py`(VAT 사례)

- [ ] `HIDDEN_DAILY = [WORLDTIME, ROULETTE, QR, TIMER]`, `HIDDEN_LIFE = [GPA, ELECTRIC, FUEL, SLEEP, BMI]`; `DAILY`·`LIFE`에서 뺌. `NEXT`에서 보이는 쪽이 가리키던 timer/qr/roulette/bmi를 보이는 도구로 바꿈.
- [ ] `pages/en.py`에 `EN_HIDDEN = [EN_UNIT]`: `EN_GROUPS`와 다른 쪽 `next`에서 빼고, `build.py`는 이 목록을 `value_page=True`로 만듦(기존 숨김 방식, 광고 없음·noindex).
- [ ] 홈·도구 모음 제목·설명에서 숨긴 도구 이름을 뺌. HUB_GUIDE에 게임 묶음 "이럴 때 이 게임" 추가.
- [ ] PDF 합치기·나누기, 형식 변환, 부가세 설명에 실제 쓰임 예 추가.
- [ ] 확인: 빌드 후 `dist/sitemap.xml`에 5쪽 없음, 5쪽 `noindex` 있고 `adsbygoogle` 없음, 보이는 쪽 HTML에서 5쪽 링크 0개.
- [ ] 커밋 두 개: `feat(seo): Hide five common tools until review`, `docs(tools): Add real use cases to file tools and VAT`.

### Task 2: 월급 명세서 검사기 `/calc/payslip/`

**Files:** Create `assets/payslip.js`; Modify `pages/calc_money.py`(PAYSLIP), `pages/catalog.py`(CALCS·NEXT·KW), `scripts/make_icons.py`·`pages/icons.py`(아이콘)

**Interfaces:** Consumes `salary({monthly, nontax, fam, kids})`, `RATES`, `R`, `incomeTaxMonthly` from `salarycalc.js`.

- [ ] 입력: 지급 총액, 그중 비과세, 부양가족(1~11), 8~20세 자녀, 기준 연도(2026/2027), 명세서 6줄.
- [ ] 허용 오차 `TOL = 10`원(10원 미만 절사 규칙 차이). 빈 칸은 비교에서 뺌.
- [ ] 이유 찾기: 소득세 80%/120%, 부양가족 1~11·자녀 0~5 중 같은 값, 고용보험·건강보험이 비과세 없이 계산한 값과 같음, 국민연금·건강보험은 기준(작년 소득) 차이 안내.
- [ ] 자체 확인: `node scripts/check_payslip.js` (assert로 예시 명세서 3개: 모두 맞음 / 120% / 부양가족 2명).
- [ ] 커밋 `feat(calc): Add payslip checker`.

### Task 3: "어떻게 계산했나" 펼쳐 보기

**Files:** Modify `pages/ui.py`(`how_box()`), `assets/site.js`(`T.how(rows, src)`), `assets/salary.js`, `severance.js`, `loan.js`, `savings.js`, `wage.js`, `payday.js`, `yearend.js`와 각 페이지 정의.

- [ ] `how_box()` = 결과 아래 접힌 `<details class="how">`; `T.how([[설명, 식, 값], ...], 근거)`.
- [ ] 페이지마다 실제 입력값으로 단계 채움. 정적 설명에 일반 예시 단계가 없으면 추가.
- [ ] 커밋 `feat(calc): Show calculation steps under results`.

### Task 4: 이직 제안 비교 `/calc/job-offer/`

**Files:** Create `assets/joboffer.js`; Modify `pages/calc_money.py`(JOBOFFER), `catalog.py`, 아이콘.

- [ ] 두 쪽 입력: 연봉, 퇴직금 포함 여부, 월 비과세, 연 상여(연봉 밖), 연차 일수. 공통: 부양가족, 기준 연도.
- [ ] 월 실수령 = `salary({monthly: 연봉/(포함?13:12) + 상여/12})`, 퇴직금 1년치 = (월 임금 + 상여/12) × 30 ÷ (365/12), 포함이면 연봉/13.
- [ ] 영수증 두 장 나란히(PC), 위아래(휴대폰), 차이 한 줄.
- [ ] 커밋 `feat(calc): Add job offer comparison`.

### Task 5: 2027년부터 바뀌는 것 `/calc/changes-2027/`

**Files:** Modify `pages/static.py`(또는 calc_money), `build.py` 등록, 계산기 설명에서 링크.

- [ ] 공식 출처 확인된 항목만 표로, 미발표는 "발표 전". 각 줄 해당 계산기 링크.
- [ ] 커밋 `feat(content): Add 2027 changes page`.

### Task 6: 게임별 오늘의 판 기록

**Files:** Modify `build.py`(`m10_records` → `game_records(cfg)`), 게임 설명에 링크.

- [ ] 대상: make10, blocks, merge(점수 높을수록), nono, stroke, words-ko(시간 짧을수록). 30명 미만 주는 noindex.
- [ ] 커밋 `feat(games): Add weekly records for daily games`.

### Task 7: 확인·배포

- [ ] 빌드, Playwright로 360px·1280px, 라이트·다크, 키보드로 새 쪽 3개와 펼쳐 보기.
- [ ] `git push origin main`.
