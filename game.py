"""힐링 미니게임 (10 만들기 등). 문체: 합니다/입니다 (DESIGN.md)"""
from content import seg


def _rank_board(t, p="mk"):
    """10 만들기: 오늘의 랭킹과 내 닉네임 (넓은 화면에서는 판 왼쪽, 휴대폰에서는 판 아래)"""
    return (f'<section class="gb-box mk-rank" id="{p}-rank" aria-labelledby="{p}-rank-h"><h2 id="{p}-rank-h">{t["rankh"]}</h2>'
            f'<p class="gb-sub" id="{p}-rank-n">{t["loading"]}</p><p class="gb-strip" id="{p}-rank-y" hidden></p><ol id="{p}-rank-list"></ol>'
            f'<button type="button" class="btn ghost" id="{p}-rank-more" hidden>{t["more"]}</button>'
            f'<div class="gb-dist" id="{p}-dist" hidden></div>'   # 오늘 기록 분포와 내 위치
            # 올해 최고 기록 (기기마다 올해 가장 좋은 기록 하나, 1월 1일에 새로 시작)
            f'<div class="gb-year" id="{p}-yr" hidden><h3 id="{p}-yr-h"></h3><ol id="{p}-yr-list"></ol><p class="gb-sub" id="{p}-yr-me"></p>'
            f'<p class="gb-note">{"Yearly records reset on January 1 (KST)." if t["save"] == "Save" else "올해 기록은 1월 1일에 새로 시작합니다."}</p></div>'
            f'<div class="gb-nick"><small>{t["nickl"]}</small><div class="gb-nick-row"><b id="{p}-nick"></b>'
            f'<button type="button" class="btn ghost" id="{p}-rename"></button></div><p class="gb-me" id="{p}-rank-me"></p>'
            f'<form id="{p}-nick-form" hidden><label class="sr" for="{p}-nick-in">{t["nickl"]}</label><div class="mk-namerow">'
            f'<input id="{p}-nick-in" maxlength="10" autocomplete="nickname" enterkeyhint="done" placeholder="{t["nameph"]}">'
            f'<button class="btn">{t["save"]}</button></div><p class="hint" id="{p}-nick-err" role="alert"></p></form></div></section>')


def _rec_board(h, note):
    """랭킹이 없는 게임: 이 기기에 저장된 내 기록"""
    return (f'<section class="gb-box" aria-labelledby="gb-h"><h2 id="gb-h">{h}</h2><dl class="gb-rec" id="gb-rec"></dl>'
            f'<p class="gb-note">{note}</p></section>')


def _ui(t):
    return ('<p class="challenge" id="vs" hidden></p>' + seg("mk-mode", [("daily", t["daily"]), ("practice", t["practice"])])
            + f'<div class="mk-top"><div><small>{t["score"]}</small><b id="mk-score">0</b></div>'
            '<div class="mk-sum" id="mk-sum" aria-hidden="true"></div>'
            f'<div class="r"><small>{t["time"]}</small><b id="mk-time">2:00</b></div></div>'
            '<div class="mk-track" aria-hidden="true"><i id="mk-bar"></i></div>'
            f'<div class="mk" id="mk" tabindex="0" role="application" aria-label="{t["aria"]}">'
            '<div class="mk-cells" id="mk-cells"></div>'
            '<div class="mk-layer" aria-hidden="true"><div class="mk-sel" id="mk-sel" hidden></div></div>'
            f'<div class="mk-cover" id="mk-cover"><button type="button" class="btn" id="mk-go">{t["start"]}</button><p>{t["cover"]}</p></div></div>'
            '<p class="sr" id="mk-live" aria-live="polite"></p>'
            f'<div class="btns" id="mk-ctl" hidden><button type="button" class="btn ghost" id="mk-hint">{t["hint"]}</button>'
            f'<button type="button" class="btn ghost" id="mk-quit">{t["quit"]}</button></div>'
            '<div class="result" id="out" hidden><div class="k" id="k"></div><div class="big" id="big"></div><div class="sub" id="sub"></div></div>'
            f'<form class="mk-namebox" id="mk-name-form"><div id="mk-namebox" hidden><label for="mk-name">{t["nameq"]}</label>'
            f'<div class="mk-namerow"><input id="mk-name" maxlength="10" autocomplete="nickname" enterkeyhint="done" placeholder="{t["nameph"]}">'
            f'<button class="btn" id="mk-name-go">{t["namego"]}</button></div><p class="hint" id="mk-name-err" role="alert"></p>'
            f'<button type="button" class="linkbtn" id="mk-name-skip">{t["nameskip"]}</button></div></form>'
            f'<div class="btns"><button type="button" class="btn ghost" id="share" hidden>{t["share"]}</button><button type="button" class="btn ghost card-btn" id="card">{t["card"]}</button></div>'
            '<p class="note center" id="best"></p>')


MAKE10 = dict(
    slug="make10", path="/games/make-10/", alt="/en/make-10/", short="10 만들기", icon="🔟", blurb="숫자를 묶어 합 10, 2분 퍼즐 게임",
    title="10 만들기 – 합이 10이 되게 묶는 2분 숫자 퍼즐 게임 (무료·설치 없음)",
    h1="10 만들기",
    desc="숫자 칸을 손가락으로 끌어 네모로 묶고, 합이 10이면 사라집니다. 2분 동안 몇 칸을 지울 수 있는지 겨루는 숫자 퍼즐 미니게임입니다. 설치와 가입 없이 휴대폰에서 바로 합니다.",
    lead="숫자를 네모로 묶어 <b>합이 10</b>이 되면 사라집니다. <b>2분</b> 동안 최대한 많이 지워 보세요.",
    og_big="10 만들기", og_small="합이 10이 되게 묶는 2분 숫자 퍼즐",
    scripts=["make10.js"], game=True,
    ui=_ui(dict(score="점수", time="남은 시간", aria="숫자판. 화살표로 움직이고 스페이스로 네모를 시작하고 확정합니다",
                start="오늘의 판 시작", cover="모두 같은 판으로 겨룹니다. 자정에 새 판이 나옵니다",
                daily="오늘의 판 (랭킹)", practice="연습", nameq="랭킹에 나올 닉네임을 정해 주세요 (한 번만 정하면 다음부터 자동으로 올라갑니다)", nameph="2~10자", namego="랭킹에 올리기",
                nameskip="올리지 않기", rankh="오늘의 랭킹", loading="랭킹을 불러오는 중입니다", nickl="랭킹에 나오는 내 닉네임", save="저장", more="50위까지 보기", hint="힌트 3", quit="그만하기", share="친구에게 도전장 보내기", card="이미지로 저장")),
    content="""
<h2>이렇게 합니다</h2>
<ol><li><b>시작하기</b>를 누르면 1~9 숫자가 적힌 96칸이 나오고 2분이 흐르기 시작합니다.</li>
<li>손가락이나 마우스로 끌어서 네모를 그립니다. 네모 안 숫자의 합이 화면 위에 바로 보입니다.</li>
<li>합이 딱 <b>10</b>이면 테두리가 초록색이 되고, 손을 떼면 그 칸들이 사라집니다. 지운 칸 수만큼 점수가 오릅니다.</li>
<li>이미 지운 빈칸은 0으로 칩니다. 그래서 멀리 떨어진 숫자도 빈칸을 사이에 두고 함께 묶을 수 있습니다.</li></ol>
<p>컴퓨터에서는 키보드로도 합니다. 화살표로 움직이고, 스페이스로 네모의 시작점을 찍은 뒤 화살표로 넓히고, 스페이스를 다시 누르면 확정합니다. Esc는 취소입니다.</p>
<h2>점수를 높이는 요령</h2>
<ul><li><b>1+9, 2+8, 3+7, 4+6, 5+5</b> 짝을 먼저 눈에 익혀 두면 빨라집니다.</li>
<li>두 칸 짝만 찾지 말고 1+2+3+4처럼 <b>여러 칸을 한 번에</b> 묶으면 한 번에 많은 점수를 얻습니다.</li>
<li>큰 수(7, 8, 9)는 짝이 1, 2, 3뿐이라 나중에 남기 쉽습니다. 작은 수를 아껴 두었다가 큰 수와 묶으세요.</li>
<li>빈칸이 늘어날수록 멀리 있는 숫자끼리 묶을 기회가 생깁니다. 막히면 지운 자리 주변을 다시 살펴보세요.</li>
<li>도저히 안 보이면 <b>힌트</b>를 누르세요. 한 판에 3번까지 지울 수 있는 네모 하나를 보여 줍니다.</li></ul>
<h2>몇 점이면 잘한 건가요?</h2>
<p>처음 하면 40~60점, 익숙해지면 80점을 넘깁니다. 판은 합이 10인 묶음을 겹겹이 쌓아 만들어서, 하나를 지우면 그 옆에서 다음 10이 이어서 생기고 순서만 잘 고르면 96칸을 모두 지울 수 있습니다. <b>96칸을 2분 안에 모두 지우면 남은 시간 1초마다 1점</b>을 더 받습니다(예: 30초 남기고 다 지우면 96+30=126점). 더 만들 수 있는 10이 하나도 없으면 남은 숫자를 자동으로 섞어 이어서 할 수 있습니다. 오늘의 판은 모두에게 같은 순서로 섞입니다. 남은 숫자로는 어떻게 섞어도 10이 안 될 때만 끝납니다.</p>
<h2>머리 식히기에 좋은 이유</h2>
<p>짧은 덧셈을 빠르게 반복하는 게임이라 쉬는 시간이나 출퇴근길에 2분만 집중하기 좋습니다. 아이와 함께 하면 10 가르기·모으기 연습도 됩니다.</p>
""",
    faq=[("'사과게임'과 같은 게임인가요?", "숫자를 네모로 묶어 합 10을 만드는 이런 퍼즐을 흔히 '사과게임'이라고 부릅니다. 10 만들기는 같은 방식을 매일툴이 따로 만든 게임으로, 판과 그림은 모두 새로 만들었고 다른 게임과 관계는 없습니다."),
         ("기록은 어디에 저장되나요?", "최고 점수는 이 기기의 브라우저에만 저장됩니다. 서버로 보내지 않으며, 브라우저 데이터를 지우면 함께 지워집니다."),
         ("다른 탭을 보다 오면 시간이 줄어 있나요?", "아닙니다. 다른 탭이나 앱으로 가 있는 동안은 시간이 멈추고, 돌아오면 이어서 흐릅니다."),
         ("휴대폰에서 끌면 화면이 같이 움직여요.", "숫자판 위에서는 화면이 스크롤되지 않게 해 두었습니다. 숫자판 바깥을 끌면 평소처럼 화면이 움직입니다."),
         ("빈칸을 네모에 넣어도 되나요?", "됩니다. 빈칸은 0으로 쳐서 합에 영향을 주지 않습니다. 빈칸을 다리처럼 써서 떨어진 숫자를 함께 묶을 수 있습니다.")],
)

EN_MAKE10 = dict(
    slug="en-make10", path="/en/make-10/", alt="/games/make-10/", short="Make 10", icon="🔟", blurb="Box numbers that add to 10, 2-minute puzzle",
    title="Make 10 – Free 2-Minute Number Puzzle Game (Add Up to Ten)",
    h1="Make 10",
    desc="Drag a box over number tiles. If they add up to exactly 10, they disappear. Clear as many tiles as you can in two minutes. A free number puzzle that works on your phone, no download.",
    lead="Drag a box over numbers that <b>add up to 10</b> to clear them. You have <b>2 minutes</b>.",
    og_big="Make 10", og_small="Box numbers that add up to ten · 2 minutes",
    scripts=["make10.js"], game=True,
    ui=_ui(dict(score="Score", time="Time left", aria="Number board. Move with the arrow keys, press Space to start and confirm a box",
                start="Play today's board", cover="Everyone plays the same board. A new one comes at midnight (KST)",
                daily="Daily board (ranked)", practice="Practice", nameq="Name for the ranking (you only set it once)", nameph="2–10 characters", namego="Submit",
                nameskip="Don't submit", rankh="Today's ranking", loading="Loading the ranking", nickl="Your name on the ranking", save="Save", more="Show top 50", hint="Hint 3", quit="Stop", share="Challenge a friend", card="Save image")),
    content="""
<h2>How to play</h2>
<ol><li>Press <b>Start</b>. You get 96 tiles numbered 1 to 9 and a two-minute clock.</li>
<li>Drag with your finger or mouse to draw a box. The total of the numbers inside shows above the board.</li>
<li>When the total is exactly <b>10</b>, the box turns green. Let go and those tiles clear. Each cleared tile is one point.</li>
<li>Empty spaces count as zero, so you can box numbers that are far apart with empty spaces between them.</li></ol>
<p>On a computer you can use the keyboard: arrow keys to move, Space to set a corner, arrows to stretch the box, Space again to confirm. Esc cancels.</p>
<h2>Tips for a higher score</h2>
<ul><li>Learn the pairs: <b>1+9, 2+8, 3+7, 4+6, 5+5</b>.</li>
<li>Look for <b>bigger groups</b> like 1+2+3+4. More tiles in one box means more points.</li>
<li>Big numbers (7, 8, 9) only pair with 1, 2 and 3, so save small numbers for them.</li>
<li>As tiles clear, numbers that were far apart become reachable. When you are stuck, look around the empty spaces.</li>
<li>Still stuck? Press <b>Hint</b> to see one box you can clear (3 per game).</li></ul>
<h2>What is a good score?</h2>
<p>Most people score 40 to 60 on their first try and pass 80 with practice. Boards are built from stacked groups that add up to 10, so clearing one often opens the next ten right beside it, and with the right order you can clear all 96 tiles. <b>Clear the whole board within two minutes and every second left adds a point</b> (30 seconds left: 96 + 30 = 126). If no box adds up to 10 while time is left, the remaining numbers are shuffled so you can keep going.</p>
""",
    faq=[("Is this the 'apple game'?", "Sum-to-10 box puzzles like this are often called the 'apple game'. Make 10 is MaeilTool's own take on the idea, with its own boards and look, and isn't affiliated with any other game."),
         ("Where is my best score saved?", "Only in this browser on this device. Nothing is sent to a server."),
         ("Does the clock run if I switch tabs?", "No. The timer pauses while the page is hidden and continues when you come back."),
         ("Can a box include empty spaces?", "Yes. Empty spaces count as zero, so you can use them to reach numbers further away.")],
)


