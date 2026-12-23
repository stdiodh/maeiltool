"""도구 › 매일 쓰는 도구: 글자수 세기, 사다리타기, 랜덤 뽑기, 룰렛, QR 코드, 타이머, (승인 뒤 공개) 세계 시간. 문체: 합니다/입니다"""
from pages.ui import SHARE, SHARE_LATER, check, check_warn, date_field, num_field, opts, result, seg, stepper


COUNTER = dict(
    slug="counter", path="/tools/counter/", short="글자수 세기", blurb="자소서·SNS 글자수, 공백 제외·바이트",
    title="글자수 세기 – 자소서 글자수 공백 포함·제외, 바이트 계산",
    h1="글자수 세기",
    desc="자기소개서, 리포트, SNS 글의 글자수를 공백 포함·공백 제외로 세고 바이트, 단어, 줄 수까지 보여 줍니다. 목표 글자수 대비 남은 글자도 바로 확인합니다.",
    lead="글을 붙여 넣으면 <b>공백 포함·제외 글자수</b>와 바이트를 바로 셉니다. 글은 이 기기에만 임시로 저장됩니다.",
    og_big="글자수 세기", og_small="자소서 · 공백 포함/제외 · 바이트",
    scripts=["counter.js"],
    ui=('<div class="cbar"><div class="live" aria-live="polite"><span><b id="l-all">0</b>자 <span class="sub">· 공백 제외 <span id="l-ns">0</span>자</span></span><span id="left"></span></div>'
          '<div class="cacts"><button type="button" class="mini" id="copy">복사</button><button type="button" class="mini" id="clear">지우기</button></div>'
          '<div class="meter" id="meter" hidden><i></i></div></div>'
        + '<div class="field" style="margin-bottom:10px"><label for="txt" class="sr">글 입력</label><div class="inp"><textarea id="txt" class="doc" placeholder="여기에 글을 입력하거나 붙여 넣으세요"></textarea></div></div>'
        + '<div class="goal"><label for="lim">목표 글자수</label><div class="chips"><button class="chip" data-lim="500">500</button><button class="chip" data-lim="1000">1,000</button><button class="chip" data-lim="1500">1,500</button><button class="chip" data-lim="2000">2,000</button><button class="chip" data-lim="">없음</button></div>'
          '<div class="inp goal-in"><input id="lim" class="has-unit" inputmode="numeric" autocomplete="off" placeholder="직접"><span class="unit">자</span></div>'
          '<button type="button" class="mini" id="trim">공백 정리</button>'
          '<label class="lim-ns"><input type="checkbox" id="lim-ns"> 목표를 공백 제외로 세기 (일부 기업)</label></div>'
        + '<div class="stats" style="margin-top:16px"><div class="stat main"><small>공백 포함</small><b id="c-all">0</b></div><div class="stat"><small>공백 제외</small><b id="c-ns">0</b></div>'
          '<div class="stat"><small>단어</small><b id="c-w">0</b></div><div class="stat"><small>바이트 (한글 2)</small><b id="c-b2">0</b></div>'
          '<div class="stat"><small>바이트 (UTF-8)</small><b id="c-b3">0</b></div><div class="stat"><small>줄 / 문단</small><b id="c-l">0</b></div></div><p class="note" id="c-more" hidden></p>'),
    content="""
<h2>자소서 글자수는 무엇을 기준으로 셀까요?</h2>
<p>대부분의 채용 사이트와 기업은 <b>공백 포함</b> 글자수를 기준으로 제한합니다. 다만 일부 기업은 공백 제외나 바이트 기준을 쓰므로, 지원서 안내 문구를 꼭 확인하세요. 이 도구는 세 가지 기준을 모두 한 번에 보여 줍니다.</p>
<h2>바이트는 왜 두 가지인가요?</h2>
<ul>
<li><b>한글 2바이트</b>: 예전 한국어 인코딩(EUC-KR) 방식입니다. 한글·한자는 2바이트, 영문·숫자·공백은 1바이트, 줄바꿈은 2바이트로 셉니다. 일부 공공기관·채용 시스템과 문자메시지(SMS 90바이트) 제한이 이 방식입니다.</li>
<li><b>UTF-8</b>: 요즘 웹의 표준 방식으로 한글 1자가 3바이트입니다. 데이터베이스 입력 제한을 확인할 때 씁니다.</li>
</ul>
<h2>이런 기능이 있습니다</h2>
<ul>
<li><b>목표 글자수</b>를 정하면 남은 글자와 초과한 글자를 막대로 보여 줍니다.</li>
<li><b>공백 정리</b>는 연속된 공백과 세 줄 이상 빈 줄을 정리합니다. 다른 곳에서 복사해 온 글을 다듬을 때 편합니다.</li>
<li>쓰던 글은 이 기기의 브라우저에 자동 저장되어, 실수로 창을 닫아도 다시 열면 남아 있습니다. 서버로는 전송되지 않습니다.</li>
</ul>
<p class="note">이모지와 결합 문자(예: 👨‍👩‍👧)는 화면에 보이는 대로 1자로 셉니다. 사이트마다 이모지를 2자 이상으로 세는 경우가 있습니다.</p>
""",
    faq=[("공용 PC에서 써도 되나요?", "글이 그 PC의 브라우저에 남을 수 있습니다. 다 쓰고 나서 '지우기'를 눌러 주세요."),
         ("원고지 매수도 알 수 있나요?", "네. 글을 넣으면 통계 아래에 200자 원고지 기준 어림 매수가 나옵니다. 공백 포함 글자수를 200으로 나눈 값이라, 문단 들여쓰기와 줄바꿈 때문에 실제 원고지는 그보다 조금 더 많습니다."),
         ("발표 시간은 어떻게 어림하나요?", "소리 내어 읽기는 1분에 약 300자(공백 제외)로 어림합니다. 3분 발표라면 900자 안팎이 알맞고, 말하는 빠르기에 따라 달라집니다.")],
)

