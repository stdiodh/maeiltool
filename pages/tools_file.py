"""도구 › 파일 도구: 이미지 압축, 사진 크기·형식 바꾸기, PDF 합치기·나누기, 동영상 GIF, 견적서·거래명세서. 파일은 브라우저 안에서만 처리합니다 (GIF만 서버). 문체: 합니다/입니다"""
from pages.ui import DROP, num_field, seg, result, date_field


IMAGE = dict(
    slug="image", path="/tools/image-compress/", short="이미지 압축", blurb="사진 용량 줄이기·WebP 변환",
    title="이미지 용량 줄이기 – 사진 압축, JPG·PNG·WebP 변환",
    h1="이미지 용량 줄이기",
    desc="사진과 이미지 용량을 화질은 거의 그대로, 크기는 확 줄여 드립니다. JPG·PNG·WebP 변환과 크기 줄이기를 여러 장 한 번에. 파일은 서버로 보내지 않고 내 기기에서 처리합니다.",
    lead="여러 장을 한 번에 넣습니다. <b>파일은 서버로 올라가지 않고</b> 이 기기 안에서 바로 줄입니다.",
    og_big="이미지 용량 줄이기", og_small="JPG · PNG · WebP · 업로드 없이 내 기기에서",
    scripts=["imgload.js", "image.js"],
    ui=(DROP.format(t="📷 이미지를 선택하거나 끌어 놓으세요", s="여러 장 가능 · 붙여넣기(Ctrl+V)도 됩니다", a='accept="image/*" multiple')
        + '<div style="margin-top:16px">' + seg("fmt", [("webp", "WebP"), ("jpeg", "JPG"), ("png", "PNG")], "저장 형식")
        + '<div id="q-wrap">' + seg("q", [("90", "선명하게"), ("80", "보통 (추천)"), ("60", "더 작게")], "화질")
        + '<p class="hint" id="q-hint" style="color:var(--muted);font-weight:500;margin-top:-6px">보통은 눈으로 보기에 차이가 거의 없으면서 용량이 크게 줄어듭니다.</p></div>'
        + '<div class="field"><label for="maxw">최대 가로 크기</label><div class="inp"><select id="maxw"><option value="">원본 크기 유지</option>'
          '<option value="3840">3840px (4K)</option><option value="1920" selected>1920px (웹·블로그)</option><option value="1280">1280px</option>'
          '<option value="800">800px (썸네일)</option></select></div></div>'
          '<div class="field"><label for="cap">목표 용량</label><div class="inp"><select id="cap"><option value="">정하지 않음</option>'
          '<option value="1048576">1MB 이하 (서류 제출)</option><option value="512000">500KB 이하</option><option value="204800">200KB 이하</option><option value="102400">100KB 이하</option>'
          '</select></div><div class="hint" style="color:var(--muted);font-weight:500">넘으면 화질을 낮추고, 그래도 크면 사진 크기를 줄여 맞춥니다.</div></div></div>'
        + '<div id="res" hidden><div class="result"><div class="k">결과</div><div class="sub" id="sum" style="font-size:16px;font-weight:700;color:var(--text)"></div></div>'
          '<ul class="files" id="list"></ul><div class="btns"><button class="btn" id="all">모두 저장</button><button class="btn ghost" id="clear">비우기</button></div></div>'),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>이미지를 고르거나 이 영역에 끌어 놓습니다. 스마트폰에서는 사진첩에서 여러 장을 고를 수 있습니다.</li>
<li>저장 형식과 화질, 최대 가로 크기를 고르면 바로 다시 계산합니다.</li>
<li>'저장'을 눌러 한 장씩, 또는 '모두 저장'으로 한꺼번에 받습니다.</li>
</ol>
<h2>어떤 형식을 골라야 할까요?</h2>
<ul>
<li><b>WebP</b>: 같은 화질에서 JPG보다 25~35% 작습니다. 블로그·쇼핑몰·홈페이지에 올릴 때 가장 좋습니다. 대부분의 최신 브라우저와 앱이 지원합니다.</li>
<li><b>JPG</b>: 어디서나 열리는 가장 무난한 형식입니다. 투명 배경은 흰색으로 바뀝니다. 메일 첨부나 서류 제출용으로 쓰세요.</li>
<li><b>PNG</b>: 화질 손실이 없는 형식이라 용량은 거의 줄지 않습니다. 대신 크기를 줄이면 용량도 줄어듭니다. 로고·캡처·투명 배경이 필요할 때 쓰세요.</li>
</ul>
<h2>화질은 무엇을 고를까요?</h2>
<p>대부분은 <b>보통</b>이면 됩니다. 눈으로 차이를 느끼기 어렵고 용량은 원본의 20~40%로 줄어드는 경우가 많습니다. 확대해서 볼 사진은 <b>선명하게</b>, 메신저로 보내거나 용량을 더 줄이고 싶으면 <b>더 작게</b>를 고르세요. 스마트폰 사진(4000px 이상)은 가로 1920px로 줄이기만 해도 용량이 크게 줄어듭니다. 인쇄용이라면 원본 크기를 유지하세요.</p>
<h2>내 사진이 안전한가요?</h2>
<p>이 도구는 브라우저에 들어 있는 기능으로 이미지를 처리합니다. 사진이 매일툴 서버를 포함해 <b>어디로도 전송되지 않으므로</b> 신분증·서류 사진도 안심하고 줄일 수 있습니다. 인터넷이 끊겨도 페이지가 열려 있으면 동작합니다.</p>
<p class="note">아이폰 HEIC 사진도 넣을 수 있습니다. 사파리가 아닌 브라우저에서는 처음 한 번 변환 프로그램(약 3MB)을 내려받아 기기 안에서 엽니다.</p>
""",
    faq=[("사진을 1MB나 200KB 이하로 줄이려면 어떻게 하나요?", "목표 용량에서 1MB·500KB·200KB·100KB 중 하나를 고르면 됩니다. 넘는 사진은 화질을 먼저 낮추고, 그래도 크면 가로세로를 조금씩 줄여 맞춥니다. 서류 제출이나 이력서 사진처럼 용량 제한이 있을 때 씁니다."),
         ("몇 장까지 한 번에 할 수 있나요?", "정해진 제한은 없습니다. 다만 기기 메모리를 쓰므로 스마트폰에서는 한 번에 30장 정도로 나눠 하는 것이 안정적입니다."),
         ("사진의 위치 정보(EXIF)도 지워지나요?", "네. 다시 그려서 저장하기 때문에 촬영 위치나 기기 정보 같은 메타데이터가 함께 빠집니다. 개인정보 보호에도 도움이 됩니다."),
         ("용량이 오히려 커졌습니다.", "이미 많이 압축된 이미지나 PNG로 저장할 때 생길 수 있습니다. 같은 형식·크기에서 결과가 더 크면 원본을 그대로 돌려 드립니다. WebP나 '더 작게'를 골라 보세요.")],
)

RESIZE = dict(
    slug="resize", path="/tools/image-resize/", short="사진 크기 바꾸기", blurb="증명사진·프로필 픽셀·비율 맞추기",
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

CONVERT = dict(
    slug="convert", path="/tools/image-convert/", short="사진 형식 바꾸기", blurb="HEIC·PNG·WebP를 JPG로",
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
<h2>실제 예: 아이폰 사진을 회사 PC에서 쓰기</h2>
<p>아이폰으로 찍은 영수증 사진 5장(IMG_0412.HEIC …)을 경비 정산 시스템에 올리려는데 "jpg, png만 가능"이라고 나올 때입니다. 5장을 한꺼번에 넣고 JPG를 고른 뒤 '모두 저장'을 누르면 IMG_0412.jpg처럼 이름은 그대로, 확장자만 바뀐 파일 5개가 생깁니다. 화면 캡처(PNG)를 문서에 붙였더니 파일이 너무 크다면 JPG로 바꾸는 것만으로 용량이 몇 분의 일로 줄기도 합니다. 글자가 많은 캡처는 JPG에서 글자 가장자리가 조금 번질 수 있으니 PNG로 두는 편이 낫습니다.</p>
<h2>정말 올라가지 않는지 직접 확인하기</h2>
<p>파일을 하나 넣어 HEIC라면 변환 프로그램을 받은 뒤, 휴대폰을 <b>비행기 모드</b>로 바꾸거나 PC의 인터넷을 끊고 '저장'을 눌러 보세요. 인터넷 없이도 끝까지 됩니다. 처리가 모두 이 기기의 브라우저 안에서 일어나기 때문입니다. 회사 보안 규정 때문에 외부 사이트에 서류를 올릴 수 없을 때도 이 방법으로 확인하고 쓰면 됩니다.</p>
<p>용량을 정해진 크기 아래로 줄여야 한다면 <a href="/tools/image-compress/">이미지 압축</a>에서 목표 용량을 고르세요.</p>
""",
    faq=[("사진이 서버로 올라가나요?", "아니요. 변환은 브라우저 안에서 이루어지고 사진은 어디로도 전송되지 않습니다. HEIC 변환 프로그램도 내려받아 기기에서 실행됩니다."),
         ("움직이는 GIF도 바뀌나요?", "GIF는 첫 장면만 정지 사진으로 바뀝니다. 움짤로 만들려면 동영상 → GIF 도구를 쓰세요."),
         ("화질이 떨어지나요?", "크기(픽셀)는 원본 그대로이고, JPG·WebP는 화질 92%로 저장해 눈으로 보기에 차이가 거의 없습니다. PNG는 손실이 없습니다.")],
)