def _mode(p, t):
    """오늘의 판(모두 같은 판, 랭킹) / 자유 플레이(내 기록만)"""
    return seg(f"{p}-mode", [("daily", t["daily"]), ("free", t["free"])])


def _sort_ui(t):
    return (_mode("st", t) + f'<div class="g-top"><div><small>{t["lv"]}</small><b id="st-level">1</b></div><div class="r"><small>{t["mv"]}</small><b id="st-moves">0</b></div></div>'
            f'<div class="st" id="st" role="group" aria-label="{t["aria"]}"></div>'
            '<p class="sr" id="st-live" aria-live="polite"></p>'
            f'<div class="g-tools"><button type="button" class="btn ghost" id="st-undo">↶ {t["undo"]}</button><button type="button" class="btn ghost" id="st-extra">＋ {t["extra"]}</button>'
            f'<button type="button" class="btn ghost" id="st-reset">↺ {t["reset"]}</button></div>'
            f'<div class="result g-win" id="st-win" hidden><div class="big" id="st-win-t"></div><div class="sub" id="st-win-s"></div>'
            f'<div class="btns"><button type="button" class="btn" id="st-next">{t["next"]}</button><button type="button" class="btn ghost" id="st-share">{t["share"]}</button></div></div>'
            f'<p class="note center"><button type="button" class="linkbtn" id="st-shapes" aria-pressed="false">{t["shapes"]}</button></p>')


SORT = dict(
    slug="sort", path="/games/color-sort/", alt="/en/color-sort/", short="색 정렬", icon="🧪", blurb="병마다 같은 색 공을 모으는 퍼즐",
    title="색 정렬 퍼즐 – 같은 색 공 모으기 (무료·시간 제한 없음)",
    h1="색 정렬",
    desc="병을 눌러 맨 위 공을 옮기고, 병마다 한 가지 색만 모이면 단계를 깹니다. 시간 제한 없이 천천히 머리를 식히는 무료 색 정렬 퍼즐입니다. 되돌리기와 빈 병 추가로 막혀도 편하게 이어 갑니다.",
    lead="병을 눌러 공을 옮기고 <b>병마다 한 가지 색</b>만 남기면 다음 단계로 갑니다. 시간 제한은 없습니다.",
    og_big="색 정렬", og_small="같은 색 공을 병마다 모으는 퍼즐 · 시간 제한 없음",
    scripts=["sort.js"], game=True,
    ui=_sort_ui(dict(daily="오늘의 판", free="자유 플레이", lv="단계", mv="옮긴 횟수", aria="병 목록. 병을 눌러 공을 집고, 넣을 병을 누르세요", undo="되돌리기", extra="빈 병", reset="처음부터",
                     next="다음 단계", share="친구에게 보내기", shapes="색 구분이 어려우면 모양도 표시")),
    content="""
<h2>이렇게 합니다</h2>
<ol><li>공을 옮길 병을 누르면 맨 위의 같은 색 공이 살짝 올라옵니다.</li>
<li>넣을 병을 누르면 공이 옮겨집니다. 넣을 병은 <b>비어 있거나, 맨 위 공의 색이 같아야</b> 합니다.</li>
<li>한 병에는 공이 4개까지 들어갑니다. 같은 색이 위에 여러 개 있으면 들어갈 수 있는 만큼 한꺼번에 옮겨집니다.</li>
<li>모든 병이 한 가지 색 4개씩(또는 빈 병)이 되면 단계를 깹니다. 단계가 오를수록 색이 늘어납니다.</li></ol>
<p>잘못 옮겼다면 <b>되돌리기</b>를 누르세요. 몇 번이든 됩니다. 도저히 막히면 <b>빈 병</b>을 한 단계에 한 번 더 놓을 수 있습니다. 컴퓨터에서는 Tab이나 화살표로 병을 고르고 Enter로 집고 넣습니다.</p>
<h2>잘 푸는 요령</h2>
<ul><li>빈 병은 아껴 쓰세요. 빈 병에 아무 공이나 넣으면 금방 자리가 모자랍니다.</li>
<li>한 병을 한 가지 색으로 먼저 채우겠다고 정하고, 그 색을 위로 꺼내는 순서를 거꾸로 생각해 보세요.</li>
<li>같은 색이 위에 두세 개 겹친 병은 한꺼번에 옮길 수 있어 수를 아낍니다.</li></ul>
<h2>모든 단계는 풀 수 있습니다</h2>
<p>판을 만들 때마다 컴퓨터가 끝까지 풀어 보고, 풀리는 판만 냅니다. 단계마다 공을 새로 무작위로 섞어서 할 때마다 다른 판이 나오고, ‘처음부터’를 누르면 같은 판을 처음 모양으로 다시 합니다. 진행한 단계는 이 기기에 저장되어 다음에 와도 이어서 합니다.</p>
<h2>색을 구분하기 어렵다면</h2>
<p>판 아래 <b>모양도 표시</b>를 누르면 공마다 ●, ■, ▲ 같은 모양이 함께 나와 색이 비슷해 보여도 쉽게 가릴 수 있습니다.</p>
""",
    faq=[('물 정렬, 볼 소트와 같은 게임인가요?', '네, 병에 담긴 공이나 물을 색깔별로 나누는 퍼즐을 물 정렬·볼 소트·공 정렬이라고도 부릅니다. 색 정렬은 그 방식으로 매일툴이 만든 판입니다.'),
         ("시간 제한이 있나요?", "없습니다. 천천히 생각하며 푸는 퍼즐입니다. 옮긴 횟수만 셉니다."),
         ("진행 상황은 어디에 저장되나요?", "깬 단계는 이 기기의 브라우저에 저장됩니다. 서버로 보내지 않으며, 브라우저 데이터를 지우면 1단계부터 다시 합니다."),
         ("단계는 몇 개까지 있나요?", "끝이 없습니다. 색은 12가지까지 늘어나고, 그 뒤로는 같은 난이도의 새 판이 계속 나옵니다.")],
)

EN_SORT = dict(
    slug="en-sort", path="/en/color-sort/", alt="/games/color-sort/", short="Color sort", icon="🧪", blurb="Sort colored balls into tubes, no timer",
    title="Color Sort Puzzle – Sort the Balls by Color (Free, No Timer)",
    h1="Color sort",
    desc="Tap a tube to pick up the top balls, tap another to pour. Get one color in every tube to clear the level. A free, relaxing ball sort puzzle with unlimited undo and no timer.",
    lead="Tap tubes to move balls until <b>each tube holds one color</b>. No timer, unlimited undo.",
    og_big="Color sort", og_small="Sort the balls by color · no timer",
    scripts=["sort.js"], game=True,
    ui=_sort_ui(dict(daily="Daily board", free="Free play", lv="Level", mv="Moves", aria="Tubes. Tap a tube to pick up, then tap where to pour", undo="Undo", extra="Tube", reset="Restart",
                     next="Next level", share="Share", shapes="Hard to tell colors apart? Show shapes too")),
    content="""
<h2>How to play</h2>
<ol><li>Tap a tube. The top balls of the same color lift up.</li>
<li>Tap another tube to pour. It must be <b>empty or have the same color on top</b>.</li>
<li>Each tube holds 4 balls. Matching balls on top move together as far as they fit.</li>
<li>When every tube holds a single color (or is empty), the level is done. More colors appear as you go.</li></ol>
<p>Made a mistake? Press <b>Undo</b> as often as you like. Stuck? Add one extra empty <b>tube</b> per level. On a computer, use Tab or the arrow keys and Enter.</p>
<h2>Every level can be solved</h2>
<p>Each board is checked by a solver before you see it. Every level is freshly shuffled, so each player gets a different board. Restart replays the same board from the start, and your progress is saved on this device.</p>
""",
    faq=[('Is this a ball sort or water sort puzzle?', "Yes. Sorting colored balls or liquid into tubes is often called ball sort or water sort. Color sort uses that idea with MaeilTool's own levels."),
         ("Is there a time limit?", "No. Only your moves are counted."),
         ("Where is my progress saved?", "In this browser on this device. Nothing is sent to a server.")],
)


def _bl_ui(t):
    return (_mode("bl", t) + f'<div class="g-top"><div><small>{t["score"]}</small><b id="bl-score">0</b></div><div class="r"><small>{t["best"]}</small><b id="bl-best">0</b></div></div>'
            f'<div class="bl" id="bl" tabindex="0" role="application" aria-label="{t["aria"]}"><div class="bl-cells" id="bl-cells"></div></div>'
            f'<div class="bl-tray" id="bl-tray" role="group" aria-label="{t["tray"]}"></div>'
            '<p class="sr" id="bl-live" aria-live="polite"></p>'
            f'<div class="g-tools"><button type="button" class="btn ghost" id="bl-swap"></button><button type="button" class="btn ghost" id="bl-new">↺ {t["new"]}</button></div>'
            f'<div class="result g-win" id="bl-out" hidden><div class="k" id="bl-k"></div><div class="big" id="bl-big"></div><div class="sub" id="bl-sub"></div>'
            f'<div class="btns"><button type="button" class="btn" id="bl-again">{t["again"]}</button><button type="button" class="btn ghost" id="bl-share">{t["share"]}</button></div></div>')


