"""계산기 › 날짜·생활 계산: 만 나이, D-day, 주휴수당, 퍼센트, 더치페이, 단위 변환, 평수, BMI, 연차,
그리고 애드센스 승인 뒤 공개하는 학점·전기요금·주유비·수면 시간. 문체: 합니다/입니다"""
from pages.ui import SHARE, date_field, money_field, num_field, result, seg, stepper


AGE = dict(
    slug="age", path="/calc/age/", short="만 나이", icon="🎂", blurb="생년월일로 만 나이·띠·다음 생일",
    title="만 나이 계산기 – 생년월일로 만 나이·연 나이 확인",
    h1="만 나이 계산기",
    desc="생년월일을 넣으면 만 나이, 연 나이, 세는 나이와 다음 생일까지 남은 날, 띠, 별자리를 바로 계산합니다. 2023년 만 나이 통일법 기준입니다.",
    lead="생년월일만 넣으면 <b>만 나이</b>와 다음 생일까지 남은 날을 계산합니다.",
    og_big="만 나이 계산기", og_small="생년월일로 만 나이 · 연 나이 · 띠",
    scripts=["age.js"],
    ui=('<div class="row2">' + date_field("birth", "생년월일") + date_field("base", "기준일 (오늘)") + '</div>'
        + '<div class="result" id="out" hidden><div class="k">기준일 현재</div><div class="big" id="big"></div><div class="sub" id="sub"></div><div class="lines" id="lines"></div></div>' + SHARE),
    content="""
<h2>만 나이는 이렇게 셉니다</h2>
<p>태어난 날을 0세로 시작해 <b>생일이 지날 때마다 1세씩</b> 더합니다. 올해 생일이 아직 오지 않았다면 '올해 − 태어난 해 − 1', 지났다면 '올해 − 태어난 해'입니다.</p>
<h2>2023년부터 나이는 '만 나이'로 통일</h2>
<p>2023년 6월 28일부터 시행된 민법·행정기본법 개정으로, 법령·계약·공문서에서 나이는 특별한 규정이 없으면 <b>만 나이</b>로 셉니다. 병원, 보험, 계약서에 적는 나이도 모두 만 나이입니다.</p>
<p>다만 <b>청소년보호법(술·담배 구매)</b>, 병역법, 초등학교 입학처럼 '연 나이'(현재 연도 − 출생 연도)를 쓰는 법도 남아 있습니다. 예를 들어 술·담배는 만 19세가 아니라 <b>19세가 되는 해의 1월 1일부터</b> 살 수 있습니다.</p>
<h2>세 가지 나이 비교</h2>
<div class="tscroll"><table><tr><th>구분</th><th>계산 방법</th><th>쓰이는 곳</th></tr>
<tr><td>만 나이</td><td>생일마다 +1</td><td>대부분의 법령, 공문서, 계약</td></tr>
<tr><td>연 나이</td><td>현재 연도 − 출생 연도</td><td>청소년보호법, 병역법</td></tr>
<tr><td>세는 나이</td><td>태어나면 1세, 1월 1일마다 +1</td><td>예전 일상 표현</td></tr></table></div>
<p class="note">띠는 양력 1월 1일이 아니라 설날(또는 입춘)을 기준으로 바뀐다고 보는 경우가 많습니다. 1~2월생은 띠가 한 해 앞일 수 있습니다.</p>
""",
    faq=[("만 나이로 바뀌면 술·담배는 언제부터 살 수 있나요?", "청소년보호법은 연 나이를 그대로 씁니다. 그래서 생일과 관계없이 19세가 되는 해의 1월 1일부터 살 수 있습니다."),
         ("2월 29일생은 생일을 언제로 보나요?", "평년에는 생일이 없어서, 민법상 나이는 3월 1일 0시에 한 살 늘어난다고 봅니다. 이 계산기도 평년에는 3월 1일을 다음 생일로 계산합니다."),
         ("초등학교 입학 나이는 어떻게 정하나요?", "초·중등교육법에 따라 만 6세가 된 날이 속한 해의 다음 해 3월 1일에 입학합니다. 결국 출생 연도를 기준으로 정해집니다.")],
)

