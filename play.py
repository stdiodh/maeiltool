"""기록 깨기·만들기 도구 (반응속도, 타자 연습, 밈 만들기). 문체: 합니다/입니다 (DESIGN.md)"""
from content import seg

REACTION = dict(
    slug="reaction", path="/tools/reaction/", short="반응속도 테스트", icon="⚡", blurb="화면이 바뀌는 순간 터치, 내 기록은?",
    title="반응속도 테스트 – 초록색이 되면 눌러 ms로 재기",
    h1="반응속도 테스트",
    desc="화면이 초록색으로 바뀌는 순간 누르면 반응 속도를 1/1000초(ms) 단위로 잽니다. 5번 평균과 최고 기록을 저장하고, 친구에게 기록을 보내 대결할 수 있습니다.",
    lead="초록색이 되는 순간 누르세요. <b>5번 평균</b>으로 내 반응 속도를 잽니다.",
    og_big="반응속도 테스트", og_small="초록색이 되면 터치 · 5번 평균 · 친구와 대결",
    scripts=["reaction.js"],
    ui=('<p class="challenge" id="vs" hidden></p>'
        '<button type="button" class="rx" id="pad" data-s="idle"><b id="rx-t">눌러서 시작</b><span id="rx-s">초록색으로 바뀌면 최대한 빨리 누르세요</span></button>'
        '<ol class="dots" id="dots" aria-label="진행"><li></li><li></li><li></li><li></li><li></li></ol>'
        '<div class="result" id="out" hidden><div class="k" id="k">5번 평균</div><div class="big" id="big"></div>'
        '<div class="sub" id="sub"></div><div class="lines" id="lines"></div></div>'
        '<div class="btns"><button class="btn" id="again" hidden>다시 하기</button><button class="btn ghost" id="share" hidden>친구에게 도전장 보내기</button><button type="button" class="btn ghost card-btn" id="card">이미지로 저장</button></div>'
        '<p class="note center" id="best"></p>'),
    content="""
<h2>이렇게 합니다</h2>
<ol><li>회색 판을 누르면 시작합니다. 판이 <b>짙은 남색</b>으로 바뀌면 기다리세요.</li>
<li>1~4초 뒤 판이 <b>초록색</b>으로 바뀌면 최대한 빨리 누릅니다. 컴퓨터에서는 스페이스바도 됩니다.</li>
<li>5번을 재면 평균과 가장 빠른 기록을 보여 줍니다. 초록색이 되기 전에 누르면 그 판은 다시 합니다.</li></ol>
<h2>몇 ms면 빠른 건가요?</h2>
<p>눈으로 본 신호에 손가락으로 반응하는 데 보통 사람은 0.2~0.3초(200~300ms) 정도 걸립니다. 화면과 터치에도 지연이 있어서, 같은 사람도 기기에 따라 20~50ms 차이가 납니다. 아래 등급은 재미로 보는 참고값입니다.</p>
<ul><li><b>200ms 미만</b>: 번개 – 게이머나 운동선수급 반응입니다.</li>
<li><b>200~250ms</b>: 아주 빠름</li>
<li><b>250~300ms</b>: 빠름 – 많은 사람이 이 구간입니다.</li>
<li><b>300~350ms</b>: 보통</li>
<li><b>350ms 이상</b>: 느긋함 – 피곤하거나 집중이 흐트러졌을 때 흔히 나옵니다.</li></ul>
<h2>기록을 줄이는 방법</h2>
<ul><li>손가락을 화면 바로 위에 띄워 두고, 판 한가운데만 바라봅니다.</li>
<li>휴대폰보다 반응이 빠른 컴퓨터 키보드(스페이스바)로 재면 기록이 조금 좋아집니다.</li>
<li>잠이 부족하거나 술을 마시면 반응 속도가 눈에 띄게 느려집니다. 운전 전 컨디션을 가늠하는 데도 참고할 수 있습니다.</li></ul>
<h2>친구와 대결하기</h2>
<p>'친구에게 도전장 보내기'를 누르면 내 평균 기록이 담긴 링크가 만들어집니다. 친구가 링크를 열면 내 기록이 화면 위에 보이고, 친구가 기록을 깼는지 바로 알 수 있습니다. 링크 속 기록에는 사이트의 확인 서명이 붙어 있어서, 주소의 숫자를 고쳐 쓰면 기록이 표시되지 않습니다.</p>
""",
    faq=[("기록은 어디에 저장되나요?", "최고 기록은 이 기기의 브라우저에만 저장됩니다. 서버로 보내지 않으며, 브라우저 데이터를 지우면 함께 지워집니다."),
         ("휴대폰마다 기록이 다른 이유는?", "화면 새로 고침 속도(60Hz, 120Hz)와 터치 인식 지연이 기기마다 다르기 때문입니다. 친구와 비교할 때는 같은 기기로 재는 것이 가장 공정합니다."),
         ("너무 일찍 누르면 어떻게 되나요?", "'너무 빨랐습니다'가 뜨고 그 판은 기록하지 않습니다. 다시 눌러 같은 판을 이어서 하면 됩니다.")],
)

