"""매일 쓰는 생활 계산기와 도구. 문체: 합니다/입니다 (DESIGN.md)"""
from content import money_field, num_field, seg, stepper, result

def date_field(id_, label):
    return f'<div class="field" id="f-{id_}"><label for="{id_}" id="{id_}-lbl">{label}</label><div class="inp"><input type="date" id="{id_}"></div></div>'

SHARE = '<div class="btns"><button class="btn ghost" id="share" data-share="">결과 공유</button></div>'
SHARE_LATER = SHARE.replace('<div class="btns">', '<div class="btns" id="share-box" hidden>')   # 결과가 나온 뒤에만 보임

# =================== 생활 계산 ===================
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

LIFE = [AGE, DDAY, WAGE, PERCENT, DUTCH, UNIT, PYEONG]

# =================== 매일 쓰는 도구 ===================
COUNTER = dict(
    slug="counter", path="/tools/counter/", short="글자수 세기", icon="✍️", blurb="자소서·SNS 글자수, 공백 제외·바이트",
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
    slug="ladder", path="/tools/ladder/", short="사다리타기", icon="🪜", blurb="내기·순서 정하기 온라인 사다리",
    title="사다리타기 – 이름과 결과를 넣는 온라인 사다리 게임",
    h1="사다리타기",
    desc="참가자 이름과 결과를 넣고 온라인 사다리를 타 보세요. 최대 8명, 이름을 누르면 선을 따라 한 칸씩 내려가 바닥에 닿는 순간 결과가 열립니다. 커피 내기, 순서 정하기, 당번 뽑기에 씁니다.",
    lead="이름과 결과를 넣고 <b>이름을 누르면</b> 사다리를 타고 내려가, 바닥에 닿는 순간 결과가 열립니다.",
    og_big="사다리타기", og_small="커피 내기 · 순서 정하기 · 최대 8명",
    scripts=["ladder.js"],
    ui=(stepper("cnt", "인원", 4)
        + '<div class="row2"><div><span class="lbl" style="font-weight:600;font-size:14.5px;color:var(--sub)">참가자</span><div class="names" id="names" data-label="참가자"></div></div>'
          '<div><span class="lbl" style="font-weight:600;font-size:14.5px;color:var(--sub)">결과</span><div class="names" id="results" data-label="결과"></div></div></div>'
        + '<div class="ladder-wrap"><div id="starts" style="position:relative;height:44px;margin:0 auto"></div><div id="ladder"></div><div id="ends" style="position:relative;height:36px;margin:0 auto"></div></div><p class="sr" id="lad-say" aria-live="polite"></p><p class="hint center" id="swipe" hidden>옆으로 밀면 나머지 줄이 보입니다</p>'
        + '<ul class="list" id="maps"></ul>'
        + '<div class="btns"><button class="btn" id="all">전체 결과</button><button class="btn ghost" id="again">사다리 새로 만들기</button></div>' + SHARE_LATER),
    content="""
<h2>이렇게 씁니다</h2>
<ol>
<li>인원을 정하고 참가자 이름과 결과(당첨, 꽝, 커피 쏘기 등)를 적습니다.</li>
<li>사다리 위의 <b>이름을 누르면</b> 그 사람의 말이 선을 따라 한 칸씩 내려갑니다. 바닥 결과는 <b>?</b>로 가려져 있다가 말이 닿는 순간 열립니다.</li>
<li>'전체 결과'를 누르면 남은 사람이 차례로 출발하고, '사다리 새로 만들기'로 다시 섞을 수 있습니다.</li>
</ol>
<h2>공정한가요?</h2>
<p>가로줄은 브라우저의 <b>암호학적 난수</b>(crypto.getRandomValues)로 매번 새로 만듭니다. 사다리 구조상 참가자와 결과는 항상 1:1로 연결되어, 두 사람이 같은 결과에 도착하는 일은 없습니다.</p>
<p>결과를 먼저 보고 사다리를 다시 만들면 공정하지 않으니, 모두가 화면을 볼 때 한 번에 타는 것을 권합니다.</p>
""",
    faq=[("8명보다 많으면요?", "사다리는 화면 너비 때문에 8명까지입니다. 인원이 많다면 <a href=\"/tools/random/\">랜덤 뽑기</a>로 여러 명 중 당첨자를 뽑으세요."),
         ("결과를 숨겨 둘 수 있나요?", "사다리 바닥의 결과는 ? 로 가려져 있다가, 누군가의 말이 그 칸에 도착해야 열립니다. 결과 입력칸은 위에 보이니 모두 함께 정한 뒤 타세요."),
         ("결과가 미리 정해져 있나요?", "가로줄은 사다리를 만들 때 브라우저의 난수로 한 번 놓입니다. 그 뒤로는 누가 먼저 누르든 그려진 줄을 그대로 따라 내려가므로, 화면에 보이는 사다리가 곧 결과입니다. 다시 하려면 '사다리 새로 만들기'를 누르세요.")],
)

