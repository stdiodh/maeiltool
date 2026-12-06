"""일상 도구 묶음 2: 사진 크기·형식, PDF 나누기 (공개) / 전기요금·주유비·세계 시간·수면 시간 (애드센스 승인 뒤 공개). 문체: 합니다/입니다"""
from content import DROP, seg, num_field, money_field, result

_CK = '<label class="ck-row"><input type="checkbox" id="{id}"> {t}</label>'

# =================== 이미지 크기 바꾸기·자르기 ===================
RESIZE = dict(
    slug="resize", path="/tools/image-resize/", short="사진 크기 바꾸기", icon="✂️", blurb="증명사진·프로필 픽셀·비율 맞추기",
    title="사진 크기 바꾸기 – 증명사진·프로필 픽셀과 비율 맞춰 자르기",
    h1="사진 크기 바꾸기 · 자르기",
    desc="사진을 증명사진(3.5×4.5cm), 반명함, 정사각형 프로필, 16:9처럼 정해진 픽셀과 비율로 자르고 줄입니다. 끌어서 위치를 맞추고, 파일은 서버로 보내지 않고 내 기기에서 처리합니다.",
    lead="크기를 고르고 사진을 <b>끌어서 위치만 맞추면</b> 됩니다. 사진은 서버로 올라가지 않습니다.",
    og_big="사진 크기 바꾸기", og_small="증명사진 · 프로필 · 픽셀 맞춰 자르기",
    scripts=["imgload.js", "resize.js"],
    ui=(DROP.format(t="📷 사진을 선택하거나 끌어 놓으세요", s="JPG·PNG·WebP·아이폰 HEIC · 붙여넣기(Ctrl+V)도 됩니다", a='accept="image/*,.heic,.heif"')
        + '<p class="note" id="rmsg" role="status" style="font-weight:600;margin-top:10px"></p>'
        + '<div id="work" hidden>'
        + '<div class="field"><span class="lbl">크기</span><div class="chips rp-chips">'
        + "".join(f'<button type="button" class="chip" data-rp="{k}">{t}</button>' for k, t in [
            ("id", "증명·여권 3.5×4.5cm"), ("half", "반명함 3×4cm"), ("sq", "정사각형 1:1"), ("wide", "가로 16:9"), ("story", "세로 9:16"),
            ("orig", "원본 비율로 줄이기"), ("custom", "직접 입력")])
        + '</div></div>'
        + '<div class="row2">' + num_field("rw", "가로", "px", "413", mode="numeric")
        + '<div class="field" id="rh-f"><label for="rh">세로</label><div class="inp"><input id="rh" class="has-unit" type="text" inputmode="numeric" autocomplete="off" value="531"><span class="unit">px</span></div></div></div>'
        + '<div class="field" id="zoom-f"><label for="zoom">확대</label><input type="range" id="zoom" min="1" max="3" step="0.01" value="1" class="range"></div>'
        + '<div class="rs-stage"><canvas id="pv" tabindex="0" aria-label="자를 영역 미리 보기. 끌거나 화살표 키로 위치를 옮깁니다"></canvas></div>'
        + '<p class="hint center" id="rout" role="status"></p>'
        + seg("rfmt", [("jpeg", "JPG"), ("png", "PNG")], "저장 형식")
        + '<div class="btns"><button type="button" class="btn" id="rsave">저장</button></div></div>'),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>사진을 고르거나 끌어 놓습니다. 아이폰 HEIC 사진도 열립니다.</li>
<li>크기를 고릅니다. 증명사진·반명함·정사각형 같은 비율은 사진을 틀에 꽉 차게 놓고 넘치는 부분을 잘라 냅니다.</li>
<li>미리 보기에서 사진을 손가락이나 마우스로 끌어 위치를 맞추고, 필요하면 확대합니다.</li>
<li>'저장'을 누르면 정한 픽셀 크기의 JPG나 PNG로 저장됩니다.</li>
</ol>
<h2>자주 쓰는 크기</h2>
<div class="tscroll"><table><tr><th>용도</th><th>실제 크기</th><th>픽셀 (300dpi)</th></tr>
<tr><td>증명사진·여권사진</td><td>3.5 × 4.5cm</td><td>413 × 531px</td></tr>
<tr><td>반명함 (이력서)</td><td>3 × 4cm</td><td>354 × 472px</td></tr>
<tr><td>SNS 프로필</td><td>1:1</td><td>1080 × 1080px</td></tr>
<tr><td>유튜브 썸네일·가로 배너</td><td>16:9</td><td>1920 × 1080px</td></tr>
<tr><td>스토리·쇼츠</td><td>9:16</td><td>1080 × 1920px</td></tr>
</table></div>
<p>픽셀은 인쇄 해상도 300dpi 기준입니다. 1cm는 약 118픽셀입니다. 사이트마다 요구하는 픽셀이 다르면 '직접 입력'에 그 숫자를 넣으세요.</p>
<h2>원본 비율로 줄이기</h2>
<p>사진을 자르지 않고 가로 크기만 정해 그대로 줄입니다. 세로는 원래 비율에 맞춰 저절로 정해집니다. 용량까지 줄여야 한다면 저장한 뒤 <a href="/tools/image-compress/">이미지 압축</a>을 이어서 쓰세요.</p>
<p class="note">여권사진은 얼굴 크기(정수리부터 턱까지 3.2~3.6cm)와 배경색 같은 규정이 따로 있습니다. 이 도구는 크기와 비율만 맞추므로, 규정은 제출처 안내를 함께 확인하세요.</p>
""",
    faq=[("사진이 서버로 올라가나요?", "아니요. 자르고 줄이는 작업은 모두 브라우저 안에서 이루어지고, 사진은 어디로도 전송되지 않습니다. 저장할 때 위치 정보 같은 촬영 정보(EXIF)도 빠집니다."),
         ("작은 사진을 크게 만들면 선명해지나요?", "아니요. 원본보다 큰 픽셀로 저장하면 크기는 커지지만 흐릿해질 수 있습니다. 가능한 한 원본이 큰 사진을 쓰세요."),
         ("PNG와 JPG 중 무엇으로 저장하나요?", "사진은 JPG가 용량이 작고 어디서나 열립니다. 투명한 배경이 필요한 그림이나 로고만 PNG로 저장하세요.")],
)

# =================== 사진 형식 바꾸기 ===================
CONVERT = dict(
    slug="convert", path="/tools/image-convert/", short="사진 형식 바꾸기", icon="🔄", blurb="HEIC·PNG·WebP를 JPG로",
    title="사진 형식 바꾸기 – 아이폰 HEIC·PNG·WebP를 JPG로 변환",
    h1="사진 형식 바꾸기",
    desc="아이폰 사진(HEIC), PNG, WebP를 JPG로, 또는 JPG를 PNG·WebP로 바꿉니다. 여러 장을 한 번에, 크기는 그대로. 파일은 서버로 보내지 않고 내 기기에서 처리합니다.",
    lead="여러 장을 한 번에 넣습니다. <b>크기와 화질은 그대로</b> 형식만 바꾸고, 파일은 서버로 올라가지 않습니다.",
    og_big="사진 형식 바꾸기", og_small="HEIC → JPG · PNG → JPG · 업로드 없이",
    scripts=["imgload.js", "convert.js"],
    ui=(DROP.format(t="🔄 사진을 선택하거나 끌어 놓으세요", s="HEIC·PNG·WebP·JPG·GIF 여러 장 가능", a='accept="image/*,.heic,.heif" multiple')
        + '<div style="margin-top:16px">' + seg("cfmt", [("jpeg", "JPG"), ("png", "PNG"), ("webp", "WebP")], "바꿀 형식") + '</div>'
        + '<div id="res" hidden><p class="note" id="csum" role="status" style="font-weight:700"></p><ul class="files" id="list"></ul>'
          '<div class="btns"><button class="btn" id="call">모두 저장</button><button class="btn ghost" id="cclear">비우기</button></div></div>'),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>바꿀 사진을 모두 고릅니다. 아이폰 HEIC 사진도 그대로 넣으면 됩니다.</li>
<li>바꿀 형식을 고릅니다. 서류 제출이나 이메일 첨부라면 JPG가 가장 무난합니다.</li>
<li>'저장'으로 한 장씩, 또는 '모두 저장'으로 한꺼번에 받습니다.</li>
</ol>
<h2>HEIC는 왜 안 열리나요?</h2>
<p>아이폰은 같은 화질에서 용량이 작은 <b>HEIC</b> 형식으로 사진을 저장합니다. 그런데 윈도우 PC, 관공서·회사 제출 사이트, 일부 앱은 HEIC를 열지 못해 JPG로 바꿔 달라고 합니다. 이 도구는 HEIC를 처음 넣을 때 변환 프로그램(약 3MB)을 한 번 내려받아, 기기 안에서 JPG로 바꿉니다.</p>
<p>앞으로 JPG로 찍고 싶다면 아이폰 설정 → 카메라 → 포맷에서 '높은 호환성'을 고르면 됩니다.</p>
<h2>어떤 형식을 고를까요?</h2>
<ul>
<li><b>JPG</b>: 어디서나 열립니다. 사진에 알맞고, 투명한 배경은 흰색으로 바뀝니다.</li>
<li><b>PNG</b>: 화질 손실이 없고 투명 배경을 지킵니다. 용량은 JPG보다 큽니다. 캡처·로고에 씁니다.</li>
<li><b>WebP</b>: JPG보다 25~35% 작습니다. 블로그·쇼핑몰에 올릴 때 좋습니다.</li>
</ul>
<p>용량을 정해진 크기 아래로 줄여야 한다면 <a href="/tools/image-compress/">이미지 압축</a>에서 목표 용량을 고르세요.</p>
""",
    faq=[("사진이 서버로 올라가나요?", "아니요. 변환은 브라우저 안에서 이루어지고 사진은 어디로도 전송되지 않습니다. HEIC 변환 프로그램도 내려받아 기기에서 실행됩니다."),
         ("움직이는 GIF도 바뀌나요?", "GIF는 첫 장면만 정지 사진으로 바뀝니다. 움짤로 만들려면 동영상 → GIF 도구를 쓰세요."),
         ("화질이 떨어지나요?", "크기(픽셀)는 원본 그대로이고, JPG·WebP는 화질 92%로 저장해 눈으로 보기에 차이가 거의 없습니다. PNG는 손실이 없습니다.")],
)