DDAY = dict(
    slug="dday", path="/calc/dday/", short="D-day·날짜 계산", icon="📅", blurb="디데이, 100일, 두 날짜 사이 일수",
    title="D-day 계산기 – 디데이, 100일·기념일, 날짜 사이 일수 계산",
    h1="D-day · 날짜 계산기",
    desc="시험·여행 디데이, 만난 지 100일·1주년 같은 기념일, 오늘부터 며칠 뒤 날짜, 두 날짜 사이의 일수를 한 번에 계산합니다.",
    lead="디데이, 기념일, 며칠 뒤 날짜, 두 날짜 사이 일수를 <b>한 화면에서</b> 계산합니다.",
    og_big="D-day · 날짜 계산기", og_small="디데이 · 100일 기념일 · 날짜 사이 일수",
    scripts=["dday.js"],
    ui=(seg("mode", [("dday", "디데이"), ("anniv", "기념일"), ("add", "며칠 뒤"), ("diff", "날짜 사이")])
        + '<div class="row2">' + date_field("d1", "오늘 (기준일)") + date_field("d2", "목표일") + '</div>'
        + '<div class="chips dd-picks" id="picks" role="group" aria-label="자주 찾는 날"></div>'
        + '<div class="field" id="f-n"><label for="n">더할 일수</label><div class="inp"><input id="n" class="has-unit" inputmode="numeric" value="100"><span class="unit">일</span></div>'
          '<div class="chips"><button class="chip" data-n="7">7일</button><button class="chip" data-n="30">30일</button><button class="chip" data-n="100">100일</button><button class="chip" data-n="365">365일</button><button class="chip" data-n="1000">1000일</button></div></div>'
        + '<div class="field" id="f-biz"><label style="display:flex;align-items:center;gap:8px;font-weight:600;color:var(--sub)"><input type="checkbox" id="biz" style="width:20px;height:20px;accent-color:var(--pri)"> 영업일로 세기 (주말·공휴일 빼고)</label></div>'
        + '<div class="field" id="f-inc"><label style="display:flex;align-items:center;gap:8px;font-weight:600;color:var(--sub)"><input type="checkbox" id="inc" style="width:20px;height:20px;accent-color:var(--pri)"> 시작일을 1일로 셈 (기념일 방식)</label></div>'
        + '<div class="result" id="out" hidden><div class="k">결과</div><div class="big" id="big"></div><div class="sub" id="sub"></div></div>'
        + '<ul class="list" id="lst" hidden></ul>' + SHARE.replace('</div>', '<button class="btn ghost" id="ics" type="button" hidden>캘린더에 추가</button></div>')),
    content="""
<h2>네 가지 계산</h2>
<ul>
<li><b>디데이</b>: 시험, 여행, 전역일까지 며칠 남았는지 D-숫자로 보여 줍니다. 지난 날짜는 D+로 표시합니다. 수능·설날·추석·크리스마스는 버튼 한 번으로 고를 수 있습니다.</li>
<li><b>기념일</b>: 처음 만난 날을 넣으면 오늘이 며칠째인지, 100일·200일·1주년이 언제인지 목록으로 보여 줍니다.</li>
<li><b>며칠 뒤</b>: 기준일에서 정해진 일수가 지난 날짜를 구합니다. 음수를 넣으면 며칠 전입니다.</li>
<li><b>날짜 사이</b>: 두 날짜가 며칠 차이인지 일·주·개월·년으로 보여 주고, 주말과 공휴일을 뺀 <b>영업일 수</b>도 함께 셉니다.</li>
<li><b>영업일로 세기</b>: '며칠 뒤'에서 켜면 주말과 공휴일을 건너뛰고 셉니다. 영업일 기준 7일 뒤 같은 마감일을 구할 때 씁니다. 공휴일은 2026~2027년 관공서 공휴일(대체공휴일·선거일 포함)을 반영합니다.</li>
</ul>
<h2>'시작일을 1일로 셈'은 언제 켜나요?</h2>
<p>연인 기념일이나 아기 태어난 날처럼 <b>첫날을 1일째로 세는 경우</b>에 켭니다. 예를 들어 1월 1일에 사귀기 시작했다면 100일은 4월 10일(평년 기준)입니다. 계약 기간이나 시험 디데이처럼 하루 차이를 세는 경우에는 끕니다.</p>
<p>기념일 계산은 이 옵션을 켠 상태가 기본에 가깝습니다. 기념일 탭에서 체크하면 목록이 함께 바뀝니다.</p>
<h2>날짜 계산이 헷갈리는 경우</h2>
<ul>
<li>'3일 뒤'는 오늘이 1일이면 4일입니다. 반면 '3일째'는 오늘을 1일째로 세면 3일입니다.</li>
<li>개월 수는 달마다 일수가 달라서 평균 30.44일로 나눈 근삿값입니다.</li>
<li>윤년(2월 29일)도 자동으로 반영됩니다.</li>
</ul>
""",
    faq=[("만난 지 100일은 어떻게 계산하나요?", "만난 날을 1일째로 세어 99일을 더한 날이 100일입니다. 기념일 탭에서 '시작일을 1일로 셈'을 켜면 이 방식으로 계산합니다."),
         ("전역일·수능 디데이도 되나요?", "네. 디데이 탭의 목표일에 날짜를 넣으면 남은 날을 보여 줍니다. 주소가 그대로 저장되니 즐겨찾기해 두면 매일 확인할 수 있습니다."),
         ("결과를 저장할 수 있나요?", "입력한 날짜가 주소(URL)에 담깁니다. '결과 공유'로 링크를 보내거나 즐겨찾기하면 다음에도 같은 계산이 열립니다.")],
)