BLOCKS = dict(
    slug="blocks", path="/games/blocks/", alt="/en/block-puzzle/", short="블록 채우기", icon="🧱", blurb="조각을 놓아 줄을 채우면 지워지는 퍼즐",
    title="블록 채우기 – 줄을 채워 지우는 블록 퍼즐 (무료·시간 제한 없음)",
    h1="블록 채우기",
    desc="조각 3개를 8×8 판에 끌어다 놓고, 가로나 세로 한 줄을 채우면 지워집니다. 시간 제한 없이 놓을 곳이 없을 때까지 이어 가는 무료 블록 퍼즐입니다. 진행은 기기에 저장돼 언제든 이어서 합니다.",
    lead="조각을 판에 끌어다 놓아 <b>가로·세로 한 줄</b>을 채우면 지워집니다. 시간 제한은 없습니다.",
    og_big="블록 채우기", og_small="줄을 채워 지우는 블록 퍼즐 · 시간 제한 없음",
    scripts=["blocks.js"], game=True,
    ui=_bl_ui(dict(daily="오늘의 판", free="자유 플레이", score="점수", best="최고", aria="블록 판. 조각을 고른 뒤 화살표로 옮기고 Enter로 놓습니다", tray="놓을 조각",
                   new="새 판", again="다시 하기", share="친구에게 점수 보내기")),
    content="""
<h2>이렇게 합니다</h2>
<ol><li>판 아래의 조각 3개 중 하나를 손가락이나 마우스로 끌어 판 위에 놓습니다. 손가락으로 끌면 조각이 손가락 위로 떠서 가리지 않습니다.</li>
<li>끌지 않고 조각을 한 번 누른 뒤, 판에서 놓을 곳을 눌러도 됩니다. 누른 곳이 조각의 가운데가 됩니다.</li>
<li>가로 한 줄이나 세로 한 줄이 꽉 차면 그 줄이 지워집니다. 놓기 전에 지워질 줄이 미리 표시됩니다.</li>
<li>3개를 모두 놓으면 새 조각 3개가 나옵니다. 남은 조각을 놓을 곳이 하나도 없으면 끝납니다.</li></ol>
<p>컴퓨터에서는 Tab으로 조각을 골라 Enter를 누른 뒤, 화살표로 자리를 옮기고 Enter로 놓습니다. Esc는 취소입니다.</p>
<h2>점수</h2>
<ul><li>조각을 놓으면 칸 수만큼 점수를 얻습니다.</li>
<li>줄을 지우면 보너스가 붙고, <b>여러 줄을 한꺼번에</b> 지우면 보너스가 크게 늘어납니다 (1줄 10점, 2줄 40점, 3줄 90점).</li>
<li>놓기 어려운 조각만 남았다면 <b>조각 바꾸기</b>를 쓰세요. 한 판에 2번까지 남은 조각을 새로 받습니다.</li></ul>
<h2>오래 버티는 요령</h2>
<ul><li>3×3 정사각형과 5칸 막대가 들어갈 큰 빈자리를 늘 하나 남겨 두세요.</li>
<li>가장자리와 구석부터 채우면 가운데가 넓게 남아 큰 조각을 놓기 쉽습니다.</li>
<li>한 줄씩 지우기보다 두세 줄을 같이 채워 한 번에 지우면 점수가 훨씬 높습니다.</li></ul>
<h2>언제든 멈추고 이어서</h2>
<p>판은 놓을 때마다 이 기기에 저장됩니다. 창을 닫았다가 다시 와도 하던 판이 그대로 있습니다. 시간 제한이 없으니 쉬는 시간에 몇 수씩 두어도 됩니다.</p>
""",
    faq=[('블록 퍼즐과 같은 게임인가요?', '네, 조각을 판에 놓아 가로·세로 줄을 채워 지우는 블록 퍼즐(블록 맞추기)입니다. 조각을 돌릴 수 없고 시간 제한이 없습니다.'),
         ("시간 제한이 있나요?", "없습니다. 놓을 곳이 없을 때까지 천천히 이어 갑니다."),
         ("하던 판은 어디에 저장되나요?", "이 기기의 브라우저에 저장됩니다. 서버로 보내지 않으며, 브라우저 데이터를 지우면 함께 지워집니다."),
         ("조각은 돌릴 수 있나요?", "돌릴 수 없습니다. 나온 모양 그대로 놓아야 해서, 어디에 놓을지 미리 생각하는 재미가 있습니다.")],
)

EN_BLOCKS = dict(
    slug="en-blocks", path="/en/block-puzzle/", alt="/games/blocks/", short="Block fill", icon="🧱", blurb="Place pieces, fill lines to clear them",
    title="Block Fill – Free Block Puzzle, Clear Rows and Columns (No Timer)",
    h1="Block fill",
    desc="Drag three pieces onto an 8×8 board. Fill a row or column to clear it. Keep going until nothing fits. A free, relaxing block puzzle with no timer, and your game is saved on this device.",
    lead="Drag pieces onto the board. Fill a <b>row or column</b> to clear it. No timer.",
    og_big="Block fill", og_small="Fill rows and columns to clear them · no timer",
    scripts=["blocks.js"], game=True,
    ui=_bl_ui(dict(daily="Daily board", free="Free play", score="Score", best="Best", aria="Block board. Choose a piece, move it with the arrow keys and press Enter to place", tray="Pieces",
                   new="New game", again="Play again", share="Share score")),
    content="""
<h2>How to play</h2>
<ol><li>Drag one of the three pieces onto the board. On a phone the piece floats above your finger so you can see where it goes.</li>
<li>Or tap a piece, then tap the board where you want its center.</li>
<li>A full row or column clears. Lines about to clear are highlighted before you drop.</li>
<li>After all three are placed you get three new ones. The game ends when none of your pieces fit.</li></ol>
<h2>Scoring</h2>
<p>Each block placed is one point. Clearing lines adds a bonus that grows fast for several lines at once (1 line 10, 2 lines 40, 3 lines 90). Twice per game you can swap your remaining pieces.</p>
<p>Your game is saved after every move, so you can close the tab and continue later.</p>
""",
    faq=[('Is this a block puzzle?', "Yes. It's a classic block puzzle: place pieces on the board and fill rows or columns to clear them, with no rotation and no timer."),
         ("Can I rotate pieces?", "No. Pieces are placed as they come."),
         ("Where is my game saved?", "In this browser on this device. Nothing is sent to a server.")],
)


def _mg_ui(t):
    return (_mode("mg", t) + f'<div class="g-top"><div><small>{t["score"]}</small><b id="mg-score">0</b></div><div class="r"><small>{t["best"]}</small><b id="mg-best">0</b></div></div>'
            '<div class="mg" id="mg" tabindex="0" role="img"><div class="mg-bg" aria-hidden="true">' + '<span></span>' * 16 + '</div><div class="mg-tiles" id="mg-tiles" aria-hidden="true"></div></div>'
            '<p class="sr" id="mg-live" aria-live="polite"></p>'
            f'<p class="note center">{t["how"]}</p>'
            f'<div class="g-tools"><button type="button" class="btn ghost" id="mg-undo"></button><button type="button" class="btn ghost" id="mg-new">↺ {t["new"]}</button></div>'
            f'<div class="result g-win" id="mg-out" hidden><div class="k" id="mg-k"></div><div class="big" id="mg-big"></div><div class="sub" id="mg-sub"></div>'
            f'<div class="btns"><button type="button" class="btn" id="mg-again">{t["again"]}</button><button type="button" class="btn ghost" id="mg-share">{t["share"]}</button></div></div>')


MERGE = dict(
    slug="merge", path="/games/merge/", alt="/en/number-merge/", short="숫자 합치기", icon="🔢", blurb="밀어서 같은 숫자끼리 합치는 퍼즐",
    title="숫자 합치기 – 밀어서 같은 숫자를 합치는 퍼즐 게임 (무료)",
    h1="숫자 합치기",
    desc="4×4 판을 위아래 양옆으로 밀어 같은 숫자끼리 합칩니다. 2와 2가 4, 4와 4가 8이 되며 2048까지 키워 보세요. 시간 제한 없이 언제든 이어서 하는 무료 숫자 퍼즐입니다.",
    lead="판을 밀어 <b>같은 숫자끼리 합치세요</b>. 2048을 만들 수 있을까요? 시간 제한은 없습니다.",
    og_big="숫자 합치기", og_small="밀어서 같은 숫자를 합치는 퍼즐 · 시간 제한 없음",
    scripts=["merge.js"], game=True,
    ui=_mg_ui(dict(daily="오늘의 판", free="자유 플레이", score="점수", best="최고", how="휴대폰은 판을 손가락으로 밀고, 컴퓨터는 화살표 키를 누르세요", new="새 판", again="다시 하기", share="친구에게 점수 보내기")),
    content="""
<h2>이렇게 합니다</h2>
<ol><li>판을 위·아래·왼쪽·오른쪽으로 밉니다. 휴대폰은 손가락으로 판을 쓸고, 컴퓨터는 화살표 키(또는 W·A·S·D)를 누릅니다.</li>
<li>모든 숫자가 민 쪽 끝까지 미끄러지고, 부딪친 두 숫자가 같으면 하나로 합쳐집니다. 2+2=4, 4+4=8처럼 두 배가 됩니다.</li>
<li>한 번 밀 때마다 빈칸에 2나 4가 하나 새로 생깁니다.</li>
<li>판이 꽉 차서 더 합칠 수 없으면 끝납니다. 합친 숫자만큼 점수가 오릅니다.</li></ol>
<h2>큰 수를 만드는 요령</h2>
<ul><li><b>가장 큰 수를 한쪽 구석에</b> 두고, 그 구석을 떠나지 않게 미는 방향을 두세 가지로만 씁니다.</li>
<li>큰 수 옆 줄에는 작은 수부터 차례로 쌓아 두면 연달아 합치기 쉽습니다.</li>
<li>실수했다면 <b>되돌리기</b>를 쓰세요. 한 판에 3번까지 바로 전 수로 돌아갑니다.</li></ul>
<h2>천천히, 언제든 이어서</h2>
<p>시간 제한이 없고, 한 수 둘 때마다 이 기기에 저장됩니다. 창을 닫았다가 다시 열어도 하던 판이 그대로 있습니다. 2048을 만든 뒤에도 4096, 8192까지 계속 이어 갈 수 있습니다.</p>
""",
    faq=[('2048 게임과 같은 방식인가요?', '네, 판을 밀어 같은 숫자를 합치는 2048 방식의 숫자 퍼즐입니다. 2048을 만든 뒤에도 판이 꽉 찰 때까지 이어 갈 수 있습니다.'),
         ("시간 제한이 있나요?", "없습니다. 한 수씩 천천히 생각하며 두면 됩니다."),
         ("하던 판은 어디에 저장되나요?", "이 기기의 브라우저에 저장됩니다. 서버로 보내지 않으며, 브라우저 데이터를 지우면 함께 지워집니다."),
         ("2048을 만들면 끝나나요?", "끝나지 않습니다. 축하 알림이 뜬 뒤 판이 꽉 찰 때까지 계속 이어 갈 수 있습니다.")],
)

EN_MERGE = dict(
    slug="en-merge", path="/en/number-merge/", alt="/games/merge/", short="Number merge", icon="🔢", blurb="Slide and merge matching numbers",
    title="Number Merge – Slide and Combine Tiles to 2048 (Free Puzzle)",
    h1="Number merge",
    desc="Slide the 4×4 board up, down, left or right. Matching numbers merge into one: 2+2=4, 4+4=8. Can you reach 2048? A free, relaxing number puzzle with no timer, saved on your device.",
    lead="Slide the board to <b>merge matching numbers</b>. Can you reach 2048? No timer.",
    og_big="Number merge", og_small="Slide and merge matching numbers · no timer",
    scripts=["merge.js"], game=True,
    ui=_mg_ui(dict(daily="Daily board", free="Free play", score="Score", best="Best", how="Swipe the board on a phone, or use the arrow keys", new="New game", again="Play again", share="Share score")),
    content="""
<h2>How to play</h2>
<ol><li>Swipe the board (or press the arrow keys / W A S D). Every tile slides as far as it can.</li>
<li>Two tiles with the same number merge into one with double the value.</li>
<li>After each move a new 2 or 4 appears. The game ends when the board is full and nothing can merge.</li></ol>
<h2>Tips</h2>
<p>Keep your biggest tile in one corner and mostly use two or three directions. You can undo up to 3 times per game. Your game is saved after every move.</p>
""",
    faq=[('Is this a 2048-style game?', 'Yes. You slide the board to merge matching numbers, like 2048, and you can keep going after you reach it.'),
         ("Does it end at 2048?", "No. You can keep going until the board fills up."),
         ("Where is my game saved?", "In this browser on this device. Nothing is sent to a server.")],
)


def _sd_ui(t):
    pad = "".join(f'<button type="button" data-n="{n}"><b>{n}</b><small></small></button>' for n in range(1, 10))
    return ('<p class="challenge" id="sd-vs" hidden></p>' + seg("sd-diff", [("easy", t["easy"]), ("normal", t["normal"]), ("hard", t["hard"])])
            + f'<div class="g-top"><div><small id="sd-kind"></small><b id="sd-time">0:00</b></div><div class="r"><small>{t["miss"]}</small><b id="sd-miss">0</b></div></div>'
            f'<div class="sd-wrap"><div class="sd" id="sd" role="group" aria-label="{t["aria"]}"></div><div class="sd-box" aria-hidden="true">' + '<i></i>' * 9 + '</div>'
            f'<div class="mk-cover sd-cover" id="sd-cover"><button type="button" class="btn" id="sd-start">{t["start"]}</button><p id="sd-cover-p"></p></div></div>'
            '<p class="sr" id="sd-live" aria-live="polite"></p>'
            f'<div class="sd-tools"><button type="button" class="btn ghost" id="sd-undo">{t["undo"]}</button><button type="button" class="btn ghost" id="sd-erase">{t["erase"]}</button>'
            f'<button type="button" class="btn ghost" id="sd-memo" aria-pressed="false">{t["memo"]}</button><button type="button" class="btn ghost" id="sd-hint"></button></div>'
            f'<div class="sd-pad" id="sd-pad" role="group" aria-label="{t["pad"]}">{pad}</div>'
            f'<div class="result g-win" id="sd-out" hidden><div class="k" id="sd-k"></div><div class="big" id="sd-big"></div><div class="sub" id="sd-sub"></div>'
            f'<div class="btns"><button type="button" class="btn ghost" id="sd-share">{t["share"]}</button><button type="button" class="btn ghost card-btn" id="sd-card">{t["card"]}</button></div></div>'
            f'<div class="g-tools"><button type="button" class="btn ghost" id="sd-today">{t["today"]}</button><button type="button" class="btn ghost" id="sd-new">{t["new"]}</button>'
            f'<button type="button" class="btn ghost" id="sd-reset">{t["reset"]}</button></div>')