PDF = dict(
    slug="pdf", path="/tools/pdf-merge/", short="PDF 합치기", blurb="여러 PDF를 하나로, 순서 조절",
    title="PDF 합치기 – 여러 PDF를 한 파일로, 업로드 없이",
    h1="PDF 합치기",
    desc="여러 개의 PDF를 원하는 순서대로 하나의 파일로 합칩니다. 설치·회원가입 없이 무료, 파일은 서버로 보내지 않고 내 기기에서 처리해 안전합니다.",
    lead="PDF 여러 개를 순서대로 놓고 하나로 합칩니다. <b>파일은 서버로 올라가지 않습니다.</b>",
    og_big="PDF 합치기", og_small="순서 바꾸기 · 업로드 없이 내 기기에서",
    scripts=["imgload.js", "pdf.js"],
    ui=(DROP.format(t="📄 PDF나 사진을 선택하거나 끌어 놓으세요", s="여러 개 가능 · 사진(JPG·PNG)은 A4 한 쪽으로 들어갑니다", a='accept="application/pdf,.pdf,image/*" multiple')
        + '<ul class="files" id="list"></ul><div class="btns"><button class="btn" id="go" disabled></button></div>'
        + '<p class="note" id="msg" role="status" style="font-weight:600"></p>'),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>합칠 PDF 파일이나 사진을 모두 고릅니다. 나중에 더 추가할 수도 있습니다. 사진은 한 장만 넣어도 PDF로 만들 수 있습니다.</li>
<li>↑ ↓ 버튼으로 순서를 정합니다. 위에 있는 파일이 앞쪽 페이지가 됩니다.</li>
<li>'합치기'를 누르면 <b>merged.pdf</b> 파일이 저장됩니다.</li>
</ol>
<h2>이럴 때 씁니다</h2>
<ul>
<li>회사·학교·관공서에 서류를 <b>파일 하나로</b> 제출하라고 할 때 (재직증명서 + 경력증명서 + 자격증 사본)</li>
<li>스캔한 문서가 장마다 따로 저장됐을 때</li>
<li>보고서 본문과 부록을 하나로 묶을 때</li>
</ul>
<h2>안전한가요?</h2>
<p>합치는 작업은 공개 라이브러리(pdf-lib)를 이용해 <b>브라우저 안에서</b> 이루어집니다. 주민등록번호가 들어간 서류도 어디로도 전송되지 않습니다. 처음 파일을 넣을 때 프로그램을 한 번 내려받으므로 잠깐 기다릴 수 있습니다.</p>
<h2>실제 예: 입사 서류 한 파일로 내기</h2>
<p>채용 사이트가 "증빙 서류를 PDF 하나로 올려 주세요"라고 할 때 흔히 이렇게 합니다.</p>
<ol><li>정부24·학교에서 받은 졸업증명서(PDF 2쪽), 전 직장 경력증명서(PDF 1쪽), 휴대폰으로 찍은 자격증 사진(JPG 1장)을 한꺼번에 넣습니다.</li>
<li>요청한 순서대로 ↑ ↓로 맞춥니다. 사진은 A4 한 쪽 가운데에 들어갑니다.</li>
<li>합치면 4쪽짜리 merged.pdf 하나가 됩니다. 파일 이름을 '홍길동_증빙서류.pdf'처럼 바꿔 올리면 담당자가 찾기 쉽습니다.</li></ol>
<p>올리는 곳에 용량 제한이 있는데 사진이 많아 파일이 크다면, 먼저 <a href="/tools/image-compress/">이미지 압축</a>으로 사진 용량을 줄인 뒤 합치세요. PDF 쪽 자체는 합칠 때 다시 압축되지 않아 크기가 원본 합과 거의 같습니다.</p>
<h2>정말 올라가지 않는지 직접 확인하기</h2>
<p>파일을 하나 넣어 프로그램을 받은 뒤, 휴대폰을 <b>비행기 모드</b>로 바꾸거나 PC의 인터넷을 끊고 '합치기'를 눌러 보세요. 인터넷 없이도 끝까지 됩니다. 처리가 모두 이 기기의 브라우저 안에서 일어나기 때문입니다. 회사 보안 규정 때문에 외부 사이트에 서류를 올릴 수 없을 때도 이 방법으로 확인하고 쓰면 됩니다.</p>
<p class="note">암호가 걸린 PDF는 먼저 암호를 풀어야 합니다. 일부 양식(입력 칸) 기능은 합친 뒤 동작하지 않을 수 있습니다.</p>
""",
    faq=[("파일 크기나 개수 제한이 있나요?", "정해진 제한은 없지만 기기 메모리를 사용합니다. 스마트폰에서는 합계 200MB 이하를 권합니다."),
         ("사진(JPG)을 PDF로 합칠 수도 있나요?", "네. JPG·PNG 사진을 PDF와 함께 넣으면 사진 한 장이 A4 한 쪽이 되어 순서대로 들어갑니다. 가로 사진은 가로 A4로 들어가고, 사진 한 장만 넣어 PDF로 만들 수도 있습니다."),
         ("합친 PDF의 화질이 떨어지나요?", "아니요. 페이지를 그대로 옮겨 붙이기 때문에 화질과 글자는 원본과 같습니다.")],
)

PDFSPLIT = dict(
    slug="pdfsplit", path="/tools/pdf-split/", short="PDF 나누기", blurb="필요한 쪽만 저장, 쪽 빼기",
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
<h2>실제 예: 통장 사본만 따로 내기</h2>
<p>은행 앱에서 받은 '계좌 개설 서류' PDF가 10쪽인데 회사가 통장 사본(3쪽)만 달라고 할 때입니다. '필요한 쪽만'을 고르고 3을 적어 저장하면 1쪽짜리 PDF가 생깁니다. 반대로 서명 쪽(10쪽)만 빼고 보내려면 '쪽 빼기'에서 10을 고릅니다. 주민등록번호 뒷자리가 보이는 쪽을 빼고 보내는 데도 같은 방법을 씁니다.</p>
<h2>정말 올라가지 않는지 직접 확인하기</h2>
<p>PDF를 하나 열어 쪽 번호가 보인 뒤, 휴대폰을 <b>비행기 모드</b>로 바꾸거나 PC의 인터넷을 끊고 '저장'을 눌러 보세요. 인터넷 없이도 끝까지 됩니다. 처리가 모두 이 기기의 브라우저 안에서 일어나기 때문입니다. 회사 보안 규정 때문에 외부 사이트에 서류를 올릴 수 없을 때도 이 방법으로 확인하고 쓰면 됩니다.</p>
<p>다시 하나로 묶을 때는 <a href="/tools/pdf-merge/">PDF 합치기</a>를 쓰세요. 나누기는 공개 라이브러리(pdf-lib)로 브라우저 안에서 이루어져, 서류가 어디로도 전송되지 않습니다.</p>
""",
    faq=[("나눈 PDF의 화질이 떨어지나요?", "아니요. 쪽을 그대로 옮겨 담기 때문에 글자와 그림은 원본과 같습니다."),
         ("암호가 걸린 PDF도 되나요?", "열 때 암호가 필요한 PDF는 먼저 암호를 풀어야 합니다. 열람은 되지만 편집이 막힌 PDF도 나누지 못할 수 있습니다."),
         ("한 쪽씩 나눌 때 파일이 많아요.", "쪽마다 파일 하나가 저장됩니다. 브라우저가 '여러 파일 다운로드'를 허용할지 물으면 허용을 누르세요. 필요한 쪽만 모으려면 '필요한 쪽만'이 편합니다.")],
)