WAGE = dict(
    slug="wage", path="/calc/wage/", short="시급·주휴수당", icon="⏱️", blurb="알바 시급으로 주급·월급 계산",
    title="주휴수당 계산기 – 2026·2027 최저시급으로 알바 월급 계산",
    h1="시급 · 주휴수당 계산기",
    desc="시급과 근무 시간을 넣으면 주휴수당을 포함한 주급과 월급을 계산합니다. 2026년 최저시급 10,320원, 2027년 10,700원 기준이며 3.3% 공제 후 금액도 볼 수 있습니다.",
    lead="시급과 근무 시간만 넣으면 <b>주휴수당</b>을 포함한 주급과 월급을 계산합니다.",
    og_big="주휴수당 계산기", og_small="2027 최저시급 10,700원 · 알바 월급",
    scripts=["wage.js"],
    ui=(money_field("wage", "시급", value="10320",
                    extra='<div class="chips"><button class="chip" data-w="10320">2026 최저 10,320원</button><button class="chip" data-w="10700">2027 최저 10,700원</button></div>')
        + '<div class="row2">' + num_field("hrs", "하루 근무시간", "시간", "8") + stepper("days", "주 근무일수", 5) + '</div>'
        + seg("tax", [("0", "공제 없음"), ("33", "3.3% 공제")], "세금")
        + '<div class="warn" id="low" hidden>2026년 최저시급(10,320원)보다 낮습니다. 수습 3개월 감액(90%) 등 예외가 아니라면 최저임금법 위반일 수 있습니다.</div>'
        + result()
        + '<h2 class="sub-h">받는 월급을 시급으로 바꾸면 얼마일까요?</h2>'
        + money_field("mpay", "받는 월급 (세전, 주휴수당 포함)", value="2156880")
        + '<p class="cap-out" id="mpay-out" role="status"></p>'),
    content="""
<h2>주휴수당이란?</h2>
<p>1주 동안 정해진 근무일을 모두 나온 근로자에게 <b>하루치 임금을 유급휴일 수당으로</b> 더 주는 제도입니다(근로기준법 제55조). 아르바이트도 조건을 채우면 똑같이 받습니다.</p>
<h2>받을 수 있는 조건</h2>
<ul>
<li>1주 소정근로시간이 <b>15시간 이상</b>이어야 합니다.</li>
<li>그 주에 정해진 근무일을 <b>모두 출근</b>해야 합니다. 지각·조퇴는 결근이 아닙니다.</li>
<li>다음 주에도 근무가 예정돼 있어야 합니다. 마지막 주에는 받지 못할 수 있습니다.</li>
</ul>
<h2>계산 방법</h2>
<p><b>주휴수당 = (1주 근무시간 ÷ 40) × 8시간 × 시급</b>입니다. 주 40시간 이상 일하면 8시간분으로 고정됩니다. 예를 들어 시급 10,320원으로 주 20시간 일하면 주휴수당은 20÷40×8×10,320 = <b>41,280원</b>입니다.</p>
<p>월급은 1주 금액에 한 달 평균 주 수(365÷7÷12 ≈ 4.345주)를 곱한 뒤 시간 단위로 반올림해 구합니다(고용노동부 방식). 주 40시간이면 월 209시간이 되고, 2026년 최저시급 기준 <b>2,156,880원</b>입니다.</p>
<h2>최저시급</h2>
<div class="tscroll"><table><tr><th>적용 연도</th><th>시급</th><th>월 환산 (209시간)</th></tr>
<tr><td>2026년</td><td>10,320원</td><td>2,156,880원</td></tr>
<tr><td>2027년</td><td>10,700원</td><td>2,236,300원</td></tr></table></div>
<p class="note">2027년 최저시급 10,700원은 고용노동부가 2026년 8월 5일 고시한 금액으로 2027년 1월 1일부터 적용됩니다. 2027년이 되면 경고 기준과 기본값이 자동으로 10,700원으로 바뀝니다. 3.3%는 사업소득으로 신고하는 경우의 원천징수(소득세 3% + 지방소득세 0.3%)입니다. 4대보험에 가입한 근로자라면 3.3% 대신 4대보험료와 근로소득세를 뗍니다. 주 40시간을 넘는 연장근로 가산수당(1.5배)은 포함하지 않았습니다.</p>
""",
    faq=[("하루만 결근해도 주휴수당이 없나요?", "그 주에 정해진 근무일을 다 채우지 못하면 그 주의 주휴수당은 받지 못합니다. 다음 주에 다시 모두 출근하면 그 주에는 받습니다."),
         ("5인 미만 사업장도 주휴수당을 주나요?", "네. 주휴수당은 사업장 규모와 관계없이 적용됩니다. 5인 미만에서 빠지는 것은 연장·야간·휴일 가산수당 등입니다."),
         ("수습 기간에는 최저시급보다 적게 받나요?", "1년 이상 계약한 근로자는 수습 3개월 동안 최저시급의 90%까지 줄 수 있습니다. 다만 단순 노무 직종은 감액할 수 없습니다.")],
)