LADDER = dict(
    slug="ladder", path="/tools/ladder/", short="사다리타기", blurb="내기·순서 정하기 온라인 사다리",
    title="사다리타기 – 링크로 보내 같이 타는 온라인 사다리",
    h1="사다리타기",
    desc="참가자 이름과 결과를 넣고 온라인 사다리를 타 보세요. 링크를 보내면 받은 사람도 같은 사다리를 봅니다. 최대 8명, 이름을 누르면 선을 따라 한 칸씩 내려가 바닥에 닿는 순간 결과가 열립니다. 커피 내기, 순서 정하기, 당번 뽑기에 씁니다.",
    lead="이름과 결과를 넣고 <b>이름을 누르면</b> 사다리를 타고 내려가, 바닥에 닿는 순간 결과가 열립니다.",
    og_big="사다리타기", og_small="커피 내기 · 순서 정하기 · 최대 8명",
    scripts=["ladder.js"],
    ui=(stepper("cnt", "인원", 4)
        + '<div class="row2"><div><span class="lbl" style="font-weight:600;font-size:14.5px;color:var(--sub)">참가자</span><div class="names" id="names" data-label="참가자"></div></div>'
          '<div><span class="lbl" style="font-weight:600;font-size:14.5px;color:var(--sub)">결과</span><div class="names" id="results" data-label="결과"></div></div></div>'
        + '<div class="ladder-wrap"><div id="starts" style="position:relative;height:44px;margin:0 auto"></div><div id="ladder"></div><div id="ends" style="position:relative;height:36px;margin:0 auto"></div></div><p class="sr" id="lad-say" aria-live="polite"></p><p class="hint center" id="swipe" hidden>옆으로 밀면 나머지 줄이 보입니다</p>'
        + '<ul class="list" id="maps"></ul>'
        + '<div class="btns"><button class="btn" id="all">전체 결과</button><button class="btn ghost" id="again">사다리 새로 만들기</button></div>' + SHARE),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>인원을 정하고 참가자 이름과 결과(당첨, 꽝, 커피 쏘기 등)를 적습니다.</li>
<li>사다리 위의 <b>이름을 누르면</b> 그 사람의 말이 선을 따라 한 칸씩 내려갑니다. 바닥 결과는 <b>?</b>로 가려져 있다가 말이 닿는 순간 열립니다.</li>
<li>'전체 결과'를 누르면 남은 사람이 차례로 출발하고, '사다리 새로 만들기'로 다시 섞을 수 있습니다.</li>
<li>'이 사다리 보내기'로 단톡방에 링크를 보내면 받은 사람도 <b>같은 이름, 같은 가로줄</b>의 사다리를 직접 탑니다. 각자 타도 결과가 같습니다.</li>
</ol>
<h2>공정한가요?</h2>
<p>가로줄은 브라우저의 <b>암호학적 난수</b>(crypto.getRandomValues)로 매번 새로 만듭니다. 사다리 구조상 참가자와 결과는 항상 1:1로 연결되어, 두 사람이 같은 결과에 도착하는 일은 없습니다.</p>
<p>가로줄을 아무렇게나 놓는 사다리는 생각보다 공평하지 않습니다. 줄이 9단인 사다리에 가로줄을 무작위로 놓고 10만 번 돌려 보면, 8명일 때 1번 자리 사람이 1번 결과로 갈 확률은 약 29%, 8번 결과로 갈 확률은 약 0.3%였습니다. 말이 멀리 옮겨 가려면 가로줄을 많이 지나야 하기 때문입니다. 그래서 매일툴은 <b>결과 순서를 먼저 고르게 섞고</b>, 그 순서가 되도록 가로줄을 놓습니다. 같은 방식으로 20만 번 돌려 보면 8명일 때 누구든 어느 결과로 갈 확률이 12.3~12.7%로, 공평한 값 12.5%와 거의 같습니다.</p>
<div class="tscroll"><table>
<tr><th>인원</th><th>공평한 확률</th><th>무작위 가로줄 (10만 번)</th><th>매일툴 (20만 번)</th></tr>
<tr><td>4명</td><td>25%</td><td>20.1~29.3%</td><td>24.7~25.2%</td></tr>
<tr><td>6명</td><td>16.7%</td><td>3.9~28.9%</td><td>16.5~16.9%</td></tr>
<tr><td>8명</td><td>12.5%</td><td>0.3~29.0%</td><td>12.3~12.7%</td></tr>
</table></div>
<p>결과를 먼저 보고 사다리를 다시 만들면 공정하지 않으니, 모두가 화면을 볼 때 한 번에 타는 것을 권합니다.</p>
""",
    faq=[("링크를 받으면 무엇이 보이나요?", "보낸 사람이 만든 이름과 결과, 가로줄이 그대로 보이고 바닥 결과는 ?로 가려져 있습니다. 보낸 사람이 먼저 타 봤을 수도 있으니, 중요한 내기라면 링크를 보낸 뒤 다 같이 타기로 정하세요. 이름은 링크의 # 뒤에만 들어 있어 매일툴 서버로 전송되지 않지만, 링크를 가진 사람은 볼 수 있습니다."),
         ("8명보다 많으면요?", "사다리는 화면 너비 때문에 8명까지입니다. 인원이 많다면 <a href=\"/tools/random/\">랜덤 뽑기</a>로 당첨자를 뽑고, 교실 자리는 <a href=\"/tools/seat-shuffle/\">자리 바꾸기</a>로 정하세요."),
         ("결과를 숨겨 둘 수 있나요?", "사다리 바닥의 결과는 ? 로 가려져 있다가, 누군가의 말이 그 칸에 도착해야 열립니다. 결과 입력칸은 위에 보이니 모두 함께 정한 뒤 타세요."),
         ("결과가 미리 정해져 있나요?", "가로줄은 사다리를 만들 때 브라우저의 난수로 한 번 놓입니다. 그 뒤로는 누가 먼저 누르든 그려진 줄을 그대로 따라 내려가므로, 화면에 보이는 사다리가 곧 결과입니다. 다시 하려면 '사다리 새로 만들기'를 누르세요.")],
)

SEATS = dict(
    slug="seats", path="/tools/seat-shuffle/", short="자리 바꾸기", blurb="앞자리·떨어뜨리기 되는 자리 뽑기",
    title="자리 바꾸기 – 짝·앞자리 조건까지 되는 교실 자리 뽑기",
    h1="자리 바꾸기",
    desc="번호나 이름을 넣고 교실 자리를 무작위로 뽑습니다. 앞자리에 앉을 사람, 떨어뜨릴 사람, 지난번 짝 피하기를 지키고, 뽑은 자리표는 링크 하나로 반 단톡방에 보내거나 인쇄할 수 있습니다.",
    lead="인원만 정하면 바로 뽑습니다. <b>앞자리, 떨어뜨리기, 지난번 짝 피하기</b>도 지킵니다.",
    og_big="자리 바꾸기", og_small="교실 자리 뽑기 · 앞자리 · 짝 조건",
    scripts=["seats.js"],
    ui=('<div class="st-in">' + seg("by", [("num", "번호로"), ("name", "이름으로")])
        + '<div id="f-count">' + num_field("count", "인원", "명", "24", mode="numeric") + '</div>'
        + '<div id="f-names" hidden><div class="field"><label for="names">이름 (한 줄에 하나, 또는 쉼표로 구분)</label><div class="inp"><textarea id="names" style="min-height:140px" placeholder="예: 김민준, 이서연, 박도윤"></textarea></div></div></div>'
        + '<div class="row2">' + stepper("cols", "가로 칸 수", 6) + seg("pair", [("2", "둘씩"), ("1", "한 명씩")], "책상") + '</div><p class="hint" id="n-hint" aria-live="polite"></p>'
        + opts('<div class="field"><label for="front">앞 두 줄에 앉을 사람</label><div class="inp"><input id="front" placeholder="예: 3, 11" autocomplete="off"></div></div>'
               '<div class="field"><label for="apart">떨어뜨릴 사람 (한 줄에 한 묶음)</label><div class="inp"><textarea id="apart" style="min-height:84px" placeholder="예: 5, 12"></textarea></div><p class="hint">앞뒤·옆·대각선으로 붙지 않게 앉힙니다.</p></div>'
               '<div class="field">' + check("avoid", "지난번 짝 피하기") + '</div>', "앞자리 없음 · 떨어뜨리기 없음")
        + check_warn() + '<div class="btns"><button type="button" class="btn" id="go">자리 뽑기</button></div></div>'
        + '<div class="st-out" id="st-out" hidden><div class="st-scroll"><div class="st-room" id="st-room"><div class="st-desk">교탁</div><div class="st-board" id="st-board" role="group" aria-label="자리표"></div></div></div>'
          '<p class="hint center" id="st-rule"></p><p class="sr" id="st-say" aria-live="polite"></p>'
          '<div class="btns" id="st-tools" hidden><button type="button" class="btn ghost" id="st-flip"></button><button type="button" class="btn ghost" id="st-print">인쇄</button></div>'
        + SHARE_LATER.replace("결과 공유", "자리표 링크 보내기") + '<p class="hint center st-in">두 자리를 차례로 누르면 서로 바뀝니다.</p></div>'),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>번호로 뽑을지 이름으로 뽑을지 고르고 인원을 넣습니다. 명단은 이 기기에만 남아 다음 달에도 그대로 씁니다.</li>
<li>가로 칸 수와 책상(둘씩, 한 명씩)을 교실에 맞춥니다. 칸이 남으면 맨 뒷줄이 빈자리가 됩니다.</li>
<li>'자리 뽑기'를 누르면 뒷줄부터 한 자리씩 열립니다. 화면을 누르면 한꺼번에 봅니다.</li>
<li>손볼 곳이 있으면 두 자리를 차례로 눌러 바꾸고, 인쇄하거나 링크로 보냅니다.</li>
</ol>
<h2>조건은 이렇게 지킵니다</h2>
<ul>
<li><b>앞 두 줄에 앉을 사람</b>: 칠판이 잘 안 보이는 학생을 적으면 앞 두 줄 안에서 무작위로 앉힙니다. 늘 같은 자리에 고정하지 않습니다.</li>
<li><b>떨어뜨릴 사람</b>: 한 줄에 적은 사람끼리는 옆은 물론 앞뒤와 대각선으로도 붙지 않습니다. 세 명을 적으면 셋이 모두 떨어집니다.</li>
<li><b>지난번 짝 피하기</b>: 다른 날에 마지막으로 뽑은 자리표의 짝을 기억해 두었다가 피합니다. 같은 날 여러 번 다시 뽑아도 기준은 바뀌지 않습니다.</li>
</ul>
<p>인원과 칸 수 때문에 모두 지킬 수 없을 때는 가장 덜 어긋난 자리를 보여 주고, <b>누가 어긋났는지 이름으로 알려 줍니다</b>.</p>
<h2>조작이 아닌지 어떻게 아나요?</h2>
<p>자리는 브라우저의 암호학적 난수(crypto.getRandomValues)로 모두 섞은 뒤, 조건에 어긋난 곳이 있을 때만 다시 섞습니다. 조건이 없으면 누구나 어느 자리든 앉을 확률이 같습니다. 12명으로 6만 번 뽑아 보니 한 학생이 각 자리에 앉은 횟수가 4,922~5,215번으로, 고른 값 5,000번에 가까웠습니다.</p>
<p>자리표 아래에는 넣은 조건의 수와 직접 바꾼 적이 있는지가 늘 적히고, 링크를 받은 사람에게도 그대로 보입니다. 누구에게 건 조건인지는 보이지 않으니, 학생들에게는 어떤 조건을 넣었는지 먼저 말해 두는 편이 좋습니다.</p>
<h2>교실 크기별로 많이 쓰는 배치</h2>
<div class="tscroll"><table><tr><th>인원</th><th>가로 칸 수</th><th>줄 수</th><th>남는 자리</th></tr>
<tr><td>20명</td><td>4칸 (둘씩 2분단)</td><td>5줄</td><td>없음</td></tr>
<tr><td>24명</td><td>6칸 (둘씩 3분단)</td><td>4줄</td><td>없음</td></tr>
<tr><td>27명</td><td>6칸 (둘씩 3분단)</td><td>5줄</td><td>3자리</td></tr>
<tr><td>30명</td><td>6칸 (둘씩 3분단)</td><td>5줄</td><td>없음</td></tr></table></div>
<p class="note">마지막 확인: 2026년 12월 23일 · 최대 60명, 가로 10칸까지입니다.</p>
""",
    faq=[("학생 이름이 서버에 저장되나요?", "아니요. 명단과 자리표는 이 기기의 브라우저에만 남고, 서버로 보내지 않습니다. 링크로 보낼 때는 이름이 링크의 # 뒤에 들어가 매일툴 서버로 전송되지 않지만, 링크를 가진 사람은 볼 수 있습니다. 걱정된다면 '번호로' 뽑으세요."),
         ("교탁에서 본 모습으로 인쇄할 수 있나요?", "'교탁 쪽에서 보기'를 누르면 교탁이 아래로 오고 좌우도 함께 뒤집힙니다. 그 상태로 인쇄하면 교탁에 붙여 두고 보기 좋습니다."),
         ("전학 간 학생이 있어 가운데 자리를 비우고 싶어요.", "빈자리는 맨 뒷줄에 생깁니다. 자리를 뽑은 뒤 비울 자리와 빈자리를 차례로 누르면 서로 바뀝니다."),
         ("모둠이나 팀으로 나누려면요?", "<a href=\"/tools/random/\">랜덤 뽑기</a>의 '팀 나누기'에 이름을 넣고 팀 수를 정하면 됩니다.")],
)

