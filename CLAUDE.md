# 매일툴 (maeiltool.com)

구조·이름 규칙·새 페이지 만드는 법은 GUIDE.md, 운영은 README.md, 아이콘은 ICONS.md, 디자인은 DESIGN.md를 먼저 읽습니다. 모든 새 화면은 DESIGN.md를 따릅니다. PRODUCT.md가 있으면 디자인·사용자 기준은 그 파일을 따릅니다.

## 꼭 지킬 것
- 이 폴더가 곧 운영본입니다. `build.py`는 `dist/`를 바로 바꾸고, 매일 09:20 자동 빌드가 돕니다. 작업 중에도 빌드가 늘 성공하는 상태로 두고, 다 고친 뒤에만 빌드합니다.
- 저장소는 공개입니다. 비밀 키, 로그, DB, 터널 정보, 집 IP, 개인 메일 주소를 올리지 않습니다 (`.gitignore` 확인).
- 애드센스 재검토 중입니다. 광고 코드·자리(`config.py`의 `ADSENSE_*`, `build.py`의 `ad()`·`tool_page()`)를 바꾸지 않고, `VALUE_PAGES`를 켜지 않으며, 페이지를 한꺼번에 많이 늘리지 않습니다.
- 코드는 GUIDE.md "코드 정리 규칙"의 자리에 넣습니다: 게임 규칙은 `core/`, `server.py`는 HTTP·DB·비밀 키만, 같은 일을 하는 도우미를 새로 만들지 않습니다.
- `verify/` 파일과 robots.txt의 `#DaumWebMasterTool:` 줄은 지우지 않습니다.
- 같은 폴더에서 다른 작업이 동시에 돌 수 있습니다. 내가 바꾼 파일만 경로를 적어 `git add` 하고, reset·stash·checkout으로 남의 변경을 덮지 않습니다.

## 끝내기 전
GUIDE.md의 "끝내기 전 확인"을 그대로 합니다. 실제 값과 실제 사진·PDF로 끝까지 써 보고, Playwright MCP로 휴대폰 360px·PC, 라이트·다크, 처음 온 사람 화면을 직접 봅니다. `server.py`나 `core/`를 고쳤으면 서버를 다시 켭니다 (README.md).

## 커밋
`type(scope): Subject` (feat, fix, docs, style, refactor, test, chore). 제목은 영어 동사 원형으로 50자 이내, 끝에 마침표 없음. 한 커밋에 한 목적. 본문은 한국어로 무엇을 왜 바꿨는지.