SUDOKU = dict(
    slug="sudoku", path="/games/sudoku/", alt="/en/sudoku/", short="오늘의 스도쿠", icon="🧩", blurb="하루 한 판, 쉬움부터 어려움까지",
    title="오늘의 스도쿠 – 매일 새 퍼즐, 쉬움·보통·어려움 (무료 온라인 스도쿠)",
    h1="오늘의 스도쿠",
    desc="매일 자정 새로 나오는 스도쿠를 쉬움·보통·어려움으로 골라 풉니다. 메모, 되돌리기, 힌트, 틀린 숫자 표시로 편하게 풀고, 연습 퍼즐도 무제한입니다. 설치·가입 없는 무료 온라인 스도쿠입니다.",
    lead="매일 새로 나오는 스도쿠입니다. <b>쉬움·보통·어려움</b>을 골라 천천히 풀어 보세요.",
    og_big="오늘의 스도쿠", og_small="매일 새 퍼즐 · 쉬움 · 보통 · 어려움",
    scripts=["sudoku.js"], game=True,
    ui=_sd_ui(dict(easy="쉬움", normal="보통", hard="어려움", miss="틀린 횟수", aria="스도쿠 판. 화살표로 칸을 옮기고 숫자 키로 넣습니다", undo="되돌리기", erase="지우기",
                   memo="메모", pad="숫자 넣기", share="친구에게 도전장 보내기", card="이미지로 저장", today="오늘의 퍼즐", new="새 연습 퍼즐", reset="처음부터", start="시작하기")),
    content="""
<h2>이렇게 풉니다</h2>
<ol><li><b>시작하기</b>를 누르면 시간이 흐르기 시작합니다. 페이지만 열어 둔 동안은 시간이 가지 않습니다.</li>
<li>빈칸을 누르고 아래 숫자 버튼을 누르면 숫자가 들어갑니다. 컴퓨터는 숫자 키로 넣고 화살표로 칸을 옮깁니다.</li>
<li>가로 한 줄, 세로 한 줄, 굵은 선으로 나뉜 3×3 칸 안에 <b>1부터 9까지가 한 번씩</b> 들어가야 합니다.</li>
<li>모든 칸을 맞게 채우면 완성입니다. 걸린 시간과 틀린 횟수를 알려 줍니다.</li></ol>
<h2>편하게 푸는 기능</h2>
<ul><li><b>메모</b>: 켜고 숫자를 누르면 칸 안에 작은 후보 숫자를 적어 둡니다. 맞는 숫자를 넣으면 같은 줄과 칸의 메모에서 그 숫자가 저절로 지워집니다.</li>
<li><b>같은 숫자 표시</b>: 칸을 고르면 같은 줄·칸과 같은 숫자가 함께 밝아져 빈자리를 찾기 쉽습니다.</li>
<li><b>틀린 숫자 표시</b>: 맞지 않는 숫자는 빨갛게 보입니다. 숫자 버튼 아래 작은 숫자는 그 숫자가 몇 개 남았는지입니다.</li>
<li><b>힌트</b>: 한 판에 3번, 고른 칸(또는 가장 풀기 쉬운 칸)의 답을 넣어 줍니다.</li></ul>
<h2>매일 새로운 퍼즐</h2>
<p>오늘의 스도쿠는 한국 시간 자정마다 난이도별로 하나씩 새로 나오고, 같은 날에는 누구에게나 같은 퍼즐입니다. 친구와 같은 퍼즐을 누가 빨리 푸는지 견줘 보세요. 더 풀고 싶으면 <b>새 연습 퍼즐</b>을 누르면 끝없이 새 퍼즐이 나옵니다. 모든 퍼즐은 답이 하나뿐이도록 만들어집니다.</p>
<h2>처음 하는 분을 위한 요령</h2>
<ul><li>숫자가 많이 채워진 줄이나 3×3 칸부터 보세요. 빈칸이 하나둘뿐이면 바로 답이 나옵니다.</li>
<li>한 숫자(예: 5)를 정해, 판 전체에서 5가 들어갈 수 있는 자리가 하나뿐인 칸을 찾아보세요.</li>
<li>헷갈리면 메모로 후보를 적어 두고, 후보가 하나만 남는 칸부터 채웁니다.</li></ul>
""",
    faq=[('수도쿠, 넘버 플레이스와 같은 퍼즐인가요?', '네, 스도쿠는 수도쿠라고도 쓰고 넘버 플레이스라고도 부르는 같은 퍼즐입니다. 9×9 판의 줄과 3×3 칸마다 1부터 9까지 한 번씩 넣습니다.'),
         ("하루에 몇 판까지 할 수 있나요?", "오늘의 퍼즐은 난이도별로 하루 한 판씩이고, 새 연습 퍼즐은 횟수 제한 없이 풀 수 있습니다."),
         ("풀던 퍼즐은 저장되나요?", "네. 칸에 숫자를 넣을 때마다 이 기기의 브라우저에 저장되어, 창을 닫았다 와도 이어서 풉니다. 시간은 화면을 보고 있을 때만 흐릅니다."),
         ("답이 여러 개인 퍼즐도 있나요?", "없습니다. 퍼즐을 만들 때 답이 하나뿐인지 컴퓨터가 확인합니다.")],
)

EN_SUDOKU = dict(
    slug="en-sudoku", path="/en/sudoku/", alt="/games/sudoku/", short="Daily sudoku", icon="🧩", blurb="A new puzzle every day, easy to hard",
    title="Daily Sudoku – Free Online Sudoku, Easy, Medium and Hard",
    h1="Daily sudoku",
    desc="A new sudoku every day in easy, medium and hard, plus unlimited practice puzzles. Notes, undo, hints and mistake highlighting make it relaxing. Free, no sign-up.",
    lead="A new sudoku every day. Pick <b>easy, medium or hard</b> and take your time.",
    og_big="Daily sudoku", og_small="New puzzle every day · easy · medium · hard",
    scripts=["sudoku.js"], game=True,
    ui=_sd_ui(dict(easy="Easy", normal="Medium", hard="Hard", miss="Mistakes", aria="Sudoku board. Move with the arrow keys and type a number", undo="Undo", erase="Erase",
                   memo="Notes", pad="Numbers", share="Challenge a friend", card="Save image", today="Today's puzzle", new="New practice", reset="Restart", start="Start")),
    content="""
<h2>How to play</h2>
<ol><li>Tap an empty cell, then a number below. On a computer, type numbers and move with the arrow keys.</li>
<li>Each row, column and 3×3 box must contain <b>1 to 9 exactly once</b>.</li>
<li>Fill every cell correctly to finish. You'll see your time and mistakes.</li></ol>
<h2>Helpful features</h2>
<ul><li><b>Notes</b>: jot small candidates in a cell. Placing a correct number clears it from notes in the same row, column and box.</li>
<li>Matching numbers and the current row, column and box are highlighted. Wrong numbers turn red.</li>
<li><b>Hints</b>: three per puzzle.</li></ul>
<p>The daily puzzle changes at midnight Korea time and is the same for everyone. Every puzzle has exactly one solution. Your progress is saved on this device.</p>
""",
    faq=[('Is this the same as Number Place?', 'Yes. Sudoku is also known as Number Place. Fill each row, column and 3×3 box with 1 to 9 once each.'),
         ("Is my progress saved?", "Yes, in this browser after every move. The timer only runs while the page is visible."),
         ("Can a puzzle have two solutions?", "No. Every puzzle is checked to have exactly one.")],
)

GAME_NEXT = {"make10": ["sort", "reaction", "typing"], "sort": ["blocks", "make10", "roulette"], "blocks": ["merge", "sort", "make10"], "merge": ["blocks", "sudoku", "make10"], "sudoku": ["make10", "merge", "sort"]}
EN_GAME_NEXT = {"en-make10": ["en-sort", "en-reaction", "en-typing"], "en-sort": ["en-blocks", "en-make10", "en-roulette"], "en-blocks": ["en-merge", "en-sort", "en-make10"], "en-merge": ["en-blocks", "en-sudoku", "en-make10"], "en-sudoku": ["en-make10", "en-merge", "en-sort"]}

# 게임 화면 왼쪽(휴대폰은 판 아래)의 랭킹·기록판. '이어서 쓰기 좋은 도구' 대신 둠
MAKE10["board"] = _rank_board(dict(rankh="오늘의 랭킹", loading="랭킹을 불러오는 중입니다", more="50위까지 보기", nickl="랭킹에 나오는 내 닉네임", nameph="2~10자", save="저장"))
EN_MAKE10["board"] = _rank_board(dict(rankh="Today's ranking", loading="Loading the ranking", more="Show top 50", nickl="Your name on the ranking", nameph="2–10 characters", save="Save"))
_KO_NOTE = '기록은 이 기기에만 저장됩니다. 다른 사람과 겨루려면 <a href="/games/make-10/">10 만들기 오늘의 랭킹</a>에 도전해 보세요.'
_EN_NOTE = 'Records are kept on this device only. To compete with others, try the <a href="/en/make-10/">Make 10 daily ranking</a>.'
# 블록 채우기·숫자 합치기·색 정렬: 오늘의 판 랭킹(모두 같은 판) + 내 기록
_RK = dict(rankh="오늘의 판 랭킹", loading="랭킹을 불러오는 중입니다", more="50위까지 보기", nickl="랭킹에 나오는 내 닉네임", nameph="2~10자", save="저장")
_EN_RK = dict(rankh="Today's board ranking", loading="Loading the ranking", more="Show top 50", nickl="Your name on the ranking", nameph="2–10 characters", save="Save")
for _g, _p, _n in ((SORT, "st", "오늘의 판은 모두에게 같은 병 배치가 나오고, 적게 옮겨 다 모을수록 위입니다. 빈 병을 더 놓으면 5번 옮긴 것으로 셉니다."),
                   (BLOCKS, "bl", "오늘의 판은 모두에게 같은 순서로 조각이 나오고, 끝났을 때의 점수로 순위를 매깁니다."),
                   (MERGE, "mg", "오늘의 판은 모두에게 같은 자리에 같은 숫자가 나오고, 끝났을 때의 점수로 순위를 매깁니다.")):
    _g["board"] = _rank_board(_RK, _p) + _rec_board("내 기록", _n + " 자유 플레이 기록은 이 기기에만 저장됩니다.")
for _g, _p, _n in ((EN_SORT, "st", "Everyone gets the same tubes on the daily board. Fewer moves rank higher. Adding a tube counts as 5 moves."),
                   (EN_BLOCKS, "bl", "Everyone gets the same pieces in the same order on the daily board. Ranked by final score."),
                   (EN_MERGE, "mg", "Everyone gets the same new tiles on the daily board. Ranked by final score.")):
    _g["board"] = _rank_board(_EN_RK, _p) + _rec_board("My records", _n + " Free play records stay on this device.")
# 스도쿠: 오늘의 퍼즐(고른 난이도) 완료 시간 랭킹 + 내 기록
SUDOKU["board"] = _rank_board(dict(rankh="오늘의 스도쿠 랭킹", loading="랭킹을 불러오는 중입니다", more="50위까지 보기", nickl="랭킹에 나오는 내 닉네임", nameph="2~10자", save="저장"), "sd") + _rec_board("내 기록", "오늘의 퍼즐을 풀면 걸린 시간으로 순위가 매겨집니다. 연습 퍼즐은 랭킹에 올라가지 않습니다.")
EN_SUDOKU["board"] = _rank_board(dict(rankh="Today's sudoku ranking", loading="Loading the ranking", more="Show top 50", nickl="Your name on the ranking", nameph="2–10 characters", save="Save"), "sd") + _rec_board("My records", "Solve today's puzzle to be ranked by time. Practice puzzles are not ranked.")

GAMES = [MAKE10, SORT, BLOCKS, MERGE, SUDOKU]
EN_GAMES = [EN_MAKE10, EN_SORT, EN_BLOCKS, EN_MERGE, EN_SUDOKU]

# 타자 연습 '오늘의 글' 랭킹 (한글·영문 따로). 페이지 정의는 play.py·content_en.py
from play import TYPING, REACTION
TYPING["board"] = _rank_board(dict(rankh="오늘의 글 랭킹", loading="랭킹을 불러오는 중입니다", more="50위까지 보기", nickl="랭킹에 나오는 내 닉네임", nameph="2~10자", save="저장"), "ty")

