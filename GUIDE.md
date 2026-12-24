# 매일툴 개발 가이드

코드를 어디에 두고 어떻게 만드는지 찾아보는 문서입니다. 필요한 절만 읽습니다. **무엇을 만들지**는 [GROWTH.md](GROWTH.md), 화면은 [DESIGN.md](DESIGN.md), 운영은 [README.md](README.md), 아이콘은 [ICONS.md](ICONS.md)가 정합니다.

## 폴더 구조

```
build.py            dist/에 사이트 전체를 만듦 (레이아웃, 모음·홈, 사이트맵)
server.py           dist/ 제공, /api/* 주소를 api/로 넘기기, 보안 헤더
config.py           사이트 주소, 광고 ID, 소유 확인 코드, VALUE_PAGES
fetch_rates.py      환율 받기 (매일 09:20 update.sh)

pages/              페이지 정의 (문구·입력 화면·설명·FAQ). HTML 조각은 여기서만 만듦
  catalog.py          ★ 묶음·순서, 이어서 쓰기(NEXT), 홈 검색 낱말(KW), 승인 뒤 공개할 페이지
  ui.py               ★ 여러 페이지가 함께 쓰는 화면 조각 (입력칸, 고르기 단추, 결과 상자, 공유, 게임 판 틀, 랭킹 상자)
  calc_money.py       계산기 › 돈 계산 (연봉, 대출, 퇴직금, 전월세, 연말정산, 부가세, 예적금)
  calc_life.py        계산기 › 날짜·생활 계산 (만 나이, D-day, 주휴수당 …, 숨김: 학점·전기요금·주유비·수면)
  tools_daily.py      도구 › 매일 쓰는 도구 (글자수, 사다리, 뽑기, 룰렛, QR, 타이머, 숨김: 세계 시간)
  tools_play.py       도구 › 기록 깨기·만들기 (반응속도, 타자, 짤)
  tools_file.py       도구 › 파일 도구 (이미지 압축·크기·형식, PDF 합치기·나누기, 견적서·거래명세서, GIF)
  games.py            게임 (/games/)과 오늘의 도전 DAILY_SET
  rates.py            환율 모음과 통화별 페이지
  value_pages.py      연봉별·출생 연도별 개별 페이지, 연봉 실수령액 표
  records.py          게임 주간 기록 쪽
  og.py               공유 이미지·파비콘 그리기
  static.py           소개·문의·개인정보처리방침
  en.py, en_more.py   영문 페이지 (/en/)
  icons.py            아이콘 이름·색 (ICONS.md)

api/                /api/* 가 하는 일 (요청 검사, DB, 비밀 키, 시간·횟수 제한)
  common.py           한국 시간, 방문자 IP, 횟수 제한 over_limit
  sign.py             비밀 키: 판 씨앗 keyed, 시작 표, 도전장 서명
  ranking.py          랭킹 DB, 점수 저장·순위·도장 세기
  games.py            오늘의 판 내려 주기와 점수 받기 (<게임>_post)
  codes.py            도장·이어받기 코드
  visits.py           방문 기록 (logs/hits.jsonl)
  gif.py              동영상 → GIF

core/               규칙과 계산: 판 만들기·점수 다시 계산·월급 계산 (HTML·HTTP·DB·비밀 키 없음)
  playlimits.py       사람이 낼 수 있는 가장 빠른 시간, 시작 표 유효 시간
  salary.py           월급에서 떼는 돈 (assets/salarycalc.js와 같은 계산)
  dailyset.py         오늘의 도전 3개 고르기, 칭호 기준
  daily_games.py      씨앗 난수 Rng·fnv1a, 블록·숫자 합치기·색 정렬 판 만들기와 다시 두기(점수 확인)
  make10.py           10 만들기 판 만들기·다시 두기·다시 섞기
  sudoku.py           오늘의 스도쿠 답
  puzzles.py          네모 로직(하트 기록 다시 두기 포함)·한붓그리기·단어 찾기 오늘의 판
  namefilter.py       랭킹 닉네임 검사
  typing_texts.py     타자 연습 오늘의 글
  wordsearch_words.py 단어 찾기 낱말

assets/             브라우저 파일. dist/assets로 그대로 복사됨 (site.css만 페이지에 직접 넣음)
  site.css            디자인 전체 (토큰·공통 부품·페이지별 규칙)
  site.js             공통 도우미 window.T (아래 표) + 최근 쓴 도구·즐겨찾기·오늘의 도전
  <이름>.js           페이지마다 하나 (salary.js, sudoku.js …)
  vendor/             외부 라이브러리 원본 (pdf-lib, heic-to)
scripts/            운영자용 스크립트 (아이콘·배지 만들기, 닉네임 막기, IndexNow)와 확인 check.sh
tests/              서버 거절·랭킹 확인(test_server.py), 구조 확인(test_structure.py)
backups/            랭킹 DB와 서명 키 사본. update.sh가 매일 만듦, 저장소에 올리지 않음
data/               환율·세액표 등 데이터. games.db·challenge.key·name_block.txt는 저장소에 올리지 않음
```