PERCENT = dict(
    slug="percent", path="/calc/percent/", short="퍼센트 계산", icon="％", blurb="몇 %, 증감률, 할인가 한 번에",
    title="퍼센트 계산기 – 몇 퍼센트, 증감률, 할인 가격 계산",
    h1="퍼센트 계산기",
    desc="A의 B%, A가 B의 몇 %인지, 증가율·감소율, 할인·인상 후 가격을 한 화면에서 바로 계산합니다.",
    lead="자주 쓰는 퍼센트 계산 네 가지와 <b>중복 할인 가격</b>을 한 화면에서 바로 계산합니다.",
    og_big="퍼센트 계산기", og_small="몇 % · 증감률 · 할인 가격",
    scripts=["percent.js"],
    ui="".join(
        f'<div data-calc="{k}" style="padding:4px 0 18px;border-bottom:1px solid var(--line);margin-bottom:16px">'
        f'<div class="lbl" style="font-weight:700;margin-bottom:8px">{t}</div>'
        f'<div class="row2"><div class="field" style="margin:0"><label for="{k}a">{a}</label><div class="inp"><input id="{k}a" inputmode="decimal" value="{va}"></div></div>'
        f'<div class="field" style="margin:0"><label for="{k}b">{b}</label><div class="inp"><input id="{k}b" inputmode="decimal" value="{vb}"></div></div></div>'
        f'<div style="margin-top:10px;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap"><b class="res" style="font-size:26px;font-variant-numeric:tabular-nums">-</b><span class="res-note" style="color:var(--sub);font-size:14px"></span></div></div>'
        for k, t, a, b, va, vb in [
            ("of", "A의 B%는 얼마?", "A (전체)", "B (%)", "50000", "15"),
            ("ratio", "A는 B의 몇 %?", "A (부분)", "B (전체)", "30", "120"),
            ("change", "A에서 B로 몇 % 변했나? (증감률)", "A (이전)", "B (이후)", "80000", "92000"),
            ("up", "A를 B% 올리거나 내리면?", "A (원래 값)", "B (%)", "39000", "20"),
        ])
        + '<div data-sale style="padding:4px 0 6px"><div class="lbl" style="font-weight:700;margin-bottom:8px">할인 가격 (추가 할인까지)</div>'
          '<div class="field" style="margin:0 0 10px"><label for="sa">원래 가격</label><div class="inp"><input id="sa" inputmode="numeric" value="89,000"></div></div>'
          '<div class="row2"><div class="field" style="margin:0"><label for="sb">할인율 (%)</label><div class="inp"><input id="sb" inputmode="decimal" value="30"></div></div>'
          '<div class="field" style="margin:0"><label for="sc">추가 할인 (%, 없으면 비움)</label><div class="inp"><input id="sc" inputmode="decimal" value="10"></div></div></div>'
          '<div style="margin-top:10px;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap"><b class="res" id="sres" style="font-size:26px;font-variant-numeric:tabular-nums">-</b><span class="res-note" id="snote" style="color:var(--sub);font-size:14px"></span></div></div>',
    content="""
<h2>공식 정리</h2>
<div class="tscroll"><table><tr><th>알고 싶은 것</th><th>공식</th><th>예시</th></tr>
<tr><td>A의 B%</td><td>A × B ÷ 100</td><td>5만 원의 15% = 7,500원</td></tr>
<tr><td>A는 B의 몇 %</td><td>A ÷ B × 100</td><td>120명 중 30명 = 25%</td></tr>
<tr><td>증감률</td><td>(B − A) ÷ A × 100</td><td>8만 → 9.2만 = +15%</td></tr>
<tr><td>B% 할인 가격</td><td>A × (1 − B ÷ 100)</td><td>39,000원 20% 할인 = 31,200원</td></tr>
</table></div>
<h2>자주 헷갈리는 것</h2>
<ul>
<li><b>%와 %p(퍼센트포인트)</b>: 금리가 3%에서 4%가 되면 1%p 오른 것이고, 비율로는 33% 오른 것입니다.</li>
<li><b>올랐다가 같은 비율로 내리면 원래 값이 아닙니다</b>: 100을 20% 올리면 120, 다시 20% 내리면 96입니다.</li>
<li><b>할인을 두 번 받으면</b>: 20% 할인 후 10% 추가 할인은 30%가 아니라 28% 할인입니다(0.8 × 0.9 = 0.72). 맨 아래 '할인 가격' 칸에 넣으면 최종 가격과 실제 할인율을 바로 볼 수 있습니다.</li>
</ul>
""",
    faq=[("부가세 10%를 빼려면 어떻게 하나요?", "부가세 포함 가격을 1.1로 나누면 공급가액입니다. 11,000원이면 공급가액 10,000원, 부가세 1,000원입니다. 10%를 빼는 것(9,900원)과 다르니 주의하세요."),
         ("수익률이 -50%면 몇 % 올라야 원금인가요?", "100% 올라야 합니다. 100이 50이 되면 다시 100이 되려면 50만큼, 즉 50의 100%가 올라야 합니다.")],
)

DUTCH = dict(
    slug="dutch", path="/calc/dutch/", short="더치페이", icon="🍻", blurb="N빵 금액과 정산 메시지",
    title="더치페이 계산기 – N빵 1인당 금액·정산 메시지 바로 만들기",
    h1="더치페이 계산기",
    desc="총금액과 인원을 넣으면 1인당 금액을 100원·1,000원 단위로 깔끔하게 나누고, 단톡방에 보낼 정산 메시지를 만들어 줍니다.",
    lead="총금액과 인원을 넣으면 1인당 금액과 <b>단톡방에 보낼 정산 메시지</b>를 만듭니다.",
    og_big="더치페이 계산기", og_small="N빵 1인당 금액 · 정산 메시지",
    scripts=["dutch.js"],
    ui=(money_field("total", "총금액", value="87000")
        + '<div class="row2">' + stepper("ppl", "인원", 4) + seg("unit", [("10", "10원"), ("100", "100원"), ("1000", "1천원")], "올림 단위") + '</div>'
        + result("1인당 금액")
        + '<h2 class="dm-title">정산 메시지</h2>'
        + '<div class="dm-in"><div class="field"><label for="what">무엇의 정산인가요 <small>(선택)</small></label><div class="inp"><input id="what" maxlength="20" placeholder="예: 금요일 회식" autocomplete="off"></div></div>'
        + '<div class="field"><label for="acct">받을 계좌 <small>(선택)</small></label><div class="inp"><input id="acct" maxlength="50" placeholder="은행 계좌번호 예금주" autocomplete="off" inputmode="text"></div></div></div>'
        + seg("due", [("", "기한 없음"), ("today", "오늘"), ("tomorrow", "내일"), ("week", "이번 주")], "보낼 기한")
        + '<p class="note">계좌는 서버로 보내지 않고 이 기기에만 저장해 다음에 다시 쓸 수 있게 합니다.</p>'
        + '<div id="msgs"></div>'),
    content="""
<h2>이렇게 나눕니다</h2>
<p>총금액을 인원으로 나눈 뒤 고른 단위(100원 또는 1,000원)로 <b>올림</b>합니다. 87,000원을 4명이 나누면 정확히는 21,750원이지만, 1,000원 단위로 올리면 1인 22,000원이고 1,000원이 남습니다. 남는 돈은 결제한 사람(총무)이 가져가거나 다음 모임에 씁니다.</p>
<h2>정산을 빠르게 끝내는 요령</h2>
<ul>
<li>받을 계좌와 기한을 적으면 <b>친구 단톡방, 회사·팀, 모임 공지</b> 세 가지 말투의 메시지가 바로 만들어집니다. 마음에 드는 것을 복사해 그대로 붙여 넣으면 됩니다.</li>
<li>송금 앱의 '1/N 정산하기'나 '모으기' 기능을 쓰면 누가 보냈는지 한눈에 볼 수 있습니다.</li>
<li>술을 안 마신 사람이 있다면 술값을 따로 계산한 뒤 나머지만 N으로 나누면 공평합니다.</li>
</ul>
""",
    faq=[("1차, 2차 인원이 다르면요?", "차수마다 따로 계산한 뒤 사람별로 더하면 됩니다. 1차 4명, 2차 3명이라면 2차에 간 사람은 두 금액을 모두 냅니다."),
         ("10원 단위까지 정확히 나누고 싶어요.", "'정확히 나누면' 줄에 원 단위 금액이 나옵니다. 송금할 때는 보통 100원 단위로 올리는 것이 편합니다.")],
)