RANDOM = dict(
    slug="random", path="/tools/random/", short="랜덤 뽑기", icon="🎲", blurb="제비뽑기·추첨·번호 뽑기",
    title="랜덤 뽑기 – 제비뽑기, 경품 추첨, 랜덤 숫자·로또 번호",
    h1="랜덤 뽑기",
    desc="이름이나 항목 목록에서 원하는 수만큼 무작위로 뽑거나, 숫자 범위에서 중복 없이 랜덤 숫자를 뽑습니다. 경품 추첨, 발표 순서, 로또 번호에 씁니다.",
    lead="목록이나 숫자 범위에서 <b>중복 없이 무작위로</b> 뽑습니다.",
    og_big="랜덤 뽑기", og_small="제비뽑기 · 추첨 · 랜덤 숫자",
    scripts=["random.js"],
    ui=(seg("mode", [("items", "항목에서"), ("num", "숫자에서")])
        + '<div id="f-items"><div class="field"><label for="items">항목 (한 줄에 하나, 또는 쉼표로 구분)</label><div class="inp"><textarea id="items" style="min-height:140px">김민준\n이서연\n박도윤\n최하은\n정시우</textarea></div><div class="hint" id="ic" style="color:var(--sub)"></div></div></div>'
        + '<div id="f-num" hidden><div class="row2">' + num_field("lo", "최솟값", "", "1", mode="numeric") + num_field("hi", "최댓값", "", "45", mode="numeric") + '</div>'
          '<label style="display:flex;align-items:center;gap:8px;font-weight:600;color:var(--sub);margin-bottom:12px"><input type="checkbox" id="sort" checked style="width:20px;height:20px;accent-color:var(--pri)"> 작은 수부터 정렬</label>'
          '<div class="chips" style="margin-bottom:16px"><button class="chip" data-preset="num,1,45,6">로또 (1~45, 6개)</button><button class="chip" data-preset="num,1,6,1">주사위</button><button class="chip" data-preset="num,1,100,1">1~100</button></div></div>'
        + stepper("cnt", "뽑을 개수", 1)
        + '<div class="btns"><button class="btn" id="go">뽑기</button></div><div id="res" aria-live="polite" style="min-height:64px;margin-top:12px"></div>' + SHARE_LATER),
    content="""
<h2>이렇게 씁니다</h2>
<ul>
<li><b>항목에서</b>: 이름이나 메뉴를 한 줄에 하나씩(또는 쉼표로) 적고, 뽑을 개수를 정한 뒤 '뽑기'를 누릅니다. 적은 목록은 이 기기에 남아 다음에도 그대로 씁니다.</li>
<li><b>숫자에서</b>: 최솟값과 최댓값 사이에서 중복 없이 뽑습니다. 로또 번호, 주사위, 좌석 번호 추첨에 씁니다.</li>
</ul>
<h2>공정한 추첨을 위해</h2>
<p>무작위 값은 브라우저의 <b>암호학적 난수</b>(crypto.getRandomValues)로 만들고, 치우침이 없도록 범위를 맞춘 뒤 섞습니다(Fisher–Yates). 모든 항목이 뽑힐 확률은 같습니다.</p>
<p>경품 추첨처럼 공정성이 중요하다면 화면을 공유한 상태에서 한 번만 뽑고, 결과 화면을 캡처해 두는 것을 권합니다.</p>
<p class="note">로또 번호 추천은 재미용입니다. 어떤 번호든 1등 확률은 약 814만분의 1로 같습니다.</p>
""",
    faq=[("같은 사람이 두 번 뽑히나요?", "아니요. 한 번 뽑을 때는 중복 없이 뽑습니다. 목록에 같은 이름을 두 번 적으면 그 이름이 뽑힐 확률이 두 배가 됩니다."),
         ("참가자가 수백 명이어도 되나요?", "네. 항목은 개수 제한이 없고, 숫자 범위는 10만 개까지 넣을 수 있습니다."),
         ("정말 공정하게 뽑나요?", "브라우저가 제공하는 암호학용 난수(crypto.getRandomValues)를 쓰고, 항목 수로 나눌 때 특정 항목이 조금이라도 더 잘 나오지 않도록 치우침을 걸러 냅니다. 뽑기는 이 기기 안에서만 이루어지고 명단은 서버로 보내지 않습니다.")],
)

QR = dict(
    slug="qr", path="/tools/qr/", short="QR 코드 만들기", icon="▦", blurb="링크·글·와이파이 QR 무료 생성",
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
    slug="timer", path="/tools/timer/", short="타이머·스톱워치", icon="⏰", blurb="라면 3분, 공부 25분, 랩 기록",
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

DAILY = [COUNTER, LADDER, RANDOM, QR, TIMER]