**부르는 방향은 한쪽입니다.** `server.py → api/ → core/`, `build.py → pages/ → core/`. 거꾸로 부르거나 서로 부르면 `tests/test_structure.py`가 실패합니다.

## 코드 정리 규칙

새 코드를 넣을 때 아래 자리를 먼저 찾고, 없을 때만 새로 만듭니다. 이 규칙이 지켜지면 구조를 다시 갈아엎을 일이 생기지 않습니다.

| 이런 코드는 | 여기에 | 넣지 않는 곳 |
| --- | --- | --- |
| 게임 규칙, 판 만들기, 낸 수를 다시 두어 점수 확인 | `core/<게임>.py` (브라우저 JS와 같은 순서·같은 난수) | `api/` |
| 요청 읽기·검사, 횟수 제한, 시작 표, DB, 비밀 키 | `api/` (게임은 `api/games.py`에 `<게임>_post` 메서드 하나) | `server.py`, `core/` |
| 페이지 문구·입력 화면·설명 | `pages/<묶음>.py` | `build.py` |
| 두 페이지 넘게 쓰는 HTML 조각 | `pages/ui.py` | 각 페이지 파일에 복사 |
| 레이아웃·모음·사이트맵·공유 이미지 | `build.py` | `pages/` |
| 페이지 하나의 동작 | `assets/<slug>.js` (공통은 `site.js`의 `T`) | 다른 페이지 JS |

- **같은 일을 하는 코드는 하나만.** 새로 쓰기 전에 찾아봅니다: 난수는 `core/daily_games.Rng`, 날짜 씨앗은 `fnv1a`, 서버 비밀 키 값은 `api/sign.py`의 `keyed()`, 기기 번호 검사는 `dev_ok()`, 횟수 제한은 `api/common.py`의 `over_limit()`, 닉네임은 `core/namefilter`, 브라우저의 PDF 라이브러리는 `T.pdfLib()`.
- **`core/`는 순수하게.** 비밀 키·시간·DB·네트워크를 읽지 않고, 서버가 만든 씨앗(`m10_seed`, `pl_seed`)을 받아 씁니다. 그래서 키 없이 따로 시험할 수 있습니다.
- **브라우저와 서버가 같은 규칙을 쓰는 곳**(판 만들기·다시 섞기·스도쿠 답)은 두 파일 맨 위 설명에 서로의 이름을 적고, 한쪽을 바꾸면 다른 쪽도 같은 커밋에서 바꿉니다. 이미 열린 날의 판은 바꾸지 않고 `M10_V2_FROM`처럼 날짜로 나눕니다.
- **이름과 크기.** 파일 안에서만 쓰는 도우미는 `_` 앞머리. 함수가 화면 한 장(약 60줄)을 넘거나, 한 메서드가 여러 게임을 처리하기 시작하면 나눌 때입니다. 큰 파일(`pages/games.py`, `pages/calc_money.py`)은 새 기능을 더할 때 그 부분만 떼어 냅니다.
- **`assets/`의 JS·`site.css`·`site.js`는 쪼개지 않습니다** (캐시 주소가 바뀌어 방문자 화면이 깨질 수 있음, 2026-12-06 결정).
- **구조만 바꾸는 정리(refactor)는 동작이 같아야 합니다.** 바꾸기 전·뒤 `dist/`가 같고, 서버를 고쳤다면 바꾸기 전 서버와 뒤 서버에 같은 요청을 보내 상태 코드·답이 같은지 봅니다 (실제 랭킹 DB가 아닌 임시 DB로). 정리 커밋과 기능 커밋은 섞지 않습니다.

## 이름 규칙