UNIT = dict(
    slug="unit", path="/calc/unit/", short="단위 변환", icon="📏", blurb="길이·무게·넓이·온도 한 번에",
    title="단위 변환기 – 길이·무게·평수·온도·용량 한 번에 변환",
    h1="단위 변환기",
    desc="cm·인치·피트, kg·파운드·근, ㎡·평, 섭씨·화씨, 리터·갤런, km/h·mph, MB·GB를 숫자 하나로 모든 단위에 한 번에 변환합니다.",
    lead="숫자 하나를 넣으면 <b>같은 종류의 모든 단위</b>로 한 번에 바꿔 보여 줍니다.",
    og_big="단위 변환기", og_small="길이 · 무게 · 평수 · 온도 · 용량",
    scripts=["unit.js"],
    ui=('<div id="unit-app">' + seg("cat", [("len", "길이"), ("wt", "무게"), ("area", "넓이"), ("vol", "부피"), ("temp", "온도"), ("speed", "속도"), ("data", "데이터")]).replace('class="seg"', 'class="seg grid4"')
        + '<div class="row2"><div class="field"><label for="val">값</label><div class="inp"><input id="val" inputmode="decimal" value="1"></div></div>'
          '<div class="field"><label for="from">단위</label><div class="inp"><select id="from"></select></div></div></div>'
        + '<ul class="list" id="conv"></ul></div>'),
    content="""
<h2>자주 찾는 변환</h2>
<div class="tscroll"><table><tr><th>변환</th><th>값</th></tr>
<tr><td>1인치</td><td>2.54cm</td></tr><tr><td>1피트</td><td>30.48cm</td></tr><tr><td>1마일</td><td>약 1.609km</td></tr>
<tr><td>1파운드</td><td>약 453.6g</td></tr><tr><td>1온스</td><td>약 28.35g</td></tr><tr><td>1근 (고기)</td><td>600g</td></tr><tr><td>1돈 (금)</td><td>3.75g</td></tr>
<tr><td>1평</td><td>약 3.3058㎡</td></tr><tr><td>1미국 갤런</td><td>약 3.785L</td></tr><tr><td>화씨 → 섭씨</td><td>(℉ − 32) × 5 ÷ 9</td></tr>
</table></div>
<h2>알아 두면 좋은 점</h2>
<ul>
<li>요리에서 1컵은 한국 기준 200mL, 미국 레시피는 약 240mL입니다. 이 변환기의 '컵'은 200mL 기준입니다.</li>
<li>데이터 단위는 컴퓨터 방식(1KB = 1,024바이트)으로 계산합니다. 하드디스크 제조사는 1KB = 1,000바이트로 표시해서 용량이 작아 보입니다.</li>
<li>평은 법정 단위가 아니어서 부동산 광고에는 ㎡를 써야 합니다. 평수를 자주 계산한다면 <a href="/calc/pyeong/">평수 계산기</a>를 이용하세요.</li>
</ul>
""",
    faq=[("체온 37.5℃는 화씨로 몇 도인가요?", "99.5℉입니다. 온도 탭에서 값을 넣으면 섭씨·화씨·켈빈을 한 번에 볼 수 있습니다."),
         ("결과가 이상하게 긴 숫자로 나와요.", "아주 크거나 작은 값은 1.2345e-12처럼 지수로 표시합니다. 1.2345 × 10의 −12승이라는 뜻입니다."),
         ("1평은 몇 제곱미터인가요?", "1평은 400/121㎡, 약 3.3058㎡입니다. 넓이 탭에서 평을 고르면 제곱미터와 제곱피트로 함께 바뀝니다. 집 크기를 바꿀 때는 <a href=\"/calc/pyeong/\">평수 계산기</a>가 더 편합니다."),
         ("옛 단위 '자'는 몇 cm인가요?", "1자(尺)는 10/33m, 약 30.3cm입니다. 길이 탭에서 자를 고르면 미터·피트로 바로 바꿀 수 있습니다.")],
)