# =================== PDF 나누기·쪽 빼기 ===================
PDFSPLIT = dict(
    slug="pdfsplit", path="/tools/pdf-split/", short="PDF 나누기", icon="📑", blurb="필요한 쪽만 저장, 쪽 빼기",
    title="PDF 나누기 – 필요한 쪽만 저장, 쪽 빼기, 한 쪽씩 분리",
    h1="PDF 나누기 · 쪽 빼기",
    desc="PDF에서 필요한 쪽만 골라 새 PDF로 저장하거나, 빼고 싶은 쪽을 지우거나, 한 쪽씩 따로 나눕니다. 설치·회원가입 없이 무료, 파일은 서버로 보내지 않고 내 기기에서 처리합니다.",
    lead="쪽 번호를 눌러 고르기만 하면 됩니다. <b>파일은 서버로 올라가지 않습니다.</b>",
    og_big="PDF 나누기", og_small="필요한 쪽만 · 쪽 빼기 · 한 쪽씩 분리",
    scripts=["pdfsplit.js"],
    ui=(DROP.format(t="📑 PDF를 선택하거나 끌어 놓으세요", s="PDF 파일 하나", a='accept="application/pdf,.pdf"')
        + '<p class="note" id="pmsg" role="status" style="font-weight:600;margin-top:10px"></p>'
        + '<div id="work" hidden><p class="note" id="pinfo" style="font-weight:700;color:var(--text)"></p>'
        + seg("pmode", [("pick", "필요한 쪽만"), ("drop", "쪽 빼기"), ("each", "한 쪽씩")], "어떻게 나눌까요?")
        + '<div id="psel"><div class="field"><label for="prange">쪽 번호</label><div class="inp"><input id="prange" autocomplete="off" placeholder="예: 1-3, 5, 8-"></div>'
          '<div class="hint" id="phint" role="alert" style="color:var(--bad-text)"></div></div>'
        + '<div class="chips" style="margin:-4px 0 10px"><button type="button" class="chip" data-pq="first">첫 쪽</button><button type="button" class="chip" data-pq="last">마지막 쪽</button>'
          '<button type="button" class="chip" data-pq="odd">홀수 쪽</button><button type="button" class="chip" data-pq="even">짝수 쪽</button><button type="button" class="chip" data-pq="none">선택 비우기</button></div>'
        + '<div class="pgrid" id="pgrid" role="group" aria-label="쪽 고르기"></div></div>'
        + '<p class="hint" id="pnote"></p><div class="btns"><button type="button" class="btn" id="pgo" disabled>저장</button></div></div>'),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>PDF 파일을 고릅니다. 몇 쪽짜리인지 바로 나옵니다.</li>
<li>나누는 방법을 고릅니다.
<ul><li><b>필요한 쪽만</b>: 고른 쪽만 모아 새 PDF 하나로 저장합니다.</li>
<li><b>쪽 빼기</b>: 고른 쪽을 지우고 나머지를 저장합니다. 빈 쪽이나 표지를 뺄 때 씁니다.</li>
<li><b>한 쪽씩</b>: 모든 쪽을 각각 다른 PDF 파일로 저장합니다.</li></ul></li>
<li>쪽 번호 칸을 누르거나 '1-3, 5'처럼 적어서 고르고, 저장을 누릅니다.</li>
</ol>
<h2>쪽 번호 적는 법</h2>
<ul>
<li><b>1-3</b>: 1쪽부터 3쪽까지</li>
<li><b>1, 4, 7</b>: 1쪽, 4쪽, 7쪽</li>
<li><b>8-</b>: 8쪽부터 마지막 쪽까지</li>
</ul>
<h2>이럴 때 씁니다</h2>
<ul>
<li>여러 서류가 한 파일로 스캔돼서 제출할 쪽만 따로 내야 할 때</li>
<li>개인정보가 있는 쪽을 빼고 보낼 때</li>
<li>용량 제한 때문에 큰 PDF를 여러 파일로 나눠 올려야 할 때</li>
</ul>
<p>다시 하나로 묶을 때는 <a href="/tools/pdf-merge/">PDF 합치기</a>를 쓰세요. 나누기는 공개 라이브러리(pdf-lib)로 브라우저 안에서 이루어져, 서류가 어디로도 전송되지 않습니다.</p>
""",
    faq=[("나눈 PDF의 화질이 떨어지나요?", "아니요. 쪽을 그대로 옮겨 담기 때문에 글자와 그림은 원본과 같습니다."),
         ("암호가 걸린 PDF도 되나요?", "열 때 암호가 필요한 PDF는 먼저 암호를 풀어야 합니다. 열람은 되지만 편집이 막힌 PDF도 나누지 못할 수 있습니다."),
         ("한 쪽씩 나눌 때 파일이 많아요.", "쪽마다 파일 하나가 저장됩니다. 브라우저가 '여러 파일 다운로드'를 허용할지 물으면 허용을 누르세요. 필요한 쪽만 모으려면 '필요한 쪽만'이 편합니다.")],
)

# =================== 전기요금 계산기 (승인 뒤 공개) ===================
ELECTRIC = dict(
    slug="electric", path="/calc/electricity/", short="전기요금 계산", icon="⚡", blurb="사용량으로 누진 구간과 요금",
    title="전기요금 계산기 – 주택용 누진 구간별 요금, 여름철 450kWh 기준",
    h1="전기요금 계산기",
    desc="한 달 전기 사용량(kWh)을 넣으면 주택용 누진 3단계 요금, 기후환경·연료비조정요금, 부가세와 전력기금까지 더한 청구 예상액을 계산합니다. 여름철(7~8월) 구간도 반영합니다.",
    lead="한 달 사용량만 넣으면 <b>누진 구간과 청구 예상액</b>이 나옵니다. 고지서의 '사용량(kWh)'을 넣으세요.",
    og_big="전기요금 계산기", og_small="주택용 누진 3단계 · 여름철 구간",
    scripts=["electric.js"],
    ui=(num_field("kwh", "한 달 사용량", "kWh", "350", mode="numeric")
        + '<div class="chips dd-picks" style="margin:-6px 0 14px">' + "".join(f'<button type="button" class="chip" data-kwh="{v}">{v}</button>' for v in (200, 300, 400, 450, 600)) + '</div>'
        + seg("season", [("sum", "7~8월 (여름)"), ("win", "12~2월 (겨울)"), ("etc", "그 밖의 달")], "계절")
        + seg("volt", [("lo", "저압 (단독·빌라)"), ("hi", "고압 (아파트 대부분)")], "계약 종류")
        + result("청구 예상액") + '<p class="hint" id="emore" style="color:var(--muted);font-weight:500"></p>'),
    content="""
<h2>주택용 전기요금 표 (저압)</h2>
<div class="tscroll"><table><tr><th>구간 (그 밖의 달)</th><th>구간 (7~8월)</th><th>기본요금</th><th>1kWh당</th></tr>
<tr><td>200kWh 이하</td><td>300kWh 이하</td><td>910원</td><td>120.0원</td></tr>
<tr><td>201~400kWh</td><td>301~450kWh</td><td>1,600원</td><td>214.6원</td></tr>
<tr><td>400kWh 초과</td><td>450kWh 초과</td><td>7,300원</td><td>307.3원</td></tr>
</table></div>
<p>고압(아파트 대부분)은 기본요금 730·1,260·6,060원, 1kWh당 105.0·174.0·242.3원입니다. 7~8월과 12~2월에 1,000kWh를 넘게 쓰면 넘은 만큼은 저압 736.2원, 고압 601.3원이 적용됩니다.</p>
<h2>청구액은 이렇게 계산합니다</h2>
<ol>
<li>구간마다 나눠 전력량요금을 더합니다. 350kWh(그 밖의 달)라면 200kWh × 120원 + 150kWh × 214.6원입니다. 기본요금은 마지막 구간 하나만 붙습니다.</li>
<li>기후환경요금(1kWh당 9.0원)과 연료비조정요금(1kWh당 5.0원, 2026년 4분기)을 더합니다.</li>
<li>여기에 부가가치세 10%와 전력산업기반기금 2.7%를 더하고, 10원 미만은 버립니다.</li>
</ol>
<p>연료비조정요금은 분기마다 바뀌고, 복지 할인·대가족 할인·TV 수신료는 넣지 않았습니다. 실제 청구액과 몇백 원 차이가 날 수 있습니다.</p>
<h2>누진 구간을 넘지 않으려면</h2>
<ul>
<li>여름에는 <b>450kWh</b>, 그 밖의 달에는 <b>400kWh</b>를 넘는 순간 1kWh당 단가와 기본요금이 함께 오릅니다.</li>
<li>한전 앱이나 스마트 계량기로 검침일 전 사용량을 확인해, 구간 경계 근처라면 사용을 조금 줄여 보세요.</li>
</ul>
""",
    faq=[("우리 집이 저압인지 고압인지 어떻게 아나요?", "고지서의 '계약종별'에 '주택용 고압' 또는 '주택용 저압'으로 적혀 있습니다. 아파트는 대부분 고압, 단독주택·빌라는 대부분 저압입니다."),
         ("아파트 관리비의 전기료와 다른 이유는?", "아파트는 단지 전체 계약 방식에 따라 세대 요금이 다르게 나뉘고, 공용 전기료가 따로 붙습니다. 이 계산기는 세대 사용량에 대한 주택용 요금을 어림합니다."),
         ("검침일이 달 중간이면 계절은 어떻게 고르나요?", "요금은 사용 기간의 날수에 따라 계절 요금을 나눠 적용합니다. 7월 중순~8월 중순처럼 여름이 대부분이면 '7~8월'을 고르세요.")],
)

# =================== 주유비 계산기 (승인 뒤 공개) ===================
FUEL = dict(
    slug="fuel", path="/calc/fuel-cost/", short="주유비 계산", icon="⛽", blurb="거리·연비로 기름값, 1인당",
    title="주유비 계산기 – 거리와 연비로 기름값, 왕복·1인당 나누기",
    h1="주유비 계산기",
    desc="가는 거리와 차의 연비를 넣으면 기름값을 계산합니다. 왕복과 여럿이 나눈 1인당 금액까지 바로 나옵니다. 휘발유·경유 전국 평균 가격이 미리 들어 있습니다.",
    lead="거리와 연비만 넣으면 <b>기름값과 1인당 금액</b>이 나옵니다.",
    og_big="주유비 계산기", og_small="거리 · 연비 · 왕복 · 1인당",
    scripts=["fuel.js"],
    ui=('<div class="row2">' + num_field("dist", "가는 거리", "km", "150") + num_field("eff", "연비", "km/L", "12") + '</div>'
        + '<div class="field">' + _CK.format(id="rt", t="왕복으로 계산") + '</div>'
        + seg("kind", [("gas", "휘발유"), ("diesel", "경유"), ("own", "직접 입력")], "기름 종류")
        + '<div class="row2">' + money_field("price", "1L 가격", hint=False) + num_field("ppl", "나눌 사람 수", "명", "1", mode="numeric") + '</div>'
        + result("기름값")),
    content="""
<h2>계산 방법</h2>
<p><b>기름값 = 거리 ÷ 연비 × 1L 가격</b>입니다. 150km를 연비 12km/L 차로 가면 12.5L가 들고, 휘발유 1,854원이면 약 23,175원입니다.</p>
<h2>미리 들어 있는 가격</h2>
<p>휘발유 1,854원, 경유 1,841원은 오피넷이 발표한 2026년 11월 넷째 주 전국 주유소 평균 판매가입니다. 지역과 주유소마다 다르니 실제 가격을 알면 직접 고쳐 넣으세요.</p>
<h2>연비는 어디서 보나요?</h2>
<ul>
<li>계기판의 '평균 연비'가 실제 주행에 가장 가깝습니다.</li>
<li>차를 살 때 표시된 공인 복합 연비는 실제보다 조금 높게 나오는 경우가 많습니다.</li>
<li>고속도로 위주면 연비가 좋아지고, 막히는 시내 주행이 많으면 나빠집니다.</li>
</ul>
<p>통행료와 주차비는 들어가지 않습니다. 여행 경비를 나눌 때는 <a href="/calc/dutch/">더치페이 계산기</a>에 함께 넣어 정산 메시지를 만들 수 있습니다.</p>
""",
    faq=[("전기차는 어떻게 계산하나요?", "연비 칸에 전비(km/kWh)를, 1L 가격 칸에 1kWh당 충전 요금을 넣으면 같은 방식으로 계산됩니다. 기름 종류는 '직접 입력'을 고르세요."),
         ("1인당 금액은 왜 100원 단위로 올리나요?", "송금하기 편하도록 100원 단위로 올렸습니다. 모은 돈이 실제 기름값보다 조금 많을 수 있습니다.")],
)

# =================== 세계 시간 변환 (승인 뒤 공개) ===================
WORLDTIME = dict(
    slug="worldtime", path="/tools/world-time/", short="세계 시간", icon="🌐", blurb="서울 몇 시가 뉴욕·런던 몇 시",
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

# =================== 수면 시간 계산기 (승인 뒤 공개) ===================
SLEEP = dict(
    slug="sleep", path="/calc/sleep/", short="수면 시간 계산", icon="🌙", blurb="일어날 시간으로 잠들 시간",
    title="수면 시간 계산기 – 일어날 시간으로 잠들 시간, 90분 수면 주기",
    h1="수면 시간 계산기",
    desc="일어날 시간을 넣으면 90분 수면 주기에 맞춰 개운하게 깰 수 있는 잠들 시간을 알려 줍니다. 지금 누우면 몇 시에 일어나면 좋은지도 계산합니다.",
    lead="일어날 시간을 넣으면 <b>90분 수면 주기에 맞춘 잠들 시간</b>을 보여 줍니다.",
    og_big="수면 시간 계산기", og_small="90분 수면 주기 · 잠들 시간 · 일어날 시간",
    scripts=["sleep.js"],
    ui=(seg("smode", [("wake", "일어날 시간으로"), ("now", "지금 자면")], "무엇을 알고 싶나요?")
        + '<div class="field" id="stime-f"><label for="stime">일어날 시간</label><div class="inp"><input type="time" id="stime" value="07:00"></div></div>'
        + '<p class="sl-head" id="shead"></p><ul class="sl-list" id="slist"></ul>'
        + '<p class="hint">잠드는 데 걸리는 약 15분을 더해 계산합니다.</p>'),
    content="""
<h2>왜 90분 단위인가요?</h2>
<p>잠은 얕은 잠, 깊은 잠, 꿈을 꾸는 렘수면이 한 바퀴 도는 <b>수면 주기</b>를 밤새 4~6번 되풀이합니다. 한 주기는 평균 약 90분입니다. 깊은 잠 한가운데에서 깨면 더 피곤하게 느끼기 쉬워서, 주기가 끝나는 무렵에 맞춰 일어나면 개운하다고 알려져 있습니다.</p>
<h2>몇 시간 자야 하나요?</h2>
<p>미국수면재단은 18~64세 성인에게 하루 7~9시간을 권합니다. 그래서 5주기(7시간 30분)나 6주기(9시간)를 '권장'으로 표시했습니다.</p>
<h2>참고하세요</h2>
<ul>
<li>수면 주기 길이는 사람마다, 밤마다 70~120분으로 다릅니다. 계산은 어림값이니 내 몸에 맞게 조금씩 조정하세요.</li>
<li>잠들기 전 1시간은 휴대폰 화면을 멀리하고, 일어나는 시각을 매일 비슷하게 지키는 것이 도움이 됩니다.</li>
<li>오래 잠을 이루지 못하거나 낮에도 계속 졸리다면 전문의와 상담하세요.</li>
</ul>
""",
    faq=[("잠드는 시간 15분은 바꿀 수 있나요?", "보통 성인이 잠드는 데 10~20분이 걸려 15분으로 계산합니다. 금방 잠드는 편이라면 나온 시간보다 조금 늦게 누우면 됩니다."),
         ("낮잠은 얼마나 자는 게 좋나요?", "20분 안팎의 짧은 낮잠은 깊은 잠에 들기 전에 깨어 개운합니다. 한 주기를 다 채우려면 약 90분을 자야 합니다.")],
)

# 이어서 쓰기 (slug → 다른 도구 slug 3개)
NEXT2 = {
    "resize": ["image", "convert", "pdf"], "convert": ["image", "resize", "pdf"], "pdfsplit": ["pdf", "image", "convert"],
    "electric": ["percent", "unit", "vat"], "fuel": ["dutch", "unit", "percent"], "worldtime": ["timer", "dday", "unit"], "sleep": ["timer", "age", "bmi"],
}
TOOLS_NEW = [RESIZE, CONVERT, PDFSPLIT]          # 지금 공개
HIDDEN_LIFE = [ELECTRIC, FUEL, SLEEP]           # 승인 뒤 '날짜·생활 계산'에
HIDDEN_DAILY = [WORLDTIME]                      # 승인 뒤 '매일 쓰는 도구'에