# 오늘의 판·올해 기록 안내 (블록 채우기·숫자 합치기·색 정렬)
_YR = "<p>랭킹 옆의 <b>올해 최고 기록</b>은 한 해 동안 가장 좋았던 기록을 모으고, 매년 1월 1일(한국 시간)에 새로 시작합니다. 이 기기에 저장되는 내 기록은 그대로 남습니다.</p>"
_EN_YR = "<p>The <b>yearly best</b> list next to the ranking keeps everyone's best result of the year and resets every January 1 (KST). Records saved on your device are kept.</p>"
SORT["content"] += ("<h2>오늘의 판과 단계 랭킹</h2><p><b>오늘의 판</b>은 하루 동안 모두에게 같은 병 배치가 나오고, 적게 옮겨 다 모을수록 위에 오릅니다. 되돌리기도 한 번 옮긴 것으로 세고, 빈 병을 더 놓으면 5번 옮긴 것으로 셉니다. "
                    "다시 도전하면 그날 가장 좋은 기록만 남습니다.</p><p><b>자유 플레이</b>는 사람마다 판이 달라서 횟수로 겨루지 않고, 올해 가장 높이 깬 단계로 순위를 매깁니다. 단계를 깨면 그 단계까지 온 사람이 몇 명인지 알려 드립니다.</p>" + _YR)
EN_SORT["content"] += ("<h2>Daily board and level ranking</h2><p>On the <b>daily board</b> everyone gets the same tubes for the day, and fewer moves rank higher. Undo counts as a move and adding a tube counts as 5. "
                       "Replay as often as you like; your best of the day is kept.</p><p><b>Free play</b> boards differ per player, so they are ranked by the highest level you clear this year. When you clear a level you see how many players reached it.</p>" + _EN_YR)
BLOCKS["content"] += ("<h2>오늘의 판과 점수</h2><p><b>오늘의 판</b>은 하루 동안 모두에게 같은 순서로 조각이 나와 같은 조건으로 겨룹니다. 놓은 칸마다 1점, 줄을 지우면 지운 줄 수의 제곱 × 10점, "
                      "<b>연달아 지우면</b> 연속 횟수마다 20점이 더 붙습니다. 끝나면 서버가 놓은 순서를 그대로 다시 놓아 점수를 확인한 뒤 랭킹에 올립니다.</p>" + _YR)
EN_BLOCKS["content"] += ("<h2>Daily board and scoring</h2><p>On the <b>daily board</b> everyone gets the same pieces in the same order. Each block placed is 1 point, clearing lines gives lines² × 10, "
                         "and <b>clearing on consecutive moves</b> adds 20 for each move in the streak. When the game ends, the server replays your moves to check the score.</p>" + _EN_YR)
MERGE["content"] += ("<h2>오늘의 판</h2><p><b>오늘의 판</b>은 하루 동안 모두에게 같은 자리에 같은 숫자가 나옵니다. 같은 수를 두면 같은 판이 되므로 실력으로 겨룰 수 있습니다. "
                     "되돌리기도 세 번까지 그대로 쓸 수 있고, 끝나면 서버가 밀어 본 순서를 다시 두어 점수를 확인합니다.</p>" + _YR)
EN_MERGE["content"] += ("<h2>Daily board</h2><p>On the <b>daily board</b> new tiles appear in the same places for everyone, so the same moves give the same board. "
                        "Undo works as usual (3 times), and when the game ends the server replays your moves to check the score.</p>" + _EN_YR)
SUDOKU["content"] += "<h2>올해 최고 기록</h2>" + _YR
EN_SUDOKU["content"] += "<h2>Yearly best</h2>" + _EN_YR
MAKE10["content"] += "<h2>올해 최고 기록</h2>" + _YR
EN_MAKE10["content"] += "<h2>Yearly best</h2>" + _EN_YR
TYPING["content"] += "<h2>올해 최고 기록</h2>" + _YR

SUDOKU["content"] += ("<h2>오늘의 퍼즐 랭킹 규칙</h2><p>2026년 12월 6일 퍼즐부터 <b>오늘의 퍼즐</b>은 틀린 칸을 빨갛게 표시하지 않고 힌트도 없이 풉니다. "
                      "숫자를 하나씩 넣어 보며 맞는 것을 찾는 방법을 막아, 걸린 시간으로만 공정하게 겨루기 위해서입니다. 다 채웠는데 맞지 않는 칸이 있으면 알려 드립니다. "
                      "<b>연습 퍼즐</b>은 지금처럼 틀린 칸 표시와 힌트를 쓸 수 있습니다.</p>")
EN_SUDOKU["content"] += ("<h2>Daily ranking rules</h2><p>From the December 6, 2026 puzzle, the <b>daily puzzle</b> shows no red mistake marks and has no hints, "
                         "so nobody can find answers by trying numbers, and the ranking compares solving time fairly. If the grid is full but something is off, we tell you. "
                         "<b>Practice puzzles</b> keep mistake marks and hints.</p>")

# 반응속도 테스트: 오늘의 랭킹 (5판 평균, 빠를수록 위)
REACTION["board"] = _rank_board(dict(rankh="오늘의 반응속도 랭킹", loading="랭킹을 불러오는 중입니다", more="50위까지 보기", nickl="랭킹에 나오는 내 닉네임", nameph="2~10자", save="저장"), "rx")
REACTION["content"] += ("<h2>오늘의 랭킹</h2><p>5번을 다 재면 평균이 오늘의 랭킹에 올라가고, 하루 동안 가장 빠른 평균만 남습니다. 서버는 다섯 판이 모두 100~1500ms 안인지, "
                        "시작한 뒤 실제로 흐른 시간이 기다림과 반응 시간을 더한 것보다 긴지를 확인해 사람이 낼 수 없는 기록을 거릅니다. 다만 화면과 터치의 지연은 기기마다 달라 "
                        "같은 사람도 휴대폰과 컴퓨터에서 기록이 조금 다를 수 있습니다.</p>" + _YR)

SORT["content"] += ("<h2>막히지 않게 도와 드립니다</h2><p>모든 판은 처음에 풀리는 것을 확인하고 냅니다. 그래도 옮기다 보면 더는 풀 수 없는 상태가 될 수 있어서, "
                    "한 번 옮길 때마다 컴퓨터가 끝까지 풀어 봅니다. 막히면 바로 알려 드리고, 빈 병 하나로 풀리면 <b>빈 병 놓기</b>를, 아니면 <b>풀 수 있던 곳으로 돌아가기</b>를 한 번에 누를 수 있습니다. "
                    "오늘의 판에서는 돌아간 수만큼 옮긴 횟수에 더해집니다.</p>")
EN_SORT["content"] += ("<h2>No dead ends</h2><p>Every board is checked to be solvable before you get it. After each move the game also checks whether it can still be solved. "
                       "If not, it tells you right away and offers one tap: <b>Add a tube</b> when one more tube fixes it, or <b>Go back</b> to the last solvable position. On the daily board each step back counts as a move.</p>")

# ---- 네모 로직 (노노그램): 오늘의 판(모두 같은 10×10, 시간 랭킹) + 자유 플레이(5·8·12) ----
def _nn_ui(t):
    return ('<p class="challenge" id="nn-vs" hidden></p>' + seg("nn-mode", [("daily", t["daily"]), ("free", t["free"])])
            + seg("nn-size", [("5", "5×5"), ("8", "8×8"), ("12", "12×12")])
            + f'<div class="g-top"><div><small>{t["time"]}</small><b id="nn-time">0:00</b></div><div class="nn-mid"><span class="g-life" id="nn-life" role="img" hidden></span><small id="nn-miss" hidden></small></div><div class="r"><small>{t["fill"]}</small><b id="nn-fill">0</b></div></div>'
            f'<div class="nn-wrap" id="nn-wrap"><div class="nn" id="nn" tabindex="0" role="application" aria-label="{t["aria"]}"></div>'
            f'<div class="mk-cover nn-cover" id="nn-cover"><button type="button" class="btn" id="nn-start">{t["start"]}</button><p id="nn-cover-p"></p></div></div>'
            '<p class="sr" id="nn-live" aria-live="polite"></p>'
            f'<div class="nn-tools"><div class="seg nn-tool" id="nn-tool" role="group" aria-label="{t["tool"]}"><button type="button" data-v="1"><i class="nn-sw on" aria-hidden="true"></i>{t["paint"]}</button>'
            f'<button type="button" data-v="2"><i class="nn-sw x" aria-hidden="true"></i>{t["mark"]}</button></div>'
            f'<button type="button" class="btn ghost" id="nn-undo">{t["undo"]}</button></div>'
            f'<p class="nn-how">{t["how"]}</p>'
            f'<div class="result g-win" id="nn-out" hidden><div class="k" id="nn-k"></div><div class="big" id="nn-big"></div><div class="sub" id="nn-sub"></div>'
            f'<div class="btns"><button type="button" class="btn" id="nn-again"></button><button type="button" class="btn ghost" id="nn-share">{t["share"]}</button><button type="button" class="btn ghost card-btn" id="nn-card">{t["card"]}</button></div></div>'
            f'<div class="g-tools"><button type="button" class="btn ghost" id="nn-new" hidden>{t["new"]}</button><button type="button" class="btn ghost" id="nn-reset">{t["reset"]}</button></div>')


NONO = dict(
    slug="nono", path="/games/nonogram/", alt="/en/nonogram/", short="네모 로직", icon="🟪", blurb="숫자 힌트로 숨은 그림 칠하기",
    title="네모 로직 – 매일 새 판, 숫자로 그림 찾는 퍼즐 (무료 온라인 노노그램)",
    h1="네모 로직",
    desc="줄마다 적힌 숫자만큼 칸을 칠해 숨은 그림을 찾는 네모 로직(노노그램) 퍼즐입니다. 매일 자정 모두에게 같은 10×10 판이 나와 시간으로 겨루고, 5×5·8×8·12×12 자유 플레이는 끝없이 할 수 있습니다. 찍지 않아도 풀리는 판만 냅니다.",
    lead="줄마다 적힌 <b>숫자만큼 칸을 칠해</b> 숨은 무늬를 찾습니다. 찍지 않고 추리만으로 풀리는 판만 나옵니다.",
    og_big="네모 로직", og_small="숫자 힌트로 칠하는 그림 퍼즐 · 매일 새 판",
    scripts=["nono.js"], game=True,
    ui=_nn_ui(dict(daily="오늘의 판", free="자유 플레이", time="시간", fill="칠한 칸", aria="네모 로직 판. 화살표로 칸을 옮기고 스페이스로 칠하고 X로 ✕를 표시합니다",
                   start="시작하기", tool="누르면 할 일", paint="칠하기", mark="빈칸 표시", undo="되돌리기",
                   how="틀린 칸을 칠하면 하트가 하나 줄고 빨간 ✕가 놓입니다. 하트 3개를 다 잃으면 처음부터 다시 풉니다. 누른 채 끌면 한 줄을 한 번에 칠합니다.",
                   share="친구에게 도전장 보내기", card="이미지로 저장", new="새 판", reset="모두 지우기")),
    content="""
<h2>이렇게 풉니다</h2>
<ol><li><b>시작하기</b>를 누르면 판이 나오고 시간이 흐릅니다. 화면을 보고 있을 때만 시간이 갑니다.</li>
<li>판 왼쪽 숫자는 그 가로줄, 위쪽 숫자는 그 세로줄에서 <b>이어서 칠할 칸 수</b>입니다. 숫자가 <b>3 1</b>이면 3칸을 칠하고, 한 칸 이상 띄운 뒤 1칸을 칠합니다.</li>
<li>칸을 누르면 칠해집니다. 누른 채 끌면 가로나 세로 한 줄을 한 번에 칠합니다.</li>
<li><b>틀린 칸을 칠하면</b> 하트가 하나 줄고 그 칸에 빨간 ✕가 놓입니다. 맞게 칠한 칸은 그대로 남습니다. 하트 3개를 다 잃으면 판을 처음부터 다시 풉니다.</li>
<li>칠하면 안 되는 칸은 <b>빈칸 표시</b>로 바꿔 눌러 두면 헷갈리지 않습니다. 컴퓨터는 오른쪽 버튼으로 바로 ✕를 놓습니다.</li>
<li>묶음 하나를 다 칠하면 그 숫자가 흐려지고, 한 줄을 다 칠하면 남은 칸에 ✕가 저절로 놓입니다. 칠해야 할 칸을 모두 칠하면 완성입니다.</li></ol>
<h2>처음 하는 분을 위한 요령</h2>
<ul><li><b>큰 숫자부터</b> 보세요. 10칸 줄에 8이 있으면 어디에 놓든 가운데 6칸은 반드시 칠해집니다.</li>
<li>숫자들의 합과 사이 빈칸 수를 더한 값이 줄 길이와 같으면 그 줄은 바로 다 정해집니다 (예: 10칸에 <b>4 5</b>).</li>
<li>한 줄이 다 맞으면 남은 칸에 ✕를 놓아 두고, 그 ✕를 실마리로 엇갈리는 줄을 다시 봅니다.</li>
<li>모든 판은 찍지 않고 줄 하나씩 따져 가면 끝까지 풀리도록 컴퓨터가 확인해서 냅니다.</li></ul>
<h2>오늘의 판과 랭킹</h2>
<p><b>오늘의 판</b>은 한국 시간 자정마다 바뀌는 10×10 판으로, 하루 동안 누구에게나 같습니다. 다 풀면 걸린 시간에 <b>실수 1번마다 20초</b>를 더한 기록으로 오늘의 랭킹에 오르고, 다시 풀어도 처음 기록이 남습니다. 하트를 다 잃어 다시 풀어도 시간과 실수는 이어집니다. 
서버는 칠한 순서를 다시 두어 실수 횟수를 세고, 낸 답이 오늘 판의 답과 같은지, 시작한 뒤 실제로 흐른 시간보다 짧게 적지 않았는지 확인합니다. <b>자유 플레이</b>는 5×5, 8×8, 12×12 판을 끝없이 새로 만들어 주고, 크기별 최고 기록이 이 기기에 저장됩니다.</p>
""",
    faq=[('노노그램, 일러스트 로직과 같은 퍼즐인가요?', '네, 네모 로직은 노노그램·일러스트 로직·그림 로직이라고도 부르는 같은 종류의 퍼즐입니다. 판은 모두 매일툴이 새로 만든 무늬입니다.'),
         ("답이 두 개인 판도 있나요?", "없습니다. 줄 하나씩 따져서 끝까지 풀리는지, 그 답이 하나뿐인지 컴퓨터가 확인한 판만 냅니다."),
         ("풀던 판은 저장되나요?", "네. 칸을 칠할 때마다 이 기기의 브라우저에 저장되어 창을 닫았다 와도 이어서 풉니다."),
         ("틀린 칸을 알려 주나요?", "네. 틀린 칸을 칠하는 순간 하트가 하나 줄고 그 칸에 빨간 ✕가 놓입니다. 그래서 찍어서 풀면 하트와 시간을 잃고, 추리로 푸는 편이 빠릅니다.")],
)