| 무엇 | 규칙 | 예 |
| --- | --- | --- |
| slug | 영어 소문자 한 낱말(필요하면 붙여 씀). 아이콘·색·이어서 쓰기·검색 낱말의 열쇠 | `salary`, `pdfsplit`, `make10` |
| 주소 | 계산기 `/calc/<이름>/`, 도구 `/tools/<이름>/`, 게임 `/games/<이름>/`, 영문 `/en/<이름>/`. 사람이 검색하는 말로, 낱말은 `-` | `/calc/salary/`, `/tools/pdf-merge/` |
| 페이지 변수 | slug를 대문자로, 영문은 `EN_` 앞머리 | `SALARY`, `EN_BMI` |
| JS 파일 | `assets/<slug>.js` (영문 계산기는 `encalc.js` 하나에 `data-calc`로 나눔) | `assets/vat.js` |
| HTML id | 계산기·도구는 짧은 이름 그대로(`#out`, `#big`, `#share`). 게임은 두 글자 앞머리 + `-` | `nn-cover`, `ws-out` |
| 화면 조각 함수 | `pages/ui.py`에 소문자 함수, 그대로 쓰는 조각은 대문자 상수. 게임 판 조각은 `g_` 앞머리 | `money_field`, `SHARE`, `g_result` |
| 파일 안의 비공개 도우미 | `_` 앞머리 (다른 파일에서 가져다 쓰지 않음) | `_salary`, `_nn_ui` |

## 화면 문구

- 한국어는 합니다체("계산합니다", "입니다"). 버튼은 짧은 명사·동사형("결과 공유", "다시 하기").
- 제목(`title`)은 사람들이 실제로 치는 말을 맨 앞에 두고, 그 쪽에서 얻는 것을 이어 씁니다. 꼴은 정해 두지 않습니다. 한 쪽은 검색 의도 하나만 맡고, 같은 말을 두 쪽이 다투지 않게 합니다. 과장·낚시·낱말 나열은 쓰지 않습니다.
- 제목을 바꾸면 GROWTH.md 실험 기록에 날짜를 적고 3주는 다시 바꾸지 않습니다.
- 설명(`content`)과 FAQ는 그 페이지에서만 얻을 수 있는 정보로 씁니다. 숫자만 바꾼 껍데기 페이지는 만들지 않습니다.

## 디자인

- **DESIGN.md를 따릅니다** (리퀴드 글라스 + 종이 영수증 + 아껴 쓰는 노랑). 색·재료·배치·움직임 규칙은 모두 거기 있습니다.
- 새 색이나 크기를 하드코딩하기 전에 `var(--pri)`, `var(--sub)`, `var(--line)` 같은 토큰이 있는지 봅니다.
- 공통 부품(`.field`, `.seg`, `.stepper`, `.result`, `.btns`, `.btn ghost`, `.chips`, `.g-top`, `.mk-cover`)을 먼저 쓰고, 그 페이지에만 필요한 규칙은 `site.css` 끝 쪽 그 기능 묶음 아래에 접두어 클래스로 더합니다 (`.ws-…`, `.os-…`).
- 휴대폰(360px), PC, 라이트·다크 모드에서 모두 봅니다. 버튼 글자가 두 줄로 꺾이지 않는지 꼭 봅니다.

## 광고 (애드센스 결과 전)

- 광고 자리는 `build.py`의 `ad()`와 `tool_page()`가 정합니다. 새 페이지는 이 규칙을 그대로 따르므로 따로 넣지 않습니다.
- 공유·도전장 버튼, 게임 판 가까이에는 광고를 두지 않습니다. 게임(`game=True`)과 연달아 누르는 도구는 위쪽·옆 광고가 빠집니다.
- 자동 광고는 쓰지 않습니다. 애드센스 결과가 나올 때까지 광고 코드·자리는 바꾸지 않습니다. 새 쪽은 한 주에 2개까지입니다.

## 새 계산기·도구 만들기

먼저 GROWTH.md 6번 "새 쪽을 만들 조건"을 채웁니다. 만든 뒤에는 관련된 기존 쪽 3개 이상에서 링크하고 `python3 scripts/indexnow.py`를 한 번 돌립니다.