PYEONG = dict(
    slug="pyeong", path="/calc/pyeong/", short="평수 계산", icon="🏢", blurb="㎡ ↔ 평, 아파트 평형 환산",
    title="평수 계산기 – ㎡ 평 변환, 아파트 전용면적 평형 환산",
    h1="평수 계산기 (㎡ ↔ 평)",
    desc="제곱미터(㎡)를 평으로, 평을 ㎡로 바로 변환합니다. 59㎡·84㎡ 아파트가 몇 평인지, 전용면적과 공급면적의 차이까지 정리했습니다.",
    lead="㎡를 넣으면 <b>평</b>으로, 평을 넣으면 ㎡로 바로 바꿉니다.",
    og_big="평수 계산기", og_small="㎡ ↔ 평 · 아파트 평형 환산",
    scripts=["pyeong.js"],
    ui=('<div class="row2"><div class="field"><label for="m2">제곱미터 (㎡)</label><div class="inp"><input id="m2" class="has-unit" inputmode="decimal" value="84"><span class="unit">㎡</span></div></div>'
          '<div class="field"><label for="py">평</label><div class="inp"><input id="py" class="has-unit" inputmode="decimal"><span class="unit">평</span></div></div></div>'
        + '<div class="chips"><button class="chip" data-m2="59">59㎡</button><button class="chip" data-m2="84">84㎡</button><button class="chip" data-m2="114">114㎡</button><button class="chip" data-py="20">20평</button><button class="chip" data-py="30">30평</button></div>'
        + result("환산 결과")),
    content="""
<h2>평 ↔ ㎡ 공식</h2>
<p><b>1평 = 400/121㎡ ≈ 3.3058㎡</b>입니다. 그래서 ㎡를 평으로 바꿀 때는 <b>× 0.3025</b>, 평을 ㎡로 바꿀 때는 <b>× 3.3058</b>을 하면 됩니다.</p>
<h2>아파트 평형 환산표</h2>
<div class="tscroll"><table><tr><th>전용면적</th><th>전용 평수</th><th>흔히 부르는 평형 (공급)</th></tr>
<tr><td>39㎡</td><td>약 11.8평</td><td>15~17평형</td></tr>
<tr><td>49㎡</td><td>약 14.8평</td><td>20~21평형</td></tr>
<tr><td>59㎡</td><td>약 17.8평</td><td>24~25평형</td></tr>
<tr><td>74㎡</td><td>약 22.4평</td><td>29~30평형</td></tr>
<tr><td>84㎡</td><td>약 25.4평</td><td>32~34평형</td></tr>
<tr><td>114㎡</td><td>약 34.5평</td><td>43~45평형</td></tr>
</table></div>
<p class="note">공급면적 평형은 단지마다 주거공용면적(계단·복도) 비율이 달라 범위로 적었습니다.</p>
<h2>전용면적과 공급면적</h2>
<ul>
<li><b>전용면적</b>: 현관문 안쪽, 우리 집만 쓰는 공간입니다. 분양 공고와 등기부에 나오는 기준이며 '국민평형 84㎡'도 전용면적입니다.</li>
<li><b>공급면적</b>: 전용면적에 계단·복도·엘리베이터 같은 주거공용면적을 더한 값입니다. 예전 '34평형'은 보통 공급면적 기준입니다.</li>
<li><b>서비스면적(발코니)</b>은 전용면적에 들어가지 않아 실제 체감 면적은 더 넓습니다.</li>
</ul>
""",
    faq=[("국민평형 84㎡는 몇 평인가요?", "전용면적으로 약 25.4평이고, 공급면적까지 합쳐 흔히 32~34평형이라고 부릅니다."),
         ("부동산 광고에 평을 써도 되나요?", "계량법상 평은 법정 단위가 아니어서 광고나 계약서에는 ㎡를 써야 합니다. 괄호로 평을 함께 적는 경우가 많습니다.")],
)

BMI = dict(
    slug="bmi", path="/calc/bmi/", short="BMI 계산", icon="⚖️", blurb="키·몸무게로 비만도와 정상 체중",
    title="BMI 계산기 – 키·몸무게로 비만도·정상 체중 범위 확인",
    h1="BMI 계산기",
    desc="키와 몸무게를 넣으면 체질량지수(BMI)와 대한비만학회 기준 비만도 단계, 내 키의 정상 체중 범위를 바로 보여 줍니다.",
    lead="키와 몸무게만 넣으면 <b>BMI와 비만도 단계</b>, 내 키의 정상 체중 범위를 보여 줍니다.",
    og_big="BMI 계산기", og_small="비만도 단계 · 정상 체중 범위",
    scripts=["bmi.js"],
    ui=('<div class="row2">' + num_field("h", "키", "cm", "170") + num_field("w", "몸무게", "kg", "65") + '</div>'
        + result("체질량지수 (BMI)")
        .replace('<div class="lines" id="lines"></div>', '<div class="bmi-bar" id="bar" aria-hidden="true"><i></i><span>18.5</span><span>23</span><span>25</span><span>30</span><span>35</span></div><div class="lines" id="lines"></div>')),
    content="""
<h2>BMI란?</h2>
<p>체질량지수(Body Mass Index)는 <b>몸무게(kg) ÷ 키(m)²</b>로 구합니다. 키 170cm, 몸무게 65kg이면 65 ÷ (1.7 × 1.7) = <b>22.5</b>입니다. 키에 비해 몸무게가 어느 정도인지 빠르게 가늠하는 지표로, 건강검진 결과표에도 들어갑니다.</p>
<h2>비만도 기준 (대한비만학회, 성인)</h2>
<div class="tscroll"><table><tr><th>BMI</th><th>단계</th></tr>
<tr><td>18.5 미만</td><td>저체중</td></tr>
<tr><td>18.5 ~ 22.9</td><td>정상</td></tr>
<tr><td>23 ~ 24.9</td><td>비만 전단계 (과체중)</td></tr>
<tr><td>25 ~ 29.9</td><td>1단계 비만</td></tr>
<tr><td>30 ~ 34.9</td><td>2단계 비만</td></tr>
<tr><td>35 이상</td><td>3단계 비만 (고도비만)</td></tr>
</table></div>
<p>세계보건기구(WHO)는 25부터 과체중, 30부터 비만으로 보지만, 아시아인은 같은 BMI에서도 당뇨병·고혈압 위험이 더 높아 국내에서는 23과 25를 기준으로 씁니다.</p>
<h2>BMI만으로 알 수 없는 것</h2>
<ul>
<li><b>근육과 지방을 구분하지 못합니다</b>: 근육이 많은 사람은 BMI가 높게 나와도 체지방은 적을 수 있습니다.</li>
<li><b>배둘레도 함께 보세요</b>: 허리둘레가 남성 90cm, 여성 85cm 이상이면 복부비만으로 봅니다.</li>
<li><b>성장기 어린이·청소년</b>은 나이와 성별에 따른 성장도표(백분위수)로 판단해야 합니다. 이 계산기의 단계는 성인 기준입니다.</li>
</ul>
<p>결과는 참고용입니다. 건강 상태는 의사와 상담해 판단하세요.</p>
""",
    faq=[("정상 체중 범위는 어떻게 구하나요?", "BMI 18.5~22.9에 해당하는 몸무게입니다. 키(m)² × 18.5부터 키(m)² × 22.9까지로, 170cm라면 약 53.5kg~66.2kg입니다."),
         ("표준 체중과는 다른가요?", "표준 체중은 보통 키(m)² × 22로 구한 값 하나를 말합니다. 170cm면 약 63.6kg입니다. 이 계산기는 한 값보다 범위를 보여 주는 쪽이 실제에 가깝다고 보고 정상 범위를 함께 보여 줍니다.")],
)