EN_NONO = dict(
    slug="en-nono", path="/en/nonogram/", alt="/games/nonogram/", short="Nonogram", icon="🟪", blurb="Fill cells from number clues",
    title="Daily Nonogram – Free Online Picture Logic Puzzle",
    h1="Daily nonogram",
    desc="Fill cells so every row and column matches its number clues and reveal the hidden pattern. A new 10×10 board every day for a time ranking, plus endless 5×5, 8×8 and 12×12 boards. Every board is solvable by logic alone.",
    lead="Fill cells so each row and column <b>matches its numbers</b>. Every board can be solved by logic, no guessing.",
    og_big="Daily nonogram", og_small="Number-clue picture puzzle · new board every day",
    scripts=["nono.js"], game=True,
    ui=_nn_ui(dict(daily="Daily board", free="Free play", time="Time", fill="Filled", aria="Nonogram board. Move with the arrow keys, Space fills, X marks a cell",
                   start="Start", tool="What a tap does", paint="Fill", mark="Mark empty", undo="Undo",
                   how="Filling a wrong cell costs a heart and leaves a red ✕. Lose all 3 and the board starts over. Drag to fill a whole line at once.",
                   share="Challenge a friend", card="Save image", new="New board", reset="Clear all")),
    content="""
<h2>How to play</h2>
<ol><li>Press <b>Start</b> to reveal the board and start the timer. The timer only runs while the page is visible.</li>
<li>Numbers on the left of a row and above a column are the <b>runs of filled cells</b> in that line, in order. <b>3 1</b> means three filled cells, at least one gap, then one.</li>
<li>Tap a cell to fill it. Drag to fill a whole row or column at once.</li>
<li><b>Filling a wrong cell</b> costs a heart and leaves a red ✕. Correct cells stay. Lose all 3 hearts and the board starts over.</li>
<li>Switch to <b>Mark empty</b> to mark cells that must stay empty. With a mouse, right-click marks ✕.</li>
<li>A clue number fades when its run is complete, and a finished line gets ✕ in its empty cells automatically. Fill every cell of the picture to finish.</li></ol>
<h2>Tips</h2>
<ul><li>Start with big numbers: an 8 in a 10-cell line always fills the middle 6 cells.</li>
<li>If the clues plus the gaps between them add up to the line length, the whole line is decided.</li>
<li>Every board is checked to be solvable one line at a time, with exactly one answer.</li></ul>
<h2>Daily board and ranking</h2>
<p>The <b>daily board</b> is a 10×10 board that changes at midnight Korea time and is the same for everyone. Solve it to be ranked by time plus <b>20 seconds per mistake</b>. If you run out of hearts and start over, the clock and mistakes carry on. <b>Free play</b> makes endless 5×5, 8×8 and 12×12 boards and keeps your best time for each size on this device.</p>
""",
    faq=[('Is this the same as hanjie or paint by numbers?', 'Yes. Nonograms are also called hanjie or paint-by-numbers logic puzzles. Every pattern here is made for this site.'),
         ("Can a board have two answers?", "No. Every board is checked by a line-by-line solver to have exactly one answer."),
         ("Is my progress saved?", "Yes, in this browser after every move."),
         ("Does it tell me when I am wrong?", "Yes. A wrong cell costs a heart right away and is marked with a red ✕, so guessing costs time and lives.")],
)
NONO["board"] = _rank_board(dict(rankh="오늘의 판 랭킹", loading="랭킹을 불러오는 중입니다", more="50위까지 보기", nickl="랭킹에 나오는 내 닉네임", nameph="2~10자", save="저장"), "nn") + _rec_board("내 기록", "오늘의 판을 풀면 걸린 시간으로 순위가 매겨집니다. 자유 플레이 기록은 이 기기에만 저장됩니다.")
EN_NONO["board"] = _rank_board(dict(rankh="Today's board ranking", loading="Loading the ranking", more="Show top 50", nickl="Your name on the ranking", nameph="2–10 characters", save="Save"), "nn") + _rec_board("My records", "Solve today's board to be ranked by time. Free play records stay on this device.")
NONO["content"] += "<h2>올해 최고 기록</h2>" + _YR
EN_NONO["content"] += "<h2>Yearly best</h2>" + _EN_YR
GAMES.append(NONO)
EN_GAMES.append(EN_NONO)
GAME_NEXT["nono"] = ["sudoku", "make10", "sort"]
GAME_NEXT["sudoku"] = ["nono", "make10", "merge"]
EN_GAME_NEXT["en-nono"] = ["en-sudoku", "en-make10", "en-sort"]
EN_GAME_NEXT["en-sudoku"] = ["en-nono", "en-make10", "en-merge"]

# ---- 한붓그리기: 오늘의 판(세 판 이어서, 합친 시간 랭킹) + 자유 플레이(단계마다 판이 커짐) ----
def _os_ui(t):
    return ('<p class="challenge" id="os-vs" hidden></p>' + seg("os-mode", [("daily", t["daily"]), ("free", t["free"])])
            + f'<div class="g-top"><div><small id="os-kind"></small><b id="os-time">0:00</b></div><div class="nn-mid"><span class="g-life" id="os-life" role="img" hidden></span></div><div class="r"><small>{t["left"]}</small><b id="os-left">0</b></div></div>'
            f'<div class="os-wrap" id="os-wrap"><div class="os" id="os" tabindex="0" role="application" aria-label="{t["aria"]}"></div>'
            f'<div class="mk-cover os-cover" id="os-cover"><button type="button" class="btn" id="os-start">{t["start"]}</button><p id="os-cover-p"></p></div></div>'
            f'<p class="os-warn" id="os-warn" hidden>{t["warn"]}</p>'
            '<p class="sr" id="os-live" aria-live="polite"></p>'
            f'<div class="os-tools"><button type="button" class="btn ghost" id="os-undo">{t["undo"]}</button><button type="button" class="btn ghost" id="os-reset">{t["reset"]}</button></div>'
            f'<p class="nn-how">{t["how"]}</p>'
            f'<div class="result g-win" id="os-out" hidden><div class="k" id="os-k"></div><div class="big" id="os-big"></div><div class="sub" id="os-sub"></div>'
            f'<div class="btns"><button type="button" class="btn" id="os-again"></button><button type="button" class="btn ghost" id="os-share">{t["share"]}</button><button type="button" class="btn ghost card-btn" id="os-card">{t["card"]}</button></div></div>'
            f'<div class="g-tools"><button type="button" class="btn ghost" id="os-new" hidden>{t["new"]}</button></div>')


STROKE = dict(
    slug="onestroke", path="/games/one-stroke/", alt="/en/one-stroke/", short="한붓그리기", icon="✏️", blurb="모든 칸을 한 번씩 지나는 길 긋기",
    title="한붓그리기 – 모든 칸을 한 번에 잇는 퍼즐, 매일 새 판 (무료 온라인 게임)",
    h1="한붓그리기",
    desc="시작 칸에서 손을 떼지 않고 모든 칸을 한 번씩만 지나도록 길을 긋는 한붓그리기 퍼즐입니다. 매일 자정 모두에게 같은 세 판이 나와 합친 시간으로 겨루고, 자유 플레이는 단계마다 판이 커집니다. 한 손으로 끌기만 하면 됩니다.",
    lead="동그라미가 있는 칸에서 출발해 <b>모든 칸을 한 번씩만</b> 지나도록 길을 그어 보세요.",
    og_big="한붓그리기", og_small="모든 칸을 한 번에 잇는 길 · 매일 새 판",
    scripts=["stroke.js"], game=True,
    ui=_os_ui(dict(daily="오늘의 판", free="자유 플레이", left="남은 칸", aria="한붓그리기 판. 화살표로 길을 잇고 지나온 쪽으로 가면 지웁니다",
                   start="시작하기", warn="더 갈 수 없는 칸이 생겼습니다. 빨간 칸을 지나도록 길을 조금 되돌려 보세요.", undo="되돌리기", reset="처음부터",
                   how="끝 칸에서 끌면 길이 이어집니다. 길을 되돌리면 몇 칸이든 하트가 하나 줄고, 하트 없이 되돌리면 처음부터 다시 그립니다.",
                   share="친구에게 도전장 보내기", card="이미지로 저장", new="같은 단계 다른 판")),
    content="""
<h2>이렇게 합니다</h2>
<ol><li><b>시작하기</b>를 누르면 판이 나옵니다. 작은 동그라미가 있는 칸이 출발점입니다.</li>
<li>출발점에서 손가락(또는 마우스)을 누른 채 위·아래·왼쪽·오른쪽 칸으로 끌면 길이 이어집니다. 칸을 하나씩 눌러도 됩니다.</li>
<li>어두운 칸은 벽이라 지날 수 없습니다. 벽을 뺀 <b>모든 칸을 한 번씩만</b> 지나면 완성입니다. 끝나는 칸은 어디든 괜찮습니다.</li>
<li>왔던 칸으로 되돌아가면 길이 지워지고, 이미 지나온 칸을 누르면 그 칸까지 되돌아갑니다.</li>
<li>판마다 <b>하트</b>가 3개(8×8부터 4개) 있습니다. 길을 되돌릴 때마다 한 번에 몇 칸을 지우든 하트가 하나 줄어듭니다. 끄는 도중 손가락이 넘쳐 방금 그은 칸을 바로 되돌리는 것은 세지 않습니다.</li>
<li>하트가 없을 때 되돌리면 그 판을 처음부터 다시 그리고 하트가 다시 찹니다. <b>처음부터</b> 버튼도 하트를 채워 줍니다. 오늘의 판에서는 그동안에도 시간이 흐릅니다.</li></ol>
<h2>막히지 않는 요령</h2>
<ul><li>구석 칸과 벽 옆 칸은 드나들 길이 적습니다. 이런 칸을 먼저 지나가도록 길을 잡으면 덜 막힙니다.</li>
<li>판 가장자리를 따라 돌다가 안쪽으로 지그재그로 채우면 대부분 풀립니다.</li>
<li>더는 갈 수 없는 칸이 생기면 그 칸이 빨갛게 보입니다. 그 칸 근처까지 한 번에 크게 되돌리면 하트 하나로 끝납니다.</li>
<li>하트가 있으니 이리저리 찔러 보기보다 몇 칸 앞을 내다보고 긋는 편이 빠릅니다.</li></ul>
<h2>오늘의 판과 랭킹</h2>
<p><b>오늘의 판</b>은 한국 시간 자정마다 바뀌는 6×6, 7×7, 8×8 세 판으로, 하루 동안 누구에게나 같습니다. 세 판을 이어서 풀고 합친 시간으로 순위를 매깁니다. 
서버는 낸 길이 정말 모든 칸을 한 번씩 지나는지, 시작한 뒤 실제로 흐른 시간보다 짧게 적지 않았는지 확인합니다. 모든 판은 출발점에서 다 지나는 길이 있는 것을 확인하고 냅니다. 길은 여러 가지일 수 있고, 어느 길이든 맞습니다.</p>
<p><b>자유 플레이</b>는 5×5부터 시작해 단계를 깰 때마다 판이 조금씩 커지고 벽이 늘어납니다.</p>
""",
    faq=[('한 붓 그리기, 선 잇기 퍼즐과 같은가요?', '네, 손을 떼지 않고 모든 칸을 한 번씩 지나는 길을 긋는 퍼즐로, 원 라인·선 잇기 퍼즐이라고도 부릅니다.'),
         ("끝나는 칸이 정해져 있나요?", "아닙니다. 출발점만 정해져 있고, 모든 칸을 한 번씩 지나면 어디서 끝나도 완성입니다."),
         ("풀 수 없는 판도 나오나요?", "아닙니다. 판을 만들 때 출발점에서 모든 칸을 지나는 길이 있는지 컴퓨터가 확인합니다."),
         ("한 손으로 할 수 있나요?", "네. 엄지로 끌기만 하면 되고, 칸을 하나씩 눌러도 이어집니다. 화면을 보고 있을 때만 시간이 흐릅니다.")],
)