1. **페이지 정의**: 알맞은 `pages/<묶음>.py`에 dict를 하나 만듭니다. 가까운 기존 페이지를 복사해 고치는 것이 가장 빠릅니다.

   ```python
   from pages.ui import money_field, seg, result

   VAT = dict(
       slug="vat", path="/calc/vat/", short="부가세 계산", blurb="합계↔공급가액·부가세",
       title="부가세 계산기 – 공급가액·부가세 10% 나누기", h1="부가세 계산기",
       desc="검색 결과에 나오는 한두 문장 설명",
       lead="페이지 맨 위 한 줄 (<b>강조</b> 가능)",
       og_big="부가세 계산기", og_small="공유 이미지 아래 줄",
       scripts=["vat.js"],
       ui=(seg("mode", [("total", "합계로"), ("supply", "공급가액으로")])
           + money_field("amt", "합계 금액")
           + result()),
       content="""<h2>…</h2><p>…</p>""",
       faq=[("질문", "답"), ...],
   )
   ```

   - 필수 키: `slug, path, short, blurb, title, h1, desc, lead, og_big, og_small, scripts, ui, content, faq`
   - 선택 키: `game=True`(게임 화면·광고 규칙), `board`(랭킹·기록 상자, `rank_board`/`rec_board`), `alt`(짝이 되는 다른 언어 주소, 빌드가 양쪽을 이음)
   - 입력칸·결과 상자는 `pages/ui.py` 조각을 씁니다. 같은 HTML을 두 번 넘게 쓰게 되면 `ui.py`에 함수로 올립니다.

2. **등록**: `pages/catalog.py`에서
   - 묶음 리스트(`CALCS`, `LIFE`, `DAILY`, `PLAY`, `TOOLS`)의 원하는 자리에 넣습니다. 홈·모음 페이지·사이트맵·관련 도구가 저절로 생깁니다.
   - `NEXT`에 결과 뒤 '이어서 쓰기' 3개를 적습니다.
   - 검색에서 사람들이 치는 다른 말이 있으면 `KW`에 적습니다.
   - 애드센스 승인 뒤 공개할 페이지는 묶음 대신 `HIDDEN_LIFE`·`HIDDEN_DAILY`에 넣습니다 (주소로만 열리고 광고·검색·목록에서 빠짐).

3. **동작 JS**: `assets/<slug>.js`를 만듭니다. 즉시 실행 함수 하나로 감싸고, `window.T` 도우미를 씁니다.

   ```js
   (function(){
     const {$, num, money, won, kor, seg, saveState, loadState} = T;
     ...
   })();
   ```

   | 도우미 | 하는 일 |
   | --- | --- |
   | `$`, `$$` | 요소 찾기 |
   | `num(el)`, `money(el)`, `setMoney` | 쉼표 붙은 숫자 읽기, 금액 칸 꾸미기 |
   | `won`, `kor`, `comma` | 1,234원 / 1,234만 원 / 1,234 표기 |
   | `seg(el, onChange)`, `stepper(el, min, max, onChange)` | 고르기 단추·− + 단추 동작 (`.get()`, `.set()`) |
   | `pack(값)`, `unpack(글)` | 링크 # 뒤에 담을 값 ↔ 주소에 쓸 수 있는 글 (사다리, 자리표) |
   | `last3(마지막 근무일)` | 그만두기 전 석 달의 시작일·날수 (퇴직금, 실업급여) |
   | `saveState`, `loadState` | 입력값을 주소에 저장 (새로고침·공유해도 그대로) |
   | `versus` | A/B 비교 상자 (`versus_box`) |
   | `share`, `shareUrl`, `toast` | 공유, 짧은 알림 |
   | `rankBoard`, `playDaily`, `challenge`, `card`, `streak`, `dcNext` | 게임 랭킹·오늘의 판·도전장·기록 카드·연속 기록·오늘의 도전 다음 판 |
   | `rng` | 씨앗 난수 (서버 `core/daily_games.Rng`와 같은 값) |

   결과는 `#out`을 보이고 `#k`·`#big`·`#sub`·`#lines`에 넣고, 공유 글은 `#share`의 `data-share`에 넣습니다.

4. **아이콘**: [ICONS.md](ICONS.md)의 모양 규칙대로 그려 `assets/icons.svg`에 **직접 더하고** `pages/icons.py`의 `HUE`(필요하면 `PLAY`)에 색을 정합니다. 없으면 빌드가 멈춥니다. `scripts/make_icons.py`를 그대로 돌리면 스크립트에 없는 아이콘(resize·gpa 등)이 사라지므로 돌리지 않습니다.

5. **빌드·확인**: `.venv/bin/python build.py` 후 아래 '끝내기 전 확인'을 합니다.

## 새 게임 만들기