LEAVE = dict(
    slug="leave", path="/calc/annual-leave/", short="연차 계산", icon="🏖️", blurb="입사일로 올해 연차 일수",
    title="연차 계산기 – 입사일로 연차 일수·1년 미만 월차 계산",
    h1="연차 계산기",
    desc="입사일을 넣으면 근로기준법 기준으로 지금 생긴 연차 일수, 1년 미만 월 단위 연차, 다음 연차가 생기는 날과 앞으로의 연차를 계산합니다.",
    lead="입사일만 넣으면 <b>지금까지 생긴 연차</b>와 다음 연차가 생기는 날을 근로기준법 기준으로 계산합니다.",
    og_big="연차 계산기", og_small="입사일 기준 · 1년 미만 월차 · 근로기준법",
    scripts=["leave.js"],
    ui=('<div class="row2">' + date_field("join", "입사일") + date_field("base", "기준일 (오늘)") + '</div>'
        + '<p class="hint" style="margin-top:-6px">1년 동안 80% 이상 출근했다고 보고 계산합니다.</p>'
        + result("지금 쓸 수 있게 생긴 연차")),
    content="""
<h2>연차는 이렇게 생깁니다 (근로기준법 제60조)</h2>
<ul>
<li><b>입사 1년 미만</b>: 1개월 동안 개근할 때마다 1일씩 생깁니다. 첫해에 최대 <b>11일</b>입니다.</li>
<li><b>1년 동안 80% 이상 출근</b>: 2년 차가 시작되는 날 <b>15일</b>이 생깁니다. 첫해의 11일과는 따로입니다.</li>
<li><b>3년 이상 근무</b>: 처음 1년을 넘는 근무 2년마다 1일씩 더해집니다. 3년 차 16일, 5년 차 17일 … 최대 <b>25일</b>입니다.</li>
</ul>
<div class="tscroll"><table><tr><th>근속 기간</th><th>새로 생기는 연차</th></tr>
<tr><td>1년 미만</td><td>매달 1일 (최대 11일)</td></tr>
<tr><td>1년 ~ 2년</td><td>15일</td></tr>
<tr><td>3년 ~ 4년</td><td>16일</td></tr>
<tr><td>5년 ~ 6년</td><td>17일</td></tr>
<tr><td>11년 ~ 12년</td><td>20일</td></tr>
<tr><td>21년 이상</td><td>25일 (최대)</td></tr>
</table></div>
<h2>자주 헷갈리는 것</h2>
<ul>
<li><b>딱 1년 일하고 그만두면</b>: 1년(365일) 계약이 끝나는 날 퇴직하면 2년 차의 15일은 생기지 않고 첫해 11일만 인정됩니다(2021년 대법원 판결·고용노동부 해석). 1년을 넘겨 하루라도 더 일해야 15일이 생깁니다.</li>
<li><b>상시 근로자 5명 미만 사업장</b>은 연차 규정이 적용되지 않습니다.</li>
<li><b>주 15시간 미만</b> 일하는 초단시간 근로자도 연차가 생기지 않습니다.</li>
<li><b>회계연도 기준</b>: 회사가 1월 1일 기준으로 연차를 한꺼번에 주는 경우가 많습니다. 이때도 퇴사할 때는 입사일 기준으로 다시 따져 근로자에게 불리하지 않게 정산해야 합니다.</li>
</ul>
<p>못 쓴 연차는 1년이 지나면 사라지지만, 회사가 사용 촉진을 하지 않았다면 남은 일수만큼 연차수당을 받을 수 있습니다. 결과는 참고용이며, 회사 규정과 근무 형태에 따라 다를 수 있습니다.</p>
""",
    faq=[("육아휴직 기간도 출근한 것으로 보나요?", "네. 육아휴직, 출산전후휴가, 업무상 부상·질병 휴업 기간은 출근한 것으로 봅니다(근로기준법 제60조 제6항)."),
         ("연차수당은 얼마인가요?", "못 쓴 연차 1일당 통상임금 하루치(보통 8시간 × 통상시급)입니다. 시급이 궁금하면 <a href=\"/calc/wage/\">시급·주휴수당 계산기</a>를 함께 보세요.")],
)

