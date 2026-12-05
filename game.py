"""힐링 미니게임 (10 만들기 등). 문체: 합니다/입니다 (DESIGN.md)"""
from content import seg


def _ui(t):
    return (seg("mk-mode", [("daily", t["daily"]), ("practice", t["practice"])])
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
            f'<section class="mk-rank" id="mk-rank" aria-labelledby="mk-rank-h" hidden><div class="mk-rank-head"><h2 id="mk-rank-h"></h2><small id="mk-rank-n"></small></div>'
            '<ol id="mk-rank-list"></ol>'
            f'<p class="mk-rank-me"><span id="mk-rank-me"></span> <button type="button" class="linkbtn" id="mk-rename">{t["rename"]}</button></p>'
            f'<button type="button" class="btn ghost" id="mk-rank-more" hidden>{t["more"]}</button></section>'
            f'<div class="btns"><button type="button" class="btn ghost" id="share" hidden>{t["share"]}</button></div>'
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
                daily="오늘의 판 (랭킹)", practice="연습", nameq="랭킹에 올릴 이름 (한 번만 정하면 됩니다)", nameph="2~10자", namego="랭킹에 올리기",
                nameskip="올리지 않기", rename="이름 바꾸기", more="50위까지 보기", hint="힌트 3", quit="그만하기", share="친구에게 점수 보내기")),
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
<p>처음 하면 40~60점, 익숙해지면 80점을 넘깁니다. 96칸을 모두 지우면 시간이 남아도 그 자리에서 끝납니다. 숫자는 매 판 새로 섞이고, 전체 합이 10의 배수가 되도록 만들어서 운이 좋으면 모두 지울 수도 있습니다. 더 만들 수 있는 10이 하나도 없으면 시간이 남아도 게임이 끝납니다.</p>
<h2>머리 식히기에 좋은 이유</h2>
<p>짧은 덧셈을 빠르게 반복하는 게임이라 쉬는 시간이나 출퇴근길에 2분만 집중하기 좋습니다. 아이와 함께 하면 10 가르기·모으기 연습도 됩니다.</p>
""",
    faq=[("기록은 어디에 저장되나요?", "최고 점수는 이 기기의 브라우저에만 저장됩니다. 서버로 보내지 않으며, 브라우저 데이터를 지우면 함께 지워집니다."),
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
                nameskip="Don't submit", rename="Change name", more="Show top 50", hint="Hint 3", quit="Stop", share="Challenge a friend")),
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
<p>Most people score 40 to 60 on their first try and pass 80 with practice. The total of every board is a multiple of 10, so a lucky board can be cleared completely. The game also ends early when no box adds up to 10.</p>
""",
    faq=[("Where is my best score saved?", "Only in this browser on this device. Nothing is sent to a server."),
         ("Does the clock run if I switch tabs?", "No. The timer pauses while the page is hidden and continues when you come back."),
         ("Can a box include empty spaces?", "Yes. Empty spaces count as zero, so you can use them to reach numbers further away.")],
)

GAME_NEXT = {"make10": ["reaction", "typing", "roulette"]}
EN_GAME_NEXT = {"en-make10": ["en-reaction", "en-typing", "en-roulette"]}

GAMES = [MAKE10]
EN_GAMES = [EN_MAKE10]