EN_STROKE = dict(
    slug="en-onestroke", path="/en/one-stroke/", alt="/games/one-stroke/", short="One stroke", icon="✏️", blurb="Draw one line through every cell",
    title="One Stroke Puzzle – Draw a Line Through Every Cell, Daily Boards",
    h1="One stroke",
    desc="Start at the circle and draw one line that passes through every open cell exactly once. Three new boards every day for a time ranking, plus a free play mode that grows level by level. One thumb is all you need.",
    lead="Start at the circle and draw one line through <b>every cell exactly once</b>.",
    og_big="One stroke", og_small="One line through every cell · new boards daily",
    scripts=["stroke.js"], game=True,
    ui=_os_ui(dict(daily="Daily boards", free="Free play", left="Cells left", aria="One stroke board. Arrow keys extend the line, going back erases",
                   start="Start", warn="A cell can no longer be reached. Back up the line so it can pass the red cell.", undo="Undo", reset="Restart",
                   how="Drag from the end of the line to extend it. Backing up costs one heart however far you go; with no hearts left, the board restarts.",
                   share="Challenge a friend", card="Save image", new="Another board")),
    content="""
<h2>How to play</h2>
<ol><li>Press <b>Start</b>. The cell with a small circle is where the line begins.</li>
<li>Drag up, down, left or right to extend the line, or tap the next cell.</li>
<li>Dark cells are walls. Pass through <b>every other cell exactly once</b> to win. The line can end anywhere.</li>
<li>Drag back over the line to erase, or tap a cell on the line to go back to it.</li>
<li>Each board has 3 <b>hearts</b> (4 from 8×8). Every time you back up costs one heart, however many cells you erase. Instantly undoing a cell you just overshot in the same drag is free.</li>
<li>Backing up with no hearts left restarts the board and refills the hearts. <b>Restart</b> also refills them. On daily boards the clock keeps running.</li></ol>
<h2>Tips</h2>
<ul><li>Corners and cells next to walls have few ways in and out. Visit them early.</li>
<li>If a cell turns red, it can no longer be reached. Back up and try another way.</li></ul>
<h2>Daily boards and ranking</h2>
<p>The <b>daily boards</b> are a 6×6, a 7×7 and an 8×8 board that change at midnight Korea time and are the same for everyone. Solve all three in a row; your total time is ranked. Any valid line counts. <b>Free play</b> starts at 5×5 and grows as you level up.</p>
""",
    faq=[('Is this a one-line puzzle?', 'Yes. Drawing a single path through every cell is often called a one-line or one-stroke drawing puzzle.'),
         ("Is the end cell fixed?", "No. Only the start is fixed. Cover every cell once and you're done."),
         ("Can a board be impossible?", "No. Every board is checked to have a full line from the start.")],
)
STROKE["board"] = _rank_board(dict(rankh="오늘의 판 랭킹", loading="랭킹을 불러오는 중입니다", more="50위까지 보기", nickl="랭킹에 나오는 내 닉네임", nameph="2~10자", save="저장"), "os") + _rec_board("내 기록", "오늘의 판 세 판을 풀면 합친 시간으로 순위가 매겨집니다. 자유 플레이 단계는 이 기기에만 저장됩니다.")
EN_STROKE["board"] = _rank_board(dict(rankh="Today's board ranking", loading="Loading the ranking", more="Show top 50", nickl="Your name on the ranking", nameph="2–10 characters", save="Save"), "os") + _rec_board("My records", "Solve today's three boards to be ranked by total time. Free play levels stay on this device.")
STROKE["content"] += "<h2>올해 최고 기록</h2>" + _YR
EN_STROKE["content"] += "<h2>Yearly best</h2>" + _EN_YR
GAMES.append(STROKE)
EN_GAMES.append(EN_STROKE)

# ---- 짝 맞추기: 랭킹 판(20장, 서버가 섞고 한 장씩 알려 줌) + 자유 플레이(12·16·20·30장) ----
def _mt_ui(t):
    return ('<p class="challenge" id="mt-vs" hidden></p>' + seg("mt-mode", [("daily", t["daily"]), ("free", t["free"])])
            + seg("mt-size", [("12", t["c"].format(12)), ("16", t["c"].format(16)), ("20", t["c"].format(20)), ("30", t["c"].format(30))])
            + f'<div class="g-top"><div><small>{t["time"]}</small><b id="mt-time">0:00</b></div><div class="mt-mid"><small id="mt-pairs"></small></div><div class="r"><small>{t["moves"]}</small><b id="mt-moves">0</b></div></div>'
            '<div class="mk-track" aria-hidden="true"><i id="mt-bar"></i></div>'
            f'<div class="mt-wrap" id="mt-wrap"><div class="mt" id="mt" role="group" aria-label="{t["aria"]}"></div>'
            f'<div class="mk-cover mt-cover" id="mt-cover"><button type="button" class="btn" id="mt-start">{t["start"]}</button><p id="mt-cover-p"></p></div></div>'
            '<p class="sr" id="mt-live" aria-live="polite"></p>'
            f'<div class="result g-win" id="mt-out" hidden><div class="k" id="mt-k"></div><div class="big" id="mt-big"></div><div class="sub" id="mt-sub"></div>'
            f'<div class="btns"><button type="button" class="btn" id="mt-again"></button><button type="button" class="btn ghost" id="mt-share">{t["share"]}</button><button type="button" class="btn ghost card-btn" id="mt-card">{t["card"]}</button></div></div>'
            f'<div class="g-tools"><button type="button" class="btn ghost" id="mt-new"></button></div>')


MATCH = dict(
    slug="match", path="/games/memory-match/", alt="/en/memory-match/", short="짝 맞추기", icon="🃏", blurb="카드를 뒤집어 같은 그림 찾기",
    title="짝 맞추기 – 같은 그림 카드 찾기 기억력 게임, 오늘의 랭킹 (무료)",
    h1="짝 맞추기",
    desc="카드를 두 장씩 뒤집어 같은 그림을 찾는 기억력 게임입니다. 20장 랭킹 판은 적게 뒤집을수록 위에 오르고, 자유 플레이는 12장부터 30장까지 고를 수 있습니다. 설명 없이 바로 할 수 있고, 설치·가입이 필요 없습니다.",
    lead="카드를 두 장씩 뒤집어 <b>같은 그림</b>을 찾아보세요. 어디에 무엇이 있었는지 기억하면 빨라집니다.",
    og_big="짝 맞추기", og_small="같은 그림 카드 찾기 · 오늘의 랭킹",
    scripts=["match.js"], game=True,
    ui=_mt_ui(dict(daily="랭킹 판", free="자유 플레이", c="{}장", time="시간", moves="뒤집은 횟수", aria="짝 맞추기 카드. 카드를 눌러 뒤집습니다",
                   start="시작하기", share="친구에게 도전장 보내기", card="이미지로 저장")),
    content="""
<h2>이렇게 합니다</h2>
<ol><li><b>시작하기</b>를 누르면 카드가 모두 엎어진 채로 나옵니다.</li>
<li>카드 두 장을 차례로 누르면 그림이 보입니다. 같은 그림이면 그대로 펼쳐지고, 다르면 잠시 뒤 다시 엎어집니다.</li>
<li>다른 두 장이 보이는 동안 다른 카드를 누르면 기다리지 않고 바로 다음으로 넘어갑니다.</li>
<li>모든 짝을 찾으면 끝입니다. 두 장을 뒤집을 때마다 <b>뒤집은 횟수</b>가 하나씩 늘어납니다.</li></ol>
<h2>잘하는 요령</h2>
<ul><li>처음 몇 번은 아직 안 본 카드를 뒤집어 그림 자리를 넓게 알아 두세요.</li>
<li>한 장을 뒤집었을 때 같은 그림을 전에 본 적이 있으면, 그 자리를 바로 눌러 짝을 맞춥니다.</li>
<li>줄과 칸으로 외우면 쉽습니다. 예: "해는 둘째 줄 오른쪽 끝".</li></ul>
<h2>랭킹 판</h2>
<p><b>랭킹 판</b>은 20장(10쌍)으로, 적게 뒤집을수록 위에 오르고 횟수가 같으면 빨리 끝낸 사람이 위입니다. 가장 적게 하면 10번입니다. 
랭킹 판은 시작할 때마다 서버가 카드를 새로 섞고, 카드를 뒤집을 때 한 장씩만 그림을 알려 주며 뒤집은 횟수도 서버가 셉니다. 그래서 화면을 들여다봐도 미리 답을 알 수 없습니다. 
하루에 여러 번 할 수 있고, 그날 가장 좋은 기록만 남습니다. <b>자유 플레이</b>는 12장, 16장, 20장, 30장 중에 골라 크기별 최고 기록을 이 기기에 남깁니다.</p>
""",
    faq=[('메모리 게임, 카드 뒤집기와 같은 게임인가요?', '네, 카드를 두 장씩 뒤집어 같은 그림을 찾는 메모리 게임(카드 뒤집기, 같은 그림 찾기)입니다. 카드 그림은 매일툴이 직접 그렸습니다.'),
         ("하루에 몇 번 할 수 있나요?", "랭킹 판은 몇 번이든 다시 할 수 있고, 그날 가장 좋은 기록 하나만 랭킹에 남습니다."),
         ("카드 그림이 비슷해서 헷갈려요.", "그림마다 모양과 색이 모두 다르게 그렸습니다. 색을 구분하기 어려워도 모양으로 찾을 수 있습니다."),
         ("중간에 창을 닫으면 어떻게 되나요?", "같은 날 다시 열면 맞춘 카드와 횟수를 그대로 이어서 합니다. 시간은 화면을 보고 있을 때만 흐릅니다.")],
)

EN_MATCH = dict(
    slug="en-match", path="/en/memory-match/", alt="/games/memory-match/", short="Memory match", icon="🃏", blurb="Flip cards to find pairs",
    title="Memory Match – Free Card Matching Game with Daily Ranking",
    h1="Memory match",
    desc="Flip two cards at a time to find matching pictures. The 20-card ranked game rewards fewer tries, and free play lets you pick 12 to 30 cards. No sign-up, no install.",
    lead="Flip two cards at a time to find <b>matching pictures</b>. Remember where things were.",
    og_big="Memory match", og_small="Find the pairs · daily ranking",
    scripts=["match.js"], game=True,
    ui=_mt_ui(dict(daily="Ranked", free="Free play", c="{} cards", time="Time", moves="Tries", aria="Memory cards. Tap a card to flip it",
                   start="Start", share="Challenge a friend", card="Save image")),
    content="""
<h2>How to play</h2>
<ol><li>Press <b>Start</b>. All cards are face down.</li>
<li>Tap two cards. If they match they stay open; if not, they flip back after a moment.</li>
<li>Tap another card while two wrong cards are showing to move on right away.</li>
<li>Find every pair to finish. Each two-card flip counts as one <b>try</b>.</li></ol>
<h2>Ranked game</h2>
<p>The <b>ranked game</b> has 20 cards. Fewer tries rank higher, and time breaks ties. The minimum is 10 tries. The server shuffles each game and reveals one card at a time, so nobody can peek. Play as often as you like; your best of the day counts. <b>Free play</b> keeps your best for 12, 16, 20 and 30 cards on this device.</p>
""",
    faq=[('Is this the Concentration card game?', 'Yes. Turning over two cards at a time to find pairs is also known as Concentration or Pairs. The card art is drawn for this site.'),
         ("How many times can I play?", "As many as you like. Only your best ranked result of the day is kept."),
         ("Are the pictures color-blind friendly?", "Each picture has its own shape as well as its own color.")],
)
MATCH["board"] = _rank_board(dict(rankh="오늘의 랭킹", loading="랭킹을 불러오는 중입니다", more="50위까지 보기", nickl="랭킹에 나오는 내 닉네임", nameph="2~10자", save="저장"), "mt") + _rec_board("내 기록", "랭킹 판은 적게 뒤집을수록, 같으면 빨리 끝낼수록 위입니다. 자유 플레이 기록은 이 기기에만 저장됩니다.")
EN_MATCH["board"] = _rank_board(dict(rankh="Today's ranking", loading="Loading the ranking", more="Show top 50", nickl="Your name on the ranking", nameph="2–10 characters", save="Save"), "mt") + _rec_board("My records", "Ranked by fewest tries, then time. Free play records stay on this device.")
MATCH["content"] += "<h2>올해 최고 기록</h2>" + _YR
EN_MATCH["content"] += "<h2>Yearly best</h2>" + _EN_YR
GAMES.append(MATCH)
EN_GAMES.append(EN_MATCH)