1. `pages/games.py`에 `_<앞머리>_ui(t)` 함수와 한국어·영문 dict(`game=True`)를 만들고, 판 틀은 `ui.py`의 게임 조각으로 짭니다.

   ```python
   def _xx_ui(t):
       return (g_vs("xx") + g_mode("xx", t)
               + g_top(g_stat(t["time"], "xx-time", "0:00"), g_stat(t["moves"], "xx-moves", 0))
               + '<div class="xx-wrap"><div class="xx" id="xx" role="application" aria-label="…"></div>' + g_cover("xx", t) + '</div>'
               + g_live("xx")
               + g_result("xx", t, again="")
               + g_tools(g_btn("xx-new", t["new"], hidden=True)))
   ```

   문구는 `t` dict로 넘겨 한국어·영문이 같은 함수를 씁니다.
2. 랭킹이 있으면 `XX["board"] = rank_board(_RK, "xx")`, 없으면 `rec_board(...)`.
3. `pages/catalog.py`의 `GAMES`는 `games.py`의 순서를 따르므로 `games.py`의 `GAMES`·`EN_GAMES`에 넣고, `NEXT`·`KW`를 적습니다.
4. 오늘의 판·랭킹이 있는 게임은 서버 쪽도 필요합니다.
   - 판 만들기·점수 확인 로직은 `core/<게임>.py`에 (브라우저와 같은 규칙, 같은 난수 순서). 씨앗은 서버가 `keyed()`로 만들어 넘깁니다.
   - `core/playlimits.py`에 사람이 낼 수 있는 가장 짧은 시간·한 수 시간(`PZ_MIN`, `PL_GAMES` 등)을, `api/games.py`에 `<게임>_post` 메서드를 더합니다. 점수는 늘 서버가 다시 계산해 확인합니다.
   - 오늘의 도전에 넣으려면 `games.py`의 `DAILY_SET`과 `core/dailyset.py`의 `KEYS`에 같은 순서로 넣습니다 (빌드가 둘이 같은지 확인).
   - 그날 이미 열린 판의 규칙은 하루 도중에 바꾸지 않습니다 (바꾸면 다음 날부터 적용).

## 영문 페이지

- 파일 도구처럼 어디서나 쓰는 도구만 영문판을 둡니다. 번역이 아니라 해외 방문자 기준으로 따로 씁니다 (통화 €·£·$, WHO 기준 등).
- `pages/en.py`(또는 `en_more.py`)에 `EN_` dict를 만들고 `alt`에 한국어 짝 주소를 적은 뒤 `EN_TOOLS`에 넣습니다. 화면 조각은 `lang="en"`으로 씁니다.

## 끝내기 전 확인

먼저 `scripts/check.sh`를 돌립니다 (계산·서버·구조 확인, 몇 초). 사이트나 진짜 랭킹은 건드리지 않습니다. 그다음 바꾼 것에 맞는 줄을 합니다. 여러 줄에 걸리면 모두 합니다.

| 바꾼 것 | 확인 |
| --- | --- |
| 문서만 | 링크와 파일 이름이 실제로 있는지 |
| 문구·제목·링크 | 빌드, 바뀐 쪽을 휴대폰 폭으로 한 번, 누른 링크가 열리는지 |
| 화면·동작 | 세 번: ① 휴대폰 360px에서 손으로 끝까지 ② 빈 값·이상한 값·키보드만 ③ PC·다크·처음 온 사람(저장 기록 없음) |
| 계산식·요율 | 위에 더해 손으로 계산한 값과 맞추기, 경계값(상한·하한), 출처와 기준일 |
| 파일 도구 | 위에 더해 실제 사진·PDF: 투명 PNG, 큰 사진, 회전 정보, HEIC, 깨진 파일, 비밀번호 PDF, 사파리 |
| 게임 | 한 판을 끝까지, 랭킹 등록·공유·새로고침까지 |
| `server.py`·`api/`·`core/` | 임시 DB와 다른 포트에서 먼저 시험하고, 서버를 다시 켠 뒤 실제 주소에서 한 번 더 (README.md) |
| 구조만 바꾸는 정리 | 바꾸기 전과 뒤의 `dist/`가 같은지 (같은 입력이면 같은 결과) |

빌드는 곧 공개입니다. 빌드 전에 `git status`로 남의 작업이 섞여 나가지 않는지 봅니다.

## 커밋

- 제목: `type(scope): Subject` 영어 50자 이내 (`feat`, `fix`, `style`, `refactor`, `chore`, `docs`).
- 본문: 한국어로 무엇을 왜 바꿨는지.
- 저장소가 공개라 비밀 키·로그·DB·터널 정보·개인 메일 주소를 올리지 않습니다 (`.gitignore` 확인).