GPA = dict(
    slug="gpa", path="/calc/gpa/", short="학점 계산", icon="🎓", blurb="과목별 성적으로 평점 평균",
    title="학점 계산기 – 4.5·4.3 만점 평점 평균과 목표 학점 계산",
    h1="학점 계산기",
    desc="과목별 학점과 성적(A+~F, P/NP)을 고르면 4.5·4.3·4.0 만점 기준 평점 평균을 바로 계산합니다. 목표 평점을 넣으면 다음 학기에 받아야 할 점수도 알려 줍니다.",
    lead="과목마다 <b>학점과 성적</b>만 고르면 평점 평균이 바로 나옵니다. 입력한 성적은 이 기기에만 저장됩니다.",
    og_big="학점 계산기", og_small="4.5 · 4.3 만점 평점 평균 · 목표 학점",
    scripts=["gpa.js"],
    ui=(seg("scale", [("4.5", "4.5 만점"), ("4.3", "4.3 만점"), ("4.0", "4.0 만점")], "만점 기준")
        + '<div class="gpa-head" aria-hidden="true"><span>과목 (선택)</span><span>학점</span><span>성적</span><span></span></div>'
        + '<ol class="gpa-rows" id="rows"></ol>'
        + '<div class="btns gpa-btns"><button type="button" class="btn ghost" id="add">과목 추가</button><button type="button" class="linkbtn" id="reset">모두 지우기</button></div>'
        + '<div class="field"><label class="ck-row"><input type="checkbox" id="incf"> F 학점을 평점에 넣기 (대부분의 학교)</label></div>'
        + result("평점 평균")
        + '<h2 class="sub-h">목표 평점까지 다음 학기에 몇 점이 필요할까요?</h2>'
        + '<div class="row2">' + num_field("prev", "지금까지 평점", "점", "") + num_field("pc", "지금까지 학점", "학점", "", mode="numeric") + '</div>'
        + '<div class="row2">' + num_field("goal", "목표 평점", "점", "") + num_field("nc", "다음 학기 학점", "학점", "", mode="numeric") + '</div>'
        + '<p class="cap-out" id="need-out" role="status"></p>'),
    content="""
<h2>평점은 이렇게 계산합니다</h2>
<p>과목마다 <b>학점 × 성적 점수</b>를 더한 뒤, 성적이 들어간 학점 수로 나눕니다. 3학점 A+(4.5)와 2학점 B0(3.0)이라면 (3 × 4.5 + 2 × 3.0) ÷ 5 = <b>3.90</b>입니다. 학점이 큰 과목일수록 평점에 더 크게 반영됩니다.</p>
<h2>4.5 만점과 4.3 만점은 무엇이 다른가요?</h2>
<div class="tscroll"><table><tr><th>성적</th><th>4.5 만점</th><th>4.3 만점</th></tr>
<tr><td>A+</td><td>4.5</td><td>4.3</td></tr>
<tr><td>A0 / A-</td><td>4.0</td><td>4.0 / 3.7</td></tr>
<tr><td>B+ / B0 / B-</td><td>3.5 / 3.0</td><td>3.3 / 3.0 / 2.7</td></tr>
<tr><td>C+ / C0 / C-</td><td>2.5 / 2.0</td><td>2.3 / 2.0 / 1.7</td></tr>
<tr><td>D+ / D0 / D-</td><td>1.5 / 1.0</td><td>1.3 / 1.0 / 0.7</td></tr>
<tr><td>F</td><td>0</td><td>0</td></tr>
</table></div>
<p>4.5 만점은 +와 0 두 단계로, 4.3 만점은 +, 0, − 세 단계로 나눕니다. 다니는 학교가 어느 쪽인지는 학사 규정이나 성적표 맨 아래에서 확인할 수 있습니다. 4.0 만점은 주로 해외 대학과 일부 대학원에서 씁니다.</p>
<h2>F와 P/NP는 어떻게 들어가나요?</h2>
<ul>
<li><b>F</b>: 대부분의 학교는 평점 계산에 0점으로 넣어 평균을 낮춥니다. 학점은 취득하지 못합니다. 학교마다 다르니 규정을 확인하고 체크를 바꾸세요.</li>
<li><b>P (통과)</b>: 취득 학점에는 들어가지만 평점 계산에서는 빠집니다.</li>
<li><b>NP (미통과)</b>: 학점도 평점도 없습니다.</li>
<li><b>재수강</b>: 보통 이전 성적이 지워지고 새 성적만 남습니다. 재수강한 과목은 새 성적 하나만 넣으세요.</li>
</ul>
<h2>목표 평점 계산</h2>
<p>지금까지의 평점과 학점, 목표 평점, 다음 학기에 들을 학점을 넣으면 다음 학기에 평균 몇 점을 받아야 하는지 보여 줍니다. 계산식은 (목표 평점 × 전체 학점 − 지금까지의 학점 × 평점) ÷ 다음 학기 학점입니다.</p>
<p>평점을 백분위(100점)로 바꾸는 식은 학교마다 달라 여기서는 계산하지 않습니다. 취업 지원서에 백분위를 적어야 한다면 학교 학사 안내의 환산표를 따르세요.</p>
""",
    faq=[("입력한 성적이 어디에 저장되나요?", "이 브라우저 안에만 저장되어 다음에 열어도 그대로 남습니다. 서버로 보내지 않고 주소에도 넣지 않습니다. 다른 사람과 같이 쓰는 컴퓨터라면 다 쓴 뒤 '모두 지우기'를 누르세요."),
         ("학교 포털의 평점과 조금 달라요.", "학교마다 F·재수강·P 과목 처리와 소수점 반올림 방식이 다릅니다. 포털의 공식 평점이 기준이며, 이 계산기는 학기 중에 미리 가늠해 보는 용도로 쓰세요."),
         ("0.5학점이나 6학점 과목도 넣을 수 있나요?", "네. 학점 칸에서 0.5학점부터 6학점까지 고를 수 있습니다.")],
)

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

_CK = '<label class="ck-row"><input type="checkbox" id="{id}"> {t}</label>'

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