# ---- 단어 찾기: 오늘의 판(주제 하나, 모두 같은 판, 시간 랭킹) + 자유 플레이 ----
import json as _json
import wordsearch_words as _WW


def _ws_ui(t, data, sizes):
    return ('<p class="challenge" id="ws-vs" hidden></p>' + seg("ws-mode", [("daily", t["daily"]), ("free", t["free"])])
            + seg("ws-size", [(str(n), f"{n}×{n}") for n in sizes])
            + f'<p class="ws-theme" id="ws-theme"></p>'
            + f'<div class="g-top"><div><small>{t["time"]}</small><b id="ws-time">0:00</b></div><div class="r"><small>{t["found"]}</small><b id="ws-count">0</b></div></div>'
            '<div class="ws-main">'
            f'<div class="ws-wrap" id="ws-wrap"><div class="ws" id="ws" role="application" aria-label="{t["aria"]}"></div>'
            f'<div class="mk-cover ws-cover" id="ws-cover"><button type="button" class="btn" id="ws-start">{t["start"]}</button><p id="ws-cover-p"></p></div></div>'
            '<div class="ws-side"><p class="sr" id="ws-live" aria-live="polite"></p>'
            f'<ul class="ws-words" id="ws-words" aria-label="{t["list"]}"></ul>'
            f'<form class="ws-type" id="ws-type" hidden><label class="sr" for="ws-type-in">{t["type"]}</label><input id="ws-type-in" autocomplete="off" enterkeyhint="done" placeholder="{t["type"]}"><button class="btn ghost">{t["ok"]}</button></form>'
            f'<p class="nn-how">{t["how"]}</p>'
            f'<div class="g-tools"><button type="button" class="btn ghost" id="ws-new" hidden>{t["new"]}</button></div></div>'
            f'<div class="result g-win ws-res" id="ws-out" hidden><div class="k" id="ws-k"></div><div class="big" id="ws-big"></div><div class="sub" id="ws-sub"></div>'
            f'<div class="btns"><button type="button" class="btn" id="ws-again"></button><button type="button" class="btn ghost" id="ws-share">{t["share"]}</button><button type="button" class="btn ghost card-btn" id="ws-card">{t["card"]}</button></div></div></div>'
            f'<script type="application/json" id="ws-data">{_json.dumps(data, ensure_ascii=False, separators=(",", ":"))}</script>')


WORDS = dict(
    slug="words", path="/games/word-search/", alt="/en/word-search/", short="단어 찾기", icon="🔤", blurb="글자판에 숨은 주제 낱말 찾기",
    title="단어 찾기 – 매일 새 주제, 한글 낱말 찾기 퍼즐 (무료 온라인 게임)",
    h1="한글 단어 찾기",
    desc="글자판에 숨어 있는 주제 낱말을 가로·세로·대각선으로 끌어서 찾는 한글 단어 찾기 퍼즐입니다. 매일 자정 새 주제의 같은 판으로 시간을 겨루고, 자유 플레이는 6×6부터 10×10까지 끝없이 할 수 있습니다.",
    lead="글자판에 숨은 <b>오늘의 주제 낱말</b>을 찾아 끌어 보세요. 가로·세로·대각선으로 숨어 있습니다.",
    og_big="한글 단어 찾기", og_small="숨은 낱말 찾기 · 매일 새 주제",
    scripts=["words.js"], game=True,
    ui=_ws_ui(dict(daily="오늘의 판", free="자유 플레이", time="시간", found="찾은 낱말", aria="단어 찾기 글자판. 낱말의 첫 글자에서 마지막 글자까지 끌어 고릅니다",
                   start="시작하기", list="찾을 낱말", type="낱말을 적어 찾기", ok="찾기",
                   how="낱말의 첫 글자를 누른 채 마지막 글자까지 끄세요. 첫 글자와 끝 글자를 차례로 눌러도 됩니다. 거꾸로 끌어도 맞습니다.",
                   share="친구에게 도전장 보내기", card="이미지로 저장", new="새 판"), _WW.KO, (6, 8, 10)),
    content="""
<h2>이렇게 합니다</h2>
<ol><li><b>시작하기</b>를 누르면 오늘의 주제와 글자판, 찾을 낱말 목록이 나옵니다.</li>
<li>낱말의 첫 글자를 누른 채 마지막 글자까지 끌면 줄이 그어집니다. 첫 글자와 끝 글자를 차례로 눌러도 됩니다.</li>
<li>낱말은 <b>오른쪽, 아래, 오른쪽 아래, 오른쪽 위</b> 방향으로 숨어 있습니다. 거꾸로 끌어도 맞게 봅니다.</li>
<li>찾은 낱말은 색 띠로 남고 목록에서 지워집니다. 모두 찾으면 끝입니다.</li></ol>
<h2>잘 찾는 요령</h2>
<ul><li>목록에서 받침이 있거나 잘 안 쓰는 글자(예: 쥐, 꽹)가 든 낱말부터 찾으면 빠릅니다.</li>
<li>첫 글자를 하나 정해 판에서 그 글자를 모두 찾은 뒤, 둘레 여덟 칸에서 둘째 글자를 찾아보세요.</li>
<li>긴 낱말을 먼저 찾으면 남은 칸이 줄어 짧은 낱말이 잘 보입니다.</li></ul>
<h2>오늘의 판과 랭킹</h2>
<p><b>오늘의 판</b>은 한국 시간 자정마다 주제가 바뀌는 8×8 판으로, 하루 동안 누구에게나 같습니다. 낱말 8개를 다 찾으면 걸린 시간으로 오늘의 랭킹에 오릅니다. 
서버는 고른 자리가 정말 그 낱말인지, 시작한 뒤 실제로 흐른 시간보다 짧게 적지 않았는지 확인합니다. 낱말마다 판에 꼭 한 번만 나오도록 만듭니다.</p>
<p><b>자유 플레이</b>는 6×6, 8×8, 10×10 판을 고르면 주제와 판이 새로 나오고, 크기별 최고 기록이 이 기기에 저장됩니다. 자유 플레이에서는 낱말을 적어서 찾을 수도 있습니다.</p>
""",
    faq=[('낱말 찾기, 워드 서치와 같은 게임인가요?', '네, 글자판에서 숨은 낱말을 찾는 낱말 찾기(워드 서치) 퍼즐입니다. 매일 한 가지 주제의 한글 낱말이 나옵니다.'),
         ("주제는 어떤 것이 나오나요?", "과일, 채소, 동물, 바다, 날씨, 직업, 탈것, 한식, 운동, 악기, 색깔, 곤충, 꽃, 집 안, 학교, 우리나라 도시, 몸, 겨울, 카페, 마음 가운데 하나가 날마다 나옵니다."),
         ("낱말이 두 군데 보이면 어떻게 하나요?", "판을 만들 때 낱말마다 한 번만 나오게 확인하므로 그런 일은 없습니다."),
         ("휴대폰에서 끌기가 어려워요.", "첫 글자와 마지막 글자를 차례로 눌러도 됩니다. 자유 플레이에서는 낱말을 적어서 찾을 수도 있습니다.")],
)

EN_WORDS = dict(
    slug="en-words", path="/en/word-search/", alt="/games/word-search/", short="Word search", icon="🔤", blurb="Find hidden theme words",
    title="Daily Word Search – Free Online Word Find Puzzle",
    h1="Daily word search",
    desc="Find the hidden theme words in a letter grid by dragging across them, horizontally, vertically or diagonally. A new theme every day for a time ranking, plus endless free play boards.",
    lead="Find today's <b>theme words</b> hidden in the grid. Drag across each word.",
    og_big="Word search", og_small="Hidden theme words · new every day",
    scripts=["words.js"], game=True,
    ui=_ws_ui(dict(daily="Daily board", free="Free play", time="Time", found="Found", aria="Word search grid. Drag from the first to the last letter of a word",
                   start="Start", list="Words to find", type="Type a word to find it", ok="Find",
                   how="Press the first letter and drag to the last. You can also tap the first and last letters. Backwards works too.",
                   share="Challenge a friend", card="Save image", new="New board"), _WW.EN, (8, 10, 12)),
    content="""
<h2>How to play</h2>
<ol><li>Press <b>Start</b> to see today's theme, the grid and the word list.</li>
<li>Press the first letter of a word and drag to the last letter, or tap the first and then the last letter.</li>
<li>Words run <b>right, down, down-right or up-right</b>. Dragging backwards also counts.</li>
<li>Found words stay highlighted. Find them all to finish.</li></ol>
<h2>Daily board and ranking</h2>
<p>The <b>daily board</b> is a 10×10 grid with a new theme every midnight (Korea time), the same for everyone. Find all 8 words to be ranked by time. Each word appears exactly once. <b>Free play</b> offers 8×8, 10×10 and 12×12 boards, and you can type a word to find it.</p>
""",
    faq=[('Is this the same as a word find?', 'Yes. Word search is also called word find or word seek. Each daily board has one theme.'),
         ("Can a word appear twice?", "No. Every board is checked so each word appears exactly once."),
         ("Dragging is hard on my phone.", "Tap the first letter, then the last letter. In free play you can also type the word.")],
)
WORDS["board"] = _rank_board(dict(rankh="오늘의 판 랭킹", loading="랭킹을 불러오는 중입니다", more="50위까지 보기", nickl="랭킹에 나오는 내 닉네임", nameph="2~10자", save="저장"), "ws") + _rec_board("내 기록", "오늘의 판 낱말을 다 찾으면 걸린 시간으로 순위가 매겨집니다. 자유 플레이 기록은 이 기기에만 저장됩니다.")
EN_WORDS["board"] = _rank_board(dict(rankh="Today's board ranking", loading="Loading the ranking", more="Show top 50", nickl="Your name on the ranking", nameph="2–10 characters", save="Save"), "ws") + _rec_board("My records", "Find all of today's words to be ranked by time. Free play records stay on this device.")
WORDS["content"] += "<h2>올해 최고 기록</h2>" + _YR
EN_WORDS["content"] += "<h2>Yearly best</h2>" + _EN_YR
GAMES.append(WORDS)
EN_GAMES.append(EN_WORDS)

# ---- 오늘의 도전: 매일 새 판이 나오는 게임을 한곳에 모아, 오늘 몇 개 했는지 보여 줌 (홈·게임 모음·게임 화면) ----
# (페이지, 끝낸 날을 적는 이름 = site.js T.streak, 오늘의 판으로 바로 여는 주소)
DAILY_SET = [(MAKE10, "make10", MAKE10["path"]), (SUDOKU, "sudoku", SUDOKU["path"]), (SORT, "sort", SORT["path"] + "?m=daily"),
             (BLOCKS, "blocks", BLOCKS["path"] + "?m=daily"), (MERGE, "merge", MERGE["path"] + "?m=daily"),
             (NONO, "nono", NONO["path"] + "?m=daily"), (STROKE, "stroke", STROKE["path"] + "?m=daily"), (MATCH, "match", MATCH["path"] + "?m=daily"), (WORDS, "words-ko", WORDS["path"] + "?m=daily"), (TYPING, "typing", TYPING["path"] + "?m=daily"), (REACTION, "reaction", REACTION["path"])]
import dailyset
assert [k for _, k, _ in DAILY_SET] == dailyset.KEYS, "오늘의 도전 순서는 dailyset.KEYS와 같아야 서버가 같은 3개를 고름"