RANDOM = dict(
    slug="random", path="/tools/random/", short="랜덤 뽑기", blurb="제비뽑기·추첨·번호 뽑기·팀 나누기",
    title="랜덤 뽑기 – 제비뽑기, 경품 추첨, 랜덤 숫자·로또 번호",
    h1="랜덤 뽑기",
    desc="이름이나 항목 목록에서 원하는 수만큼 무작위로 뽑거나, 숫자 범위에서 중복 없이 랜덤 숫자를 뽑습니다. 경품 추첨, 발표 순서, 로또 번호, 무작위 팀 나누기에 씁니다.",
    lead="목록이나 숫자 범위에서 <b>중복 없이 무작위로</b> 뽑습니다.",
    og_big="랜덤 뽑기", og_small="제비뽑기 · 추첨 · 랜덤 숫자",
    scripts=["random.js"],
    ui=(seg("mode", [("items", "항목에서"), ("num", "숫자에서"), ("team", "팀 나누기")])
        + '<div id="f-items"><div class="field"><label for="items">항목 (한 줄에 하나, 또는 쉼표로 구분)</label><div class="inp"><textarea id="items" style="min-height:140px">김민준\n이서연\n박도윤\n최하은\n정시우</textarea></div><div class="hint" id="ic" style="color:var(--sub)"></div></div></div>'
        + '<div id="f-num" hidden><div class="row2">' + num_field("lo", "최솟값", "", "1", mode="numeric") + num_field("hi", "최댓값", "", "45", mode="numeric") + '</div>'
          '<label style="display:flex;align-items:center;gap:8px;font-weight:600;color:var(--sub);margin-bottom:12px"><input type="checkbox" id="sort" checked style="width:20px;height:20px;accent-color:var(--pri)"> 작은 수부터 정렬</label>'
          '<div class="chips" style="margin-bottom:16px"><button class="chip" data-preset="num,1,45,6">로또 (1~45, 6개)</button><button class="chip" data-preset="num,1,6,1">주사위</button><button class="chip" data-preset="num,1,100,1">1~100</button></div></div>'
        + '<div id="f-cnt">' + stepper("cnt", "뽑을 개수", 1) + '</div>'
        + '<div id="f-team" hidden>' + stepper("teams", "팀 수", 2) + '</div>'
        + '<div class="btns"><button class="btn" id="go">뽑기</button></div><div id="res" aria-live="polite" style="min-height:64px;margin-top:12px"></div>' + SHARE_LATER),
    content="""
<h2>이렇게 씁니다</h2>
<ul>
<li><b>항목에서</b>: 이름이나 메뉴를 한 줄에 하나씩(또는 쉼표로) 적고, 뽑을 개수를 정한 뒤 '뽑기'를 누릅니다. 적은 목록은 이 기기에 남아 다음에도 그대로 씁니다.</li>
<li><b>숫자에서</b>: 최솟값과 최댓값 사이에서 중복 없이 뽑습니다. 로또 번호, 주사위, 좌석 번호 추첨에 씁니다.</li>
<li><b>팀 나누기</b>: 이름을 적고 팀 수를 정하면 모두를 무작위로 섞어 팀을 짭니다. 팀마다 인원 차이는 많아야 1명입니다. 10명을 2팀으로 나누면 5대5, 9명을 3팀으로 나누면 3명씩입니다.</li>
</ul>
<h2>공정한 추첨을 위해</h2>
<p>무작위 값은 브라우저의 <b>암호학적 난수</b>(crypto.getRandomValues)로 만들고, 치우침이 없도록 범위를 맞춘 뒤 섞습니다(Fisher–Yates). 모든 항목이 뽑힐 확률은 같습니다.</p>
<p>경품 추첨처럼 공정성이 중요하다면 화면을 공유한 상태에서 한 번만 뽑고, 결과 화면을 캡처해 두는 것을 권합니다.</p>
<p class="note">로또 번호 추천은 재미용입니다. 어떤 번호든 1등 확률은 약 814만분의 1로 같습니다.</p>
""",
    faq=[("같은 사람이 두 번 뽑히나요?", "아니요. 한 번 뽑을 때는 중복 없이 뽑습니다. 목록에 같은 이름을 두 번 적으면 그 이름이 뽑힐 확률이 두 배가 됩니다."),
         ("팀을 나눌 때 인원이 딱 나누어떨어지지 않으면요?", "남는 사람을 앞 팀부터 한 명씩 더 넣어, 팀끼리 인원 차이가 1명을 넘지 않게 합니다. 예를 들어 11명을 2팀으로 나누면 6명과 5명이 됩니다. 어느 팀이 한 명 더 많아질지도 무작위로 정합니다."),
         ("참가자가 수백 명이어도 되나요?", "네. 항목은 개수 제한이 없고, 숫자 범위는 10만 개까지 넣을 수 있습니다."),
         ("정말 공정하게 뽑나요?", "브라우저가 제공하는 암호학용 난수(crypto.getRandomValues)를 쓰고, 항목 수로 나눌 때 특정 항목이 조금이라도 더 잘 나오지 않도록 치우침을 걸러 냅니다. 뽑기는 이 기기 안에서만 이루어지고 명단은 서버로 보내지 않습니다.")],
)