TYPING = dict(
    slug="typing", path="/tools/typing/", short="타자 연습", icon="⌨️", blurb="한글·영문 타수와 정확도 측정",
    title="타자 연습 – 한글·영문 타수와 정확도 측정",
    h1="타자 연습",
    desc="화면의 문장을 따라 치면 한글 타수(타/분), 영문 WPM과 정확도를 바로 계산합니다. 속담과 짧은 문장으로 연습하고, 최고 기록을 이 기기에 저장합니다.",
    lead="문장을 따라 치면 <b>타수와 정확도</b>를 바로 알려 줍니다. 최고 기록을 깨 보세요.",
    og_big="타자 연습", og_small="한글 타수 · 영문 WPM · 정확도",
    scripts=["typing.js"],
    ui=('<p class="challenge" id="vs" hidden></p><div class="ty-modes">' + seg("tlang", [("ko", "한글"), ("en", "영문")]) + seg("tmode", [("short", "짧은 글"), ("long", "긴 글"), ("daily", "오늘의 글·랭킹")]) + '</div>'
        + '<div class="ty-box"><p class="ty-src" id="src" aria-live="polite"></p><p class="ty-next" id="src-next" hidden></p>'
          '<label class="sr" for="ty">따라 칠 문장 입력</label><input id="ty" class="ty-in" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="next" placeholder="여기에 따라 치세요"></div>'
        + '<div class="stats" id="live"><div class="stat main"><small id="s-unit">타수 (타/분)</small><b id="s-speed">0</b></div><div class="stat"><small>정확도</small><b id="s-acc">-</b></div><div class="stat"><small id="s-cnt-l">완료 문장</small><b id="s-cnt">0</b></div></div>'
        + '<div class="btns"><button class="btn ghost" id="skip">다른 문장</button><button class="btn ghost" id="reset">기록 새로 시작</button></div>'
        + '<div class="result" id="out" hidden><div class="k" id="k">방금 문장</div><div class="big" id="big"></div><div class="sub" id="sub"></div><div class="lines" id="lines"></div></div>'
        + '<div class="btns"><button class="btn ghost" id="share" hidden>친구에게 도전장 보내기</button><button type="button" class="btn ghost card-btn" id="card">이미지로 저장</button></div>'
        + '<p class="note center" id="best"></p>'),
    content="""
<h2>이렇게 씁니다</h2>
<ol><li>한글이나 영문, <b>짧은 글</b>(한 문장)이나 <b>긴 글</b>(여섯 줄 안팎의 글)을 고릅니다. 첫 자판을 누르는 순간 시간이 시작됩니다.</li>
<li>맞게 친 글자는 진하게, 틀린 글자는 빨간색으로 표시됩니다.</li>
<li>짧은 글은 마침표까지 치면 다음 문장으로 넘어가고, 방금 문장의 타수와 정확도, 지금까지의 평균을 보여 줍니다.</li>
<li>긴 글은 한 줄을 다 치면(줄 끝이 글자면 Enter) 다음 줄로 넘어가고, 글 전체를 마치면 결과가 나옵니다. 긴 글 기록은 짧은 글과 따로 저장됩니다.</li></ol>
<h2>한글 타수는 어떻게 세나요?</h2>
<p>한글 타수는 1분 동안 누른 <b>자판 횟수</b>입니다. '한'은 ㅎ·ㅏ·ㄴ 세 번, '과'는 ㄱ·ㅗ·ㅏ 세 번을 누르므로 글자 수보다 큽니다. 매일툴은 맞게 친 글자를 두벌식 자판 기준 자모로 나눠 세고, 걸린 시간으로 나눕니다. 쌍자음(ㄲ, ㅆ 등)은 Shift와 함께 한 번으로 셉니다.</p>
<p>시간은 첫 자판을 누른 순간부터 마지막 자판을 누른 순간까지 잽니다. 자판을 n번 누르면 그 사이 간격은 n-1개이므로 첫 자판은 빼고 셉니다. 짧은 문장은 몇 초 만에 끝나 한두 글자 차이에도 타수가 크게 흔들리니, <b>실력을 재려면 긴 글 기록</b>을 보세요. 자동 완성으로 여러 글자가 한 번에 들어간 판은 최고 기록에서 뺍니다.</p>
<h2>오늘의 글 랭킹</h2>
<p><b>오늘의 글·랭킹</b>을 고르면 그날 모든 사람이 같은 긴 글을 칩니다. 한글과 영문 랭킹이 따로 있고, 자정(한국 시간)에 새 글로 바뀝니다. 정확도 90% 이상으로 끝까지 치면 닉네임과 함께 오늘의 순위에 오르며, 하루에 여러 번 쳐도 가장 좋은 기록 하나만 남습니다.</p>
<p>서버가 친 글과 걸린 시간을 받아 같은 방법으로 타수를 다시 계산합니다. 글을 받은 뒤 실제로 흐른 시간보다 짧게 잰 기록, 사람이 치기 어려운 속도(한글 1,300타, 영문 220 WPM 초과), 붙여넣기나 자동 완성이 들어간 판은 순위에 넣지 않습니다.</p>
<h2>영문 WPM이란?</h2>
<p>WPM(Words Per Minute)은 1분에 친 단어 수입니다. 단어 길이가 제각각이라 띄어쓰기를 포함한 <b>5글자를 1단어</b>로 세는 것이 국제적인 관례입니다. 40WPM이면 일상 업무에 충분하고, 60WPM 이상이면 빠른 편입니다.</p>
<h2>타수 기준표 (참고)</h2>
<ul><li><b>한글 200타 미만</b>: 자판 위치를 익히는 단계</li>
<li><b>200~300타</b>: 일상적인 메신저·문서 작업에 충분</li>
<li><b>300~400타</b>: 빠른 편 – 사무직 평균보다 빠릅니다.</li>
<li><b>500타 이상</b>: 아주 빠름</li></ul>
<h2>빨라지는 연습법</h2>
<ul><li>자판을 보지 말고, 검지를 F와 J(한글 ㄹ과 ㅓ)의 돌기에 올려 두는 것부터 시작합니다.</li>
<li>속도보다 정확도를 먼저 올리세요. 정확도 95% 이상이 유지되면 속도는 저절로 붙습니다.</li>
<li>하루 10분씩 꾸준히 하는 것이 한 번에 1시간 하는 것보다 효과가 큽니다.</li></ul>
""",
    faq=[("연습 문장은 어디서 왔나요?", "한글은 예로부터 전해 오는 속담과 매일툴이 직접 쓴 생활 문장, 영문은 매일툴이 직접 쓴 문장과 널리 알려진 팬그램(모든 알파벳이 들어간 문장)입니다."),
         ("휴대폰에서도 되나요?", "네. 다만 휴대폰 자판은 자동 완성과 띄어쓰기 보정 때문에 컴퓨터 키보드와 기록 차이가 큽니다. 정확한 비교는 컴퓨터에서 하세요."),
         ("기록은 저장되나요?", "최고 기록만 이 기기의 브라우저에 저장됩니다. 친 내용은 저장하거나 서버로 보내지 않습니다.")],
)