GIF = dict(
    slug="gif", path="/tools/video-to-gif/", short="동영상 → GIF", blurb="영상 구간을 움짤 GIF로",
    title="동영상 GIF 변환 – MP4·MOV를 움짤로 만들기",
    h1="동영상을 GIF로 바꾸기",
    desc="MP4, MOV, WebM 영상의 원하는 구간을 고화질 GIF 움짤로 바꿉니다. 시작 시간, 길이, 크기, 프레임을 조절할 수 있고 변환 후 파일은 바로 삭제됩니다.",
    lead="영상에서 원하는 장면을 골라 <b>움짤(GIF)</b>로 만듭니다. 최대 15초, 50MB까지.",
    og_big="동영상 → GIF 변환", og_small="MP4 · MOV · WebM을 움짤로",
    scripts=["gif.js"],
    ui=(DROP.format(t="🎬 동영상을 선택하거나 끌어 놓으세요", s="MP4·MOV·WebM · 50MB까지", a='accept="video/*"')
        + '<div id="opts" hidden style="margin-top:16px"><video id="vid" controls playsinline muted style="width:100%;border-radius:12px;background:#000;max-height:360px"></video>'
          '<p class="note" style="margin-top:4px"><span id="fname"></span> · <span id="len"></span></p>'
          '<div class="row2"><div class="field"><label for="st">시작 (초)</label><div class="inp"><input id="st" inputmode="decimal" value="0"></div>'
          '<button type="button" class="chip" id="here" style="margin-top:8px">지금 화면에서 시작</button></div>'
          '<div class="field"><label for="du">길이</label><div class="inp"><select id="du"><option value="2">2초</option><option value="3" selected>3초</option><option value="5">5초</option><option value="8">8초</option><option value="10">10초</option><option value="15">15초</option></select></div></div></div>'
          '<div class="row2"><div class="field"><label for="wd">가로 크기</label><div class="inp"><select id="wd"><option value="320">320px (가벼움)</option><option value="480" selected>480px (추천)</option><option value="640">640px (선명)</option></select></div></div>'
          '<div class="field"><label for="fps">초당 프레임</label><div class="inp"><select id="fps"><option value="10">10 (가벼움)</option><option value="15" selected>15 (추천)</option><option value="20">20 (부드러움)</option></select></div></div></div>'
          '<button class="btn block" id="go">GIF 만들기</button>'
          '<div class="prog" id="prog" hidden><i></i></div></div>'
        + '<p class="note" id="msg" role="status" style="font-weight:600"></p>'
        + '<div id="out" hidden class="result" style="text-align:center"><img id="gif" alt="만든 GIF 미리보기" style="border-radius:10px;max-height:360px">'
          '<div class="sub">GIF 크기 <b id="gsize"></b></div><div class="btns"><button class="btn" id="save">GIF 저장</button></div></div>'),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>동영상을 고르면 아래에서 미리 볼 수 있습니다.</li>
<li>원하는 장면에서 멈추고 <b>'지금 화면에서 시작'</b>을 누르면 시작 시간이 맞춰집니다.</li>
<li>길이·크기·프레임을 고르고 'GIF 만들기'를 누르세요. 보통 몇 초 안에 완성됩니다.</li>
</ol>
<h2>GIF 용량을 줄이는 요령</h2>
<p>GIF는 오래된 형식이라 같은 영상이라도 MP4보다 훨씬 큽니다. 카카오톡·커뮤니티에 올릴 때 용량 제한에 걸린다면 아래 순서로 줄여 보세요.</p>
<ul>
<li><b>길이</b>를 줄이는 것이 가장 효과가 큽니다. 움짤은 2~3초면 충분합니다.</li>
<li><b>가로 크기</b>를 480px → 320px로 줄이면 용량이 절반 이하가 됩니다.</li>
<li><b>프레임</b>을 15 → 10으로 낮추면 약간 끊겨 보이지만 용량이 30% 정도 줄어듭니다.</li>
</ul>
<h2>화질을 위해 한 일</h2>
<p>GIF는 한 장면에 256색까지만 쓸 수 있습니다. 매일툴은 영상마다 가장 잘 어울리는 색상표를 따로 만들어(팔레트 생성) 색이 뭉개지거나 띠가 생기는 현상을 줄였습니다.</p>
<h2>영상은 어떻게 처리되나요?</h2>
<p>GIF 변환은 무거운 작업이라 휴대폰 대신 매일툴 서버가 처리합니다. 올린 영상과 만든 GIF는 <b>변환이 끝나는 즉시 서버에서 삭제</b>되며, 따로 보관하거나 다른 곳에 쓰지 않습니다.</p>
""",
    faq=[("소리도 들어가나요?", "GIF 형식은 소리를 담을 수 없습니다. 소리가 필요하면 MP4 그대로 공유하세요."),
         ("15초보다 긴 GIF는 못 만드나요?", "서버 부담과 파일 크기 때문에 15초까지만 지원합니다. 15초짜리 GIF도 이미 수십 MB가 될 수 있어 대부분의 메신저에서 올리기 어렵습니다."),
         ("아이폰으로 찍은 영상도 되나요?", "네. 아이폰 MOV(HEVC) 영상도 변환됩니다. 사진 앱에서 바로 고를 수 있습니다.")],
)


def _tf(id_, label, ph="", mode="text", max_=60, hint=False):
    """견적서 글자 칸 (id는 assets/quote.js가 q-<id>로 찾음)"""
    h = f'<div class="hint qt-warn" id="q-{id_}-h" role="status"></div>' if hint else ""
    return (f'<div class="field" id="f-{id_}"><label for="q-{id_}">{label}</label><div class="inp">'
            f'<input id="q-{id_}" class="qt-in" inputmode="{mode}" maxlength="{max_}" autocomplete="off" placeholder="{ph}"></div>{h}</div>')

QUOTE = dict(
    slug="quote", path="/tools/quote/", short="견적서·거래명세서", blurb="품목만 넣으면 합계·부가세, PDF 저장",
    title="견적서·거래명세서 만들기 – 부가세 자동 계산, PDF 저장·인쇄",
    h1="견적서 · 거래명세서 만들기",
    desc="품목·수량·단가만 넣으면 공급가액·부가세·합계와 한글 금액(일금 ○○원정)을 계산해 A4 견적서나 거래명세서로 만들어 줍니다. PDF 저장·인쇄 무료, 입력한 정보는 서버로 보내지 않고 이 기기에만 남습니다.",
    lead="품목과 단가를 넣으면 <b>합계·부가세를 계산한 A4 문서</b>가 바로 만들어집니다. 입력한 정보는 서버로 보내지 않습니다.",
    og_big="견적서·거래명세서", og_small="부가세 자동 계산 · PDF 저장 · 업로드 없이",
    scripts=["quote.js"],
    ui=(seg("q-kind", [("q", "견적서"), ("t", "거래명세서")], "만들 문서")
        + '<h2 class="sub-h" id="q-to-h">받는 곳</h2>'
        + '<div class="row2">' + _tf("to-n", "상호 또는 이름", "예: 한빛상사") + _tf("to-p", "담당자 (선택)", "예: 김민수 과장") + '</div>'
        + '<div class="row2">' + _tf("to-t", "연락처 (선택)", "예: 02-123-4567", "tel", 30) + _tf("to-b", "사업자등록번호 (선택)", "000-00-00000", "numeric", 12, True) + '</div>'
        + '<h2 class="sub-h">품목</h2>'
        + '<div class="qt-head" aria-hidden="true"><span></span><span>품명</span><span>규격</span><span>수량</span><span>단가</span><span></span><span></span></div>'
        + '<ol class="qt-rows" id="q-rows"></ol>'
        + '<div class="btns qt-btns"><button type="button" class="btn ghost" id="q-add">품목 추가</button></div>'
        + seg("q-tax", [("ex", "부가세 별도"), ("in", "단가에 포함"), ("none", "부가세 없음")], "부가세")
        + result("합계 금액")
        + '<h2 class="sub-h">내 정보 (공급자)</h2>'
        + '<p class="hint qt-note">한 번 넣으면 이 기기에 남아 다음 문서에도 그대로 나옵니다.</p>'
        + '<div class="row2">' + _tf("me-n", "상호", "예: 매일디자인") + _tf("me-p", "대표자", "예: 홍길동", max_=30) + '</div>'
        + '<div class="row2">' + _tf("me-b", "사업자등록번호", "000-00-00000", "numeric", 12, True) + _tf("me-t", "연락처", "예: 010-1234-5678", "tel", 30) + '</div>'
        + _tf("me-a", "주소", "예: 서울시 중구 세종대로 1", max_=80)
        + _tf("me-c", "업태·종목 (선택)", "예: 서비스 / 디자인")
        + '<h2 class="sub-h">날짜와 비고</h2>'
        + '<div class="row2">' + date_field("q-date", "견적일") + _tf("no", "문서 번호 (선택)", "예: 2026-001", max_=30) + '</div>'
        + _tf("valid", "유효기간", "예: 견적일로부터 30일", max_=40)
        + '<div class="field"><label for="q-memo">비고 (선택)</label><div class="inp"><textarea id="q-memo" maxlength="600" rows="3" '
          'placeholder="예: 입금 계좌 ○○은행 000-000-000000 (예금주 홍길동), 납기 계약 후 2주"></textarea></div></div>'
        + '<h2 class="sub-h">미리보기 <small class="qt-pages" id="q-pages"></small></h2>'
        + '<div class="qt-pv" id="q-pv"></div>'
        + '<div class="btns qt-save"><button type="button" class="btn" id="q-go">견적서 PDF 저장</button><button type="button" class="btn ghost" id="q-print">인쇄</button></div>'
        + '<p class="note" id="q-msg" role="status" style="font-weight:600"></p>'
        + '<p class="hint qt-note">입력한 내용은 이 기기(브라우저)에만 저장되고 서버로 보내지 않습니다. 여럿이 함께 쓰는 컴퓨터라면 다 쓴 뒤 지워 주세요.</p>'
        + '<div class="btns qt-reset"><button type="button" class="linkbtn" id="q-new">새 문서 쓰기</button><button type="button" class="linkbtn" id="q-wipe">저장된 정보 모두 지우기</button></div>'),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>위에서 <b>견적서</b>인지 <b>거래명세서</b>인지 고릅니다. 같은 입력으로 두 문서를 오갈 수 있어, 견적을 낸 뒤 납품할 때 거래명세서로 바꿔 저장하면 됩니다.</li>
<li>받는 곳과 품목(품명·규격·수량·단가)을 넣습니다. 품목은 100개까지 넣을 수 있고, 한 쪽을 넘으면 A4 여러 쪽으로 이어집니다.</li>
<li>단가가 부가세를 뺀 값인지(별도), 부가세가 들어 있는 값인지(포함), 부가세가 없는 거래인지 고릅니다.</li>
<li>내 정보(공급자)는 한 번만 넣으면 다음에도 그대로 남습니다.</li>
<li>미리보기를 확인하고 <b>PDF 저장</b>이나 <b>인쇄</b>를 누릅니다.</li>
</ol>
<h2>견적서와 거래명세서는 무엇이 다른가요?</h2>
<div class="tscroll"><table><tr><th></th><th>견적서</th><th>거래명세서</th></tr>
<tr><td>언제</td><td>거래하기 <b>전</b>, 가격을 알려 줄 때</td><td>물건·서비스를 <b>넘겨줄 때</b></td></tr>
<tr><td>목적</td><td>"이 조건이면 이 값입니다"라는 제안</td><td>"이만큼 넘겨드렸습니다"라는 확인</td></tr>
<tr><td>꼭 넣을 것</td><td>유효기간, 부가세 포함 여부</td><td>거래일, 받은 사람 확인(인수자 서명)</td></tr>
<tr><td>그 뒤</td><td>상대가 받아들이면 계약·발주로 이어짐</td><td>보통 이 내용대로 세금계산서를 발행하고 대금을 받음</td></tr>
</table></div>
<p>두 문서 모두 법으로 정해진 양식은 없습니다. 그래서 회사마다 모양이 다르지만, 들어가는 내용은 거의 같습니다: 공급자와 받는 곳, 품목·수량·단가, 공급가액·부가세·합계입니다. 이 페이지는 그 내용을 한 번 입력해 두 문서로 쓸 수 있게 만든 것입니다.</p>
<h2>견적서를 쓸 때 다툼을 줄이는 세 가지</h2>
<ul>
<li><b>부가세 포함인지 별도인지 적습니다.</b> "500만 원"이 부가세 별도라면 실제 받을 돈은 550만 원입니다. 이 문서는 합계 칸 옆에 '부가세 포함'을 적고, 공급가액과 세액을 줄마다 나눠 보여 줍니다.</li>
<li><b>유효기간을 둡니다.</b> 재료비·인건비가 바뀌면 예전 견적대로 해 달라는 요청을 받기 쉽습니다. 보통 "견적일로부터 30일"처럼 씁니다.</li>
<li><b>품목을 나눠 적습니다.</b> "홈페이지 제작 일식"보다 "디자인 / 개발 / 유지보수 3개월"처럼 나누면, 상대가 일부만 빼 달라고 할 때 다시 계산하기 쉽습니다.</li>
</ul>
<h2>거래명세서와 세금계산서는 다릅니다</h2>
<p>거래명세서는 무엇을 얼마에 넘겼는지 확인하는 문서이고, <b>세금계산서</b>는 부가가치세 신고에 쓰는 법정 증빙입니다. 세금계산서는 홈택스나 전자세금계산서 서비스에서 따로 발행해야 하며, 이 페이지에서 만든 문서가 세금계산서를 대신하지는 않습니다. 거래명세서는 보통 두 장을 만들어 공급자와 받는 곳이 한 장씩 보관하고, 받는 쪽이 '인수자' 칸에 서명해 물건을 받았다는 것을 남깁니다.</p>
<h2>부가세는 이렇게 계산합니다</h2>
<div class="tscroll"><table><tr><th>고른 것</th><th>공급가액</th><th>세액</th><th>예: 수량 3 × 단가 110,000원</th></tr>
<tr><td>부가세 별도</td><td>수량 × 단가</td><td>공급가액의 10%, 원 미만 버림</td><td>330,000 + 33,000 = <b>363,000원</b></td></tr>
<tr><td>단가에 포함</td><td>금액 ÷ 1.1, 원 단위 반올림</td><td>금액 − 공급가액</td><td>300,000 + 30,000 = <b>330,000원</b></td></tr>
<tr><td>부가세 없음</td><td>수량 × 단가</td><td>0원</td><td><b>330,000원</b></td></tr>
</table></div>
<p>세액은 품목 줄마다 계산한 뒤 더합니다. 그래서 합계 공급가액의 10%와 1~2원 차이가 날 수 있는데, 거래명세서는 줄마다 세액을 적는 경우가 많아 이 방식을 따랐습니다. 금액 하나만 나눠 보고 싶다면 <a href="/calc/vat/">부가세 계산기</a>가 더 빠릅니다.</p>
<h2>합계를 한글로 쓰는 이유</h2>
<p>문서 위쪽의 "일금 일백삼십칠만오천원정"은 숫자 앞에 0이나 1을 덧붙여 금액을 바꾸는 일을 막기 위한 오래된 관습입니다. 그래서 '십·백·천' 앞에도 '일'을 붙여 씁니다(일십, 일백). 이 페이지는 숫자 합계와 한글 금액을 함께 적습니다.</p>
<h2>입력한 정보는 어디에 남나요?</h2>
<p>상호·사업자등록번호·금액은 거래처에 따라 민감한 정보입니다. 이 페이지는 문서를 <b>브라우저 안에서 그림으로 그려</b> PDF로 묶기 때문에, 입력한 내용이 매일툴 서버나 다른 곳으로 가지 않습니다. 다음에 다시 쓰기 편하도록 이 기기의 브라우저 저장소에만 남겨 두며, '저장된 정보 모두 지우기'를 누르면 바로 사라집니다. PDF를 처음 만들 때 공개 라이브러리(pdf-lib)를 한 번 내려받습니다.</p>
""",
    faq=[("도장(직인)은 어떻게 찍나요?", "대표자 칸 옆에 '(인)' 자리가 있습니다. 인쇄한 뒤 그 자리에 도장을 찍거나, PDF를 전자 서명 앱에서 열어 도장 그림을 얹으면 됩니다."),
         ("휴대폰 카카오톡 안에서 열었더니 저장이 안 돼요.", "카카오톡·인스타그램 같은 앱 안의 브라우저는 파일 저장이나 인쇄를 막는 경우가 있습니다. 오른쪽 위 메뉴에서 '다른 브라우저로 열기'를 누른 뒤 다시 저장하세요. 입력한 내용은 기기마다 따로 저장되므로 새 브라우저에서 다시 넣어야 할 수 있습니다."),
         ("PDF에서 글자를 복사할 수 있나요?", "문서를 그림으로 그려 PDF에 넣기 때문에 글자를 선택해 복사할 수는 없습니다. 그 대신 글꼴 파일을 따로 받지 않아도 어느 기기에서나 같은 모양으로 저장되고 인쇄됩니다."),
         ("간이과세자나 면세 사업자는 어떻게 하나요?", "부가세를 따로 받지 않는 거래라면 '부가세 없음'을 고르세요. 합계 칸에 '(부가세 없음)'이 적히고 세액 칸이 빠집니다."),
         ("엑셀 양식과 무엇이 다른가요?", "엑셀 프로그램 없이 휴대폰에서도 바로 쓸 수 있고, 합계·부가세·한글 금액을 따로 계산하지 않아도 됩니다. 품목이 많으면 쪽이 저절로 나뉘고, 내 정보가 기기에 남아 다음 문서는 받는 곳과 품목만 바꾸면 됩니다.")],
)