ROULETTE = dict(
    slug="roulette", path="/tools/roulette/", short="룰렛 돌리기", blurb="점심 메뉴·벌칙·순서 정하는 돌림판",
    title="룰렛 돌리기 – 온라인 돌림판으로 점심 메뉴·벌칙 정하기",
    h1="룰렛 돌리기",
    desc="항목을 적고 돌리면 온라인 돌림판이 천천히 멈추며 하나를 고릅니다. 점심 메뉴, 벌칙, 발표 순서, 경품 추첨에 씁니다. 결과는 매번 브라우저의 암호학적 난수로 정합니다.",
    lead="항목을 적고 <b>돌리기</b>를 누르면 돌림판이 천천히 멈추며 하나를 고릅니다.",
    og_big="룰렛 돌리기", og_small="점심 메뉴 · 벌칙 · 순서 정하기",
    scripts=["roulette.js"],
    ui=('<div class="wheel-box"><div class="wheel-pin" aria-hidden="true"></div><svg id="wheel" viewBox="-110 -110 220 220" role="img" aria-label="돌림판"></svg></div>'
        '<p class="wheel-res" id="wres" aria-live="polite"></p>'
        '<div class="btns"><button class="btn" id="spin">돌리기</button></div>'
        '<div class="field" style="margin-top:14px"><label for="items">항목 (한 줄에 하나, 또는 쉼표로 구분 · 2~16개)</label>'
        '<div class="inp"><textarea id="items" style="min-height:120px" autocomplete="off">짜장면\n짬뽕\n김치찌개\n돈가스\n제육볶음\n국밥</textarea></div>'
        '<div class="hint" id="ic"></div>'
        '<div class="chips" style="margin-top:8px"><button class="chip" data-set="lunch">점심 메뉴</button><button class="chip" data-set="yn">예 / 아니오</button>'
        '<button class="chip" data-set="num">1~6 번호</button><button class="chip" data-set="fine">벌칙</button></div></div>'
        '<label class="check"><input type="checkbox" id="drop"> 뽑힌 항목은 다음 판에서 빼기</label>'
        '<ul class="list" id="hist" aria-label="이번에 나온 결과"></ul>'
        + SHARE_LATER),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>항목 칸에 고를 것들을 한 줄에 하나씩 적습니다. 쉼표로 나눠 적어도 됩니다. 아래 버튼으로 점심 메뉴, 예·아니오, 번호, 벌칙 목록을 바로 채울 수도 있습니다.</li>
<li><b>돌리기</b>를 누르면 돌림판이 빠르게 돌다가 점점 느려지며 멈춥니다. 위쪽 화살표가 가리키는 칸이 결과입니다.</li>
<li>'뽑힌 항목은 다음 판에서 빼기'를 켜면 한 번 나온 것은 다음 판에서 빠집니다. 발표 순서나 경품 여러 개를 정할 때 편합니다.</li>
</ol>
<h2>공정한가요?</h2>
<p>멈출 칸은 돌리기 시작할 때 브라우저의 <b>암호학적 난수</b>(crypto.getRandomValues)로 먼저 정하고, 돌림판은 그 칸에 멈추도록 움직일 뿐입니다. 칸마다 뽑힐 확률은 똑같이 '1 ÷ 항목 수'이며, 칸의 순서나 이전 결과는 다음 결과에 영향을 주지 않습니다.</p>
<p>적어 둔 항목은 다음에 다시 쓰기 편하도록 이 기기의 브라우저에만 저장되고, 서버로 보내지 않습니다.</p>
<h2>사다리타기, 랜덤 뽑기와는 무엇이 다른가요?</h2>
<ul>
<li><b>룰렛</b>: 여럿 중 <b>하나</b>를 모두가 함께 지켜보며 고를 때 좋습니다. 점심 메뉴처럼 한 번에 정할 때 씁니다.</li>
<li><b><a href="/tools/ladder/">사다리타기</a></b>: 사람과 결과를 <b>1:1로 짝지을</b> 때 씁니다. 누가 커피를 살지, 누가 어떤 역할을 맡을지 정할 때 좋습니다.</li>
<li><b><a href="/tools/random/">랜덤 뽑기</a></b>: 항목이 많거나 <b>여러 개를 한 번에</b> 뽑을 때, 또는 숫자 범위에서 뽑을 때 씁니다.</li>
</ul>
""",
    faq=[("항목은 몇 개까지 넣을 수 있나요?", "2개부터 16개까지 돌림판에 올릴 수 있습니다. 16개가 넘으면 칸이 너무 좁아 글씨를 읽기 어려워서, 그때는 <a href=\"/tools/random/\">랜덤 뽑기</a>를 쓰세요."),
         ("같은 항목을 두 번 적으면 어떻게 되나요?", "두 칸이 되어 그만큼 뽑힐 확률이 두 배가 됩니다. 일부러 확률을 높이고 싶을 때 쓸 수 있습니다."),
         ("멈추기 전에 결과를 알 수 있나요?", "화면에는 멈출 때까지 나타나지 않습니다. 돌림판이 다 멈춰야 결과가 보이고, 화면 읽기 프로그램에도 그때 알려 줍니다.")],
)

QR = dict(
    slug="qr", path="/tools/qr/", short="QR 코드 만들기", blurb="링크·글·와이파이 QR 무료 생성",
    title="QR 코드 만들기 – 링크·와이파이 QR, 기한 없이 무료",
    h1="QR 코드 만들기",
    desc="웹사이트 주소, 글, 와이파이 정보를 QR 코드로 바로 만들고 PNG로 저장합니다. 무료이고 만료 기한이 없으며, 입력한 내용은 서버로 보내지 않습니다.",
    lead="링크나 와이파이 정보를 넣으면 <b>QR 코드가 바로</b> 만들어집니다. 만료 기한이 없습니다.",
    og_big="QR 코드 만들기", og_small="링크 · 와이파이 · 기한 없는 무료 QR",
    scripts=["vendor/qrcode.js", "qr.js"],
    ui=(seg("qkind", [("url", "링크"), ("text", "글"), ("wifi", "와이파이")])
        + '<div class="field" id="f-text"><label for="qtxt" id="qtxt-lbl">주소 (URL)</label><div class="inp"><input id="qtxt" autocomplete="off" autocapitalize="off" spellcheck="false" style="font-size:17px" value=""></div></div>'
        + '<div id="f-wifi" hidden><div class="field"><label for="ssid">와이파이 이름 (SSID)</label><div class="inp"><input id="ssid" autocomplete="off" autocapitalize="off" style="font-size:17px"></div></div>'
          '<div class="field"><label for="wpw">비밀번호 (없으면 비워 두세요)</label><div class="inp"><input id="wpw" autocomplete="off" autocapitalize="off" spellcheck="false" style="font-size:17px"></div></div></div>'
        + '<div class="qr-box"><canvas id="qcv" aria-label="QR 코드"></canvas><span id="qempty">QR 코드가 여기에 나타납니다</span></div><p class="note center" id="qmsg"></p>'
        + '<div class="field" style="margin-top:12px"><label for="qsize">저장 크기</label><div class="inp"><select id="qsize"><option value="300">작게 (약 300px)</option><option value="600" selected>보통 (약 600px)</option><option value="1200">인쇄용 (약 1200px)</option></select></div></div>'
        + '<div class="btns"><button class="btn" id="qsave">PNG 저장</button><button class="btn ghost" id="qsvg" type="button">SVG 저장 (인쇄용)</button></div>'),
    content="""
<h2>이렇게 씁니다</h2>
<ol><li>링크, 글, 와이파이 중 하나를 고르고 내용을 입력합니다. 입력하는 동안 QR 코드가 바로 바뀝니다.</li>
<li>휴대폰 카메라로 화면의 QR을 비춰 제대로 열리는지 확인합니다.</li>
<li>'PNG 저장'을 눌러 이미지로 받습니다. 인쇄물에는 '인쇄용' 크기를 고르세요.</li></ol>
<h2>만료되지 않는 QR</h2>
<p>일부 QR 사이트는 단축 주소를 거치게 만들어, 무료 기간이 끝나면 QR이 작동하지 않습니다. 매일툴의 QR은 <b>입력한 내용을 그대로</b> 담은 정적 QR이라 기한이 없고, 매일툴이 없어져도 계속 작동합니다. 대신 만든 뒤에는 내용을 바꿀 수 없습니다.</p>
<h2>와이파이 QR</h2>
<p>카페·매장·집들이에서 손님이 카메라로 비추기만 하면 비밀번호 입력 없이 와이파이에 연결됩니다. 아이폰과 안드로이드 기본 카메라 모두 지원합니다. 입력한 비밀번호는 이 기기 안에서만 QR로 바뀌고 서버로 보내지 않습니다.</p>
<h2>잘 읽히는 QR을 위해</h2>
<ul><li>인쇄할 때는 한 변이 최소 2cm 이상이 되게 하세요.</li>
<li>QR 주변의 흰 여백을 자르지 마세요. 카메라가 경계를 찾는 데 필요합니다.</li>
<li>내용이 길수록 점이 촘촘해집니다. 긴 주소는 짧게 줄이면 더 잘 읽힙니다.</li></ul>
""",
    faq=[("상업적으로 써도 되나요?", "네. 만든 QR 코드는 자유롭게 쓸 수 있습니다. QR 코드는 덴소웨이브의 등록상표이지만 코드 자체는 누구나 쓸 수 있도록 공개되어 있습니다."),
         ("로고를 넣을 수 있나요?", "지금은 지원하지 않습니다. 로고를 가운데 덮으면 인식률이 떨어질 수 있습니다.")],
)

TIMER = dict(
    slug="timer", path="/tools/timer/", short="타이머·스톱워치", blurb="라면 3분, 공부 25분, 랩 기록",
    title="온라인 타이머 – 라면 타이머, 뽀모도로 25분, 스톱워치",
    h1="타이머 · 스톱워치",
    desc="큰 숫자로 보이는 온라인 타이머와 스톱워치입니다. 1분·3분·5분·25분 버튼 한 번으로 시작하고, 시간이 끝나면 소리와 진동으로 알려 줍니다.",
    lead="버튼 한 번으로 시작합니다. 시간이 끝나면 <b>소리와 진동</b>으로 알려 줍니다.",
    og_big="타이머 · 스톱워치", og_small="라면 3분 · 뽀모도로 25분 · 랩 기록",
    scripts=["timer.js"],
    ui=(seg("tmode", [("tm", "타이머"), ("pm", "뽀모도로"), ("sw", "스톱워치")])
        + '<p class="pomo" id="pomo" hidden></p><div class="big-time" id="disp" aria-live="off">00:00</div>'
        + '<div class="chips" id="presets" style="justify-content:center"><button class="chip" data-min="1">1분</button><button class="chip" data-min="3">3분 🍜</button><button class="chip" data-min="5">5분</button><button class="chip" data-min="10">10분</button><button class="chip" data-min="25">25분 📚</button><button class="chip" data-min="60">60분</button></div>'
        + '<div class="row2" id="f-set" style="margin-top:16px"><div class="field"><label for="mm">분</label><div class="inp"><input id="mm" inputmode="numeric" value="3"></div></div><div class="field"><label for="ss">초</label><div class="inp"><input id="ss" inputmode="numeric" value="0"></div></div></div>'
        + '<div class="btns"><button class="btn" id="start">시작</button><button class="btn ghost" id="lap" hidden>랩</button><button class="btn ghost" id="reset">초기화</button></div>'
        + '<ul class="list" id="laps"></ul>'),
    content="""
<h2>이렇게 씁니다</h2>
<ul><li><b>타이머</b>: 1·3·5·10·25·60분 버튼을 누르면 바로 시작합니다. 원하는 시간은 분·초를 직접 넣고 '시작'을 누르세요.</li>
<li><b>스톱워치</b>: '시작'을 누르고, 구간 기록이 필요하면 '랩'을 누릅니다.</li>
<li><b>뽀모도로</b>: '시작'을 누르면 25분 집중 뒤 5분 휴식이 저절로 이어집니다. 집중 4번째 뒤에는 15분 쉽니다.</li>
<li>컴퓨터에서는 <b>스페이스바</b>로 시작·일시정지할 수 있습니다.</li></ul>
<h2>다른 탭을 봐도 정확한가요?</h2>
<p>시간은 매 순간 시작 시각과의 차이로 다시 계산하므로, 다른 탭을 보다가 돌아와도 밀리지 않습니다. 남은 시간은 브라우저 탭 제목에도 표시됩니다. 지원하는 휴대폰에서는 타이머가 도는 동안 화면이 꺼지지 않게 합니다.</p>
<h2>알림이 안 울릴 때</h2>
<ul><li>휴대폰이 무음 모드이면 소리가 나지 않을 수 있습니다. 진동은 안드로이드에서만 지원합니다.</li>
<li>화면을 끄거나 브라우저를 완전히 닫으면 알림이 울리지 않습니다. 이 페이지를 열어 둔 채로 쓰세요.</li></ul>
<h2>뽀모도로 공부법</h2>
<p>25분 집중하고 5분 쉬는 것을 한 세트로, 네 세트마다 15~30분 길게 쉬는 시간 관리법입니다. '25분' 버튼으로 집중을 시작하고, 끝나면 '5분'으로 쉬는 시간을 재 보세요.</p>
""",
    faq=[("라면은 몇 분 끓여야 하나요?", "대부분 봉지에 4분 30초 안팎이 적혀 있습니다. 꼬들한 면을 좋아하면 30초~1분 짧게 끓여 보세요. 컵라면은 보통 3~4분입니다."),
         ("앱을 깔지 않아도 되나요?", "네. 이 페이지를 즐겨찾기나 홈 화면에 추가해 두면 앱처럼 바로 열 수 있습니다.")],
)

DEADLINE = dict(
    slug="deadline", path="/tools/deadline/", short="마감 플래너", blurb="과제·시험, 하루에 할 분량 나누기",
    title="마감 플래너 – 과제 글자수·시험 범위를 하루 분량으로 나누기",
    h1="마감 플래너",
    desc="과제 마감일이나 시험일과 전체 분량을 넣으면 오늘부터 하루에 몇 자, 몇 쪽씩 하면 되는지 나눠 주고, 날마다 한 만큼을 기록해 진행률을 보여 줍니다.",
    lead="마감일과 분량만 넣으면 <b>오늘 할 만큼</b>을 알려 줍니다. 쓴 글을 붙여 넣으면 글자수도 바로 셉니다.",
    og_big="마감 플래너", og_small="과제 글자수 · 시험 범위 · 하루 분량",
    scripts=["deadline.js"],
    ui=(seg("mode", [("write", "글쓰기 과제"), ("study", "시험 공부")])
        + date_field("due", "마감일")
        + '<div id="w-box"><div class="row2">' + num_field("goal", "목표 글자수", "자", "3000", mode="numeric") + num_field("wdone", "지금까지 쓴 글자수", "자", "0", mode="numeric") + '</div>'
        + '<details class="opts"><summary><b>쓴 글 붙여 넣어 세기</b><span>글은 저장하지 않고 글자수만 씁니다</span></summary><div class="opts-in">'
          '<div class="field"><label for="txt" class="sr">쓴 글</label><div class="inp"><textarea id="txt" style="min-height:120px" placeholder="지금까지 쓴 글을 붙여 넣으세요"></textarea></div><div class="hint" id="tc"></div></div></div></details></div>'
        + '<div id="s-box" hidden><div class="row2">' + num_field("total", "시험 범위", "쪽", "200", mode="numeric") + num_field("sdone", "지금까지 본 쪽", "쪽", "0", mode="numeric") + '</div></div>'
        + check_warn()
        + opts('<div class="row2">' + num_field("hours", "하루에 쓸 수 있는 시간", "시간", "2")
               + '<div class="field"><label for="rev" id="rev-lbl">마지막에 남겨 둘 퇴고 날</label><div class="inp"><input id="rev" class="has-unit" type="text" inputmode="numeric" autocomplete="off" value="1"><span class="unit">일</span></div></div></div>',
               "하루 2시간 · 마지막 1일은 퇴고")
        + result("마감까지")
        + '<div class="btns" id="focus-box" hidden><a class="btn" href="/tools/timer/?m=pm">25분 집중 시작</a><a class="btn ghost" href="/tools/counter/">글자수 자세히 세기</a></div>'
        + '<section id="log" hidden aria-labelledby="log-h"><h2 id="log-h">날마다 한 만큼</h2><div class="lines" id="loglines"></div>'
          '<p class="hint">이 기기에만 저장됩니다. 내일 다시 열어 진행한 만큼을 넣으면 늘어난 양이 보입니다. <button type="button" class="linkbtn" id="logclr">기록 지우기</button></p></section>'),
    content="""
<h2>이렇게 나눕니다</h2>
<ul>
<li><b>남은 날</b>: 오늘부터 마감일 전날까지를 셉니다. 마감 당일이면 오늘 하루만 남은 것으로 봅니다.</li>
<li><b>퇴고·복습 날</b>: 마지막 며칠은 새로 쓰거나 새 범위를 보지 않고 다듬는 데 쓰도록 빼 둡니다. 기본 1일이며 '조건 바꾸기'에서 바꿉니다.</li>
<li><b>하루 분량</b>: 남은 분량을 일하는 날 수로 나누고 올림합니다. 3,000자 과제를 14일 앞두고 1,200자를 썼다면, 남은 1,800자를 13일로 나눠 하루 139자입니다.</li>
<li><b>집중 횟수</b>: 하루에 쓸 수 있는 시간을 25분 집중 + 5분 휴식(30분) 한 묶음으로 나눈 횟수입니다. '25분 집중 시작'을 누르면 뽀모도로 타이머가 바로 열립니다.</li>
</ul>
<h2>글자수는 어떻게 세나요?</h2>
<p>붙여 넣은 글을 <a href="/tools/counter/">글자수 세기</a>와 같은 방식으로 셉니다. 공백과 줄바꿈을 포함한 글자수를 기준으로 하고, 공백 제외 글자수도 함께 보여 줍니다. 자기소개서처럼 공백 제외 기준이라면 그 숫자를 직접 넣으세요. 붙여 넣은 글은 어디에도 저장하지 않습니다.</p>
<h2>날마다 기록하면 좋은 점</h2>
<p>값을 넣은 날마다 그날까지 한 양을 이 기기에 남깁니다(최근 30일). 다음 날 다시 열면 어제보다 얼마나 늘었는지가 보여, 밀린 날을 빨리 알아챌 수 있습니다. 하루 분량도 남은 양에 맞춰 날마다 다시 계산됩니다. 기록은 서버로 보내지 않으며 '기록 지우기'로 언제든 지울 수 있습니다.</p>
<h2>마감을 지키는 작은 요령</h2>
<ul>
<li>첫날에는 완성도보다 분량을 채우는 데 집중하세요. 고치는 일은 퇴고 날에 몰아 하는 편이 빠릅니다.</li>
<li>시험 공부는 범위를 다 본 뒤 하루 이상 복습 날을 남기면, 앞부분을 잊어버린 채 시험을 보는 일을 줄일 수 있습니다.</li>
<li>하루 분량이 갑자기 늘었다면 계획보다 밀린 것입니다. 남은 날에 맞춰 집중 시간을 늘리거나 목표를 조정하세요.</li>
</ul>
""",
    faq=[("공백 제외 글자수로 계산하고 싶어요.", "붙여 넣은 뒤 아래에 보이는 '공백 제외' 숫자를 '지금까지 쓴 글자수' 칸에 넣고, 목표도 공백 제외 기준으로 넣으면 됩니다."),
         ("과제가 여러 개면요?", "지금은 한 번에 하나를 기록합니다. 글쓰기 과제와 시험 공부는 기록을 따로 남기므로 하나씩은 함께 쓸 수 있습니다."),
         ("다른 기기에서도 기록이 보이나요?", "아니요. 기록은 지금 쓰는 브라우저에만 남습니다. 대신 결과를 공유하면 주소에 마감일과 분량이 담겨 다른 기기에서 같은 계산을 다시 볼 수 있습니다.")],
)

WORLDTIME = dict(
    slug="worldtime", path="/tools/world-time/", short="세계 시간", blurb="서울 몇 시가 뉴욕·런던 몇 시",
    title="세계 시간 변환 – 서울 시각을 뉴욕·런던·도쿄 시간으로",
    h1="세계 시간 변환",
    desc="서울 오후 3시가 뉴욕, 런던, 파리, 도쿄, 시드니에서는 몇 시인지 한 번에 보여 줍니다. 서머타임도 날짜에 맞춰 반영해 회의·통화 시간을 정하기 좋습니다.",
    lead="도시와 시각을 고르면 <b>세계 주요 도시의 시각</b>이 한 번에 나옵니다. 서머타임도 반영합니다.",
    og_big="세계 시간 변환", og_small="서울 · 뉴욕 · 런던 · 도쿄 · 서머타임 반영",
    scripts=["worldtime.js"],
    ui=('<div class="field"><label for="wfrom">기준 도시</label><div class="inp"><select id="wfrom"></select></div></div>'
        + '<div class="row2"><div class="field"><label for="wdate">날짜</label><div class="inp"><input type="date" id="wdate" min="1970-01-01" max="2100-12-31"></div></div>'
          '<div class="field"><label for="wtime">시각</label><div class="inp"><input type="time" id="wtime"></div></div></div>'
        + '<div class="btns" style="margin-top:0"><button type="button" class="btn ghost" id="wnow">지금 시각으로</button></div>'
        + '<ul class="wlist" id="wlist" aria-live="polite"></ul>'),
    content="""
<h2>이렇게 씁니다</h2>
<p>기준 도시와 날짜·시각을 고르면 다른 도시의 시각이 아래에 나옵니다. '다음 날', '전날' 표시로 날짜가 바뀌는지도 바로 알 수 있고, 밤 10시부터 아침 7시 사이는 '밤'으로 표시해 연락하기 어려운 시간을 피할 수 있습니다.</p>
<h2>서머타임이란?</h2>
<p>미국·유럽 등은 여름에 시계를 1시간 앞당깁니다. 미국은 3월 둘째 일요일부터 11월 첫째 일요일까지, 유럽은 3월 마지막 일요일부터 10월 마지막 일요일까지입니다. 그래서 서울과 뉴욕의 시차는 여름에는 13시간, 겨울에는 14시간입니다. 이 도구는 고른 날짜의 서머타임 여부를 반영합니다.</p>
<h2>서울 기준 시차 (겨울)</h2>
<div class="tscroll"><table><tr><th>도시</th><th>시차</th></tr>
<tr><td>도쿄</td><td>같은 시각</td></tr><tr><td>베이징·홍콩·싱가포르</td><td>−1시간</td></tr>
<tr><td>런던</td><td>−9시간</td></tr><tr><td>뉴욕</td><td>−14시간</td></tr>
<tr><td>로스앤젤레스</td><td>−17시간</td></tr><tr><td>시드니</td><td>+2시간 (호주 여름 기준)</td></tr>
</table></div>
""",
    faq=[("시간대 정보는 어디서 가져오나요?", "기기 브라우저에 들어 있는 세계 시간대 정보(IANA)를 씁니다. 인터넷 연결 없이도 계산되며, 각 나라의 서머타임 규칙이 반영되어 있습니다."),
         ("고른 기준 도시는 기억되나요?", "네. 마지막에 고른 기준 도시는 이 기기에 저장되어 다음에 열면 그대로 나옵니다.")],
)