# 밈 짤 예시: assets/meme-ex/의 그림(매일툴이 직접 그린 단순 도형)에 meme.js가 글자를 얹어 미리보기를 만듦
MEME_EX = [  # (파일 번호, 너비, 높이, 한국어 이름, 영어 이름)
    (1, 1080, 1080, "소파에서 충전 중인 감자", "A potato charging on the sofa"),
    (2, 1080, 880, "알람 다섯 개를 이긴 사람", "Five alarms, all defeated"),
    (3, 1080, 900, "단톡방 답을 기다리는 식빵", "Toast waiting for a reply"),
    (4, 1080, 1080, "날개 달고 떠나는 월급", "Payday money flying away"),
]

def meme_gallery(en=False):
    head = ("<b>Or start from an example</b><span>Tap one to load the picture and text, then change the words</span>" if en
            else "<b>또는 예시로 시작하기</b><span>누르면 그림과 글자를 불러오고, 글자만 바꾸면 됩니다</span>")
    items = "".join(
        f'<button type="button" class="mex-i" data-ex="{i}" aria-label="{("Example" if en else "예시")} {i + 1}: {e if en else k}">'
        f'<span class="mex-p"><img src="/assets/meme-ex/{n}.svg" data-ex-img="{i}" width="{w}" height="{h}" alt="" decoding="async"></span>'
        f'<span class="mex-t">{e if en else k}</span></button>'
        for i, (n, w, h, k, e) in enumerate(MEME_EX))
    return f'<div class="mex" id="mex"><p class="mex-h">{head}</p><div class="mex-list">{items}</div></div>'

def meme_figs(en=False):
    figs = [(0, "Outlined text", "글자 테두리",
             "Set up the plan on top, then the twist at the bottom.", "위에는 계획이나 상황, 아래에는 반전을 씁니다.",
             "A potato lying on a sofa, captioned 'Weekend plan: gym, reading, deep clean' and 'Current status: potato, charging'",
             "소파에 누운 감자 그림 위아래에 '이번 주말 계획: 운동, 독서, 대청소'와 '현재 상태: 충전 중인 감자'를 쓴 짤"),
            (2, "Caption bar", "위 캡션 띠",
             "Write the situation in one sentence and let the picture answer.", "흰 띠에 상황을 한 문장으로 쓰고, 대답은 그림에 맡깁니다.",
             "A slice of toast covered in cobwebs staring at a phone, captioned 'Three hours after asking the group chat: any thoughts, everyone?'",
             "거미줄이 쳐진 식빵이 휴대폰을 보는 그림 위에 '팀플 단톡방에 다들 의견 주세요 보낸 지 3시간째'를 쓴 짤")]
    out = ""
    for i, te, tk, ce, ck, ae, ak in figs:
        n, w, h = MEME_EX[i][:3]
        out += (f'<figure><img src="/assets/meme-ex/{n}.svg" data-ex-img="{i}" width="{w}" height="{h}" alt="{ae if en else ak}" loading="lazy" decoding="async">'
                f'<figcaption><b>{te if en else tk}</b>{ce if en else ck}</figcaption></figure>')
    return f'<div class="mex-figs">{out}</div>'

MEME = dict(
    slug="meme", path="/tools/meme/", short="밈 짤 만들기", icon="😂", blurb="내 사진에 글자 얹어 짤 완성",
    title="밈 짤 만들기 – 사진에 글자 넣어 바로 저장",
    h1="밈 짤 만들기",
    desc="내 사진에 위아래 글자를 넣거나 위에 흰 캡션을 달아 밈 짤을 바로 만듭니다. 사진은 서버로 보내지 않고 이 기기 안에서 처리하며, PNG로 저장하거나 바로 공유할 수 있습니다.",
    lead="사진을 고르고 글자를 넣으면 <b>짤이 바로</b> 완성됩니다. 사진은 서버로 보내지 않습니다.",
    og_big="밈 짤 만들기", og_small="내 사진 + 글자 · 캡션 짤 · 바로 저장",
    scripts=["meme.js"],
    ui=('<div class="drop" id="drop" role="button" tabindex="0"><b>🖼️ 사진을 선택하거나 끌어 놓으세요</b><span>붙여넣기(Ctrl+V)도 됩니다 · 사진 없이 단색 배경도 가능</span></div>'
        '<input type="file" id="pick" accept="image/*" hidden>'
        '<div class="chips" id="bgs" style="justify-content:center"><button class="chip" data-bg="#FFFFFF">흰 배경으로</button><button class="chip" data-bg="#0F172A">검은 배경으로</button></div>'
        + meme_gallery() +
        '<button type="button" class="mback" id="mback" hidden>← 사진·예시 다시 고르기</button>'
        '<div class="meme-box" id="mbox" hidden><canvas id="mcv" aria-label="만든 짤 미리보기"></canvas></div>'
        + seg("mstyle", [("classic", "글자 테두리"), ("caption", "위 캡션 띠")], "모양")
        + '<div class="field"><label for="top" id="top-lbl">위 글자</label><div class="inp"><input id="top" autocomplete="off" maxlength="80" placeholder="예: 월요일 아침의 나"></div></div>'
          '<div class="field" id="f-bot"><label for="bot">아래 글자</label><div class="inp"><input id="bot" autocomplete="off" maxlength="80" placeholder="예: 금요일 저녁의 나"></div></div>'
        + seg("msize", [("s", "작게"), ("m", "보통"), ("l", "크게")], "글자 크기")
        + '<div class="btns"><button class="btn" id="msave" disabled>PNG 저장</button><button class="btn ghost" id="mshare" disabled>바로 공유</button><button class="btn ghost" id="mnext" hidden>다른 예시</button><button class="btn ghost" id="mnew" hidden>다른 사진</button></div>'
        '<p class="note center" id="mmsg"></p>'),
    content="""
<h2>이런 짤이 만들어집니다</h2>
""" + meme_figs() + """
<p>예시 그림은 매일툴이 직접 그린 그림이라 저장해서 써도 됩니다. 위의 '또는 예시로 시작하기'에서 하나를 누르면 그림과 글자가 편집 칸에 들어가니, 글자만 내 상황으로 바꿔 보세요.</p>
<h2>이렇게 씁니다</h2>
<ol><li>사진을 고르거나 끌어 놓습니다. 사진 없이 흰 배경·검은 배경으로 글자만 있는 짤을 만들거나, 예시 그림으로 시작할 수도 있습니다.</li>
<li>모양을 고릅니다. <b>글자 테두리</b>는 사진 위아래에 흰 글자와 검은 테두리를 얹는 고전적인 밈이고, <b>위 캡션 띠</b>는 사진 위에 흰 띠를 붙이고 검은 글자를 쓰는 요즘 많이 쓰는 형식입니다.</li>
<li>글자를 넣으면 바로 미리보기에 반영됩니다. 긴 글은 자동으로 줄을 바꾸고 크기를 맞춥니다.</li>
<li>'PNG 저장'으로 받거나, 휴대폰에서는 '바로 공유'로 메신저에 보냅니다.</li></ol>
<h2>사진은 어디로 가나요?</h2>
<p>사진은 업로드되지 않습니다. 고른 사진은 이 기기의 브라우저 안에서만 그려지고, 저장 버튼을 누르면 이 기기에 파일로 만들어집니다. 매일툴 서버에는 사진도 글자도 남지 않습니다.</p>
<h2>짤 잘 만드는 요령</h2>
<ul><li>글자는 짧을수록 웃깁니다. 위에는 상황, 아래에는 반전을 쓰는 것이 기본 공식입니다.</li>
<li>얼굴이 크게 나온 사진일수록 표정이 살아서 반응이 좋습니다.</li>
<li>캡션 띠 형식은 사진을 가리지 않아 글이 조금 길어도 괜찮습니다.</li></ul>
<h2>쓸 때 주의할 점</h2>
<ul><li>다른 사람이 나온 사진은 그 사람이 싫어할 수 있는지 먼저 생각해 주세요. 동의 없이 얼굴을 퍼뜨리면 초상권 침해가 될 수 있습니다.</li>
<li>남이 만든 그림·캡처·방송 화면은 저작권이 있을 수 있습니다. 내가 찍은 사진으로 만드는 것이 가장 안전합니다.</li></ul>
""",
    faq=[("만든 짤에 워터마크가 붙나요?", "아니요. 워터마크 없이 저장됩니다."),
         ("움직이는 GIF로도 만들 수 있나요?", "지금은 사진(PNG)만 만들 수 있습니다. 동영상을 GIF로 바꾸려면 '동영상 GIF 변환' 도구를 쓰세요."),
         ("아이폰에서 저장이 안 돼요", "'바로 공유'를 누른 뒤 '이미지 저장'을 고르면 사진 앱에 저장됩니다.")],
)

PLAY = [REACTION, TYPING, MEME]

# 결과를 본 뒤 이어서 쓰기 좋은 도구 (slug → slug 목록)
NEXT = {
    "salary": ["yearend", "loan", "severance"], "yearend": ["salary", "savings", "rent"], "loan": ["rent", "salary", "percent"], "severance": ["salary", "dday", "wage"],
    "rent": ["pyeong", "loan", "percent"], "image": ["pdf", "meme", "qr"], "pdf": ["image", "counter", "qr"], "gif": ["meme", "image", "timer"],
    "age": ["dday", "reaction", "unit"], "dday": ["age", "timer", "counter"], "wage": ["salary", "severance", "percent"],
    "percent": ["dutch", "unit", "salary"], "dutch": ["ladder", "random", "percent"], "unit": ["pyeong", "percent", "age"],
    "pyeong": ["rent", "unit", "loan"], "counter": ["typing", "qr", "dday"], "ladder": ["random", "dutch", "reaction"],
    "random": ["ladder", "reaction", "dutch"], "qr": ["counter", "meme", "image"], "timer": ["typing", "reaction", "dday"],
    "reaction": ["typing", "ladder", "age"], "typing": ["reaction", "counter", "timer"], "meme": ["gif", "image", "qr"],
}
