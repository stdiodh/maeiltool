"""페이지별 문구와 화면 구성. 요율·기준이 바뀌면 이 파일과 assets/*.js의 상수를 같이 고치세요."""
import html, datetime, math

esc = html.escape
RENT_RATE = 5.25          # 전월세 전환율 상한 = 기준금리 3.25%(2026.11.26) + 2%p
BASE_RATE_NOTE = "한국은행 기준금리 연 3.25% (2026년 11월 26일 인상)"

def money_field(id_, label, unit="원", value="", hint=True, extra=""):
    return (f'<div class="field"><label for="{id_}" id="{id_}-lbl">{label}</label><div class="inp">'
            f'<input id="{id_}" class="has-unit" inputmode="numeric" autocomplete="off" value="{value}" placeholder="0">'
            f'<span class="unit">{unit}</span></div>' + (f'<div class="hint" data-hint-for="{id_}"></div>' if hint else "") + extra + '</div>')

def num_field(id_, label, unit, value, step="any", mode="decimal"):
    return (f'<div class="field"><label for="{id_}">{label}</label><div class="inp">'
            f'<input id="{id_}" class="has-unit" type="text" inputmode="{mode}" autocomplete="off" value="{value}">'
            f'<span class="unit">{unit}</span></div></div>')

def seg(id_, opts, label=None):
    btns = "".join(f'<button type="button" data-v="{v}">{t}</button>' for v, t in opts)
    lab = f'<span class="lbl">{label}</span>' if label else ""
    return f'<div class="field" id="{id_}-field">{lab}<div class="seg" id="{id_}" role="group">{btns}</div></div>'

def stepper(id_, label, value):
    return (f'<div class="field"><span class="lbl">{label}</span><div class="stepper" id="{id_}" data-value="{value}">'
            f'<button type="button" aria-label="줄이기">−</button><output>{value}</output><button type="button" aria-label="늘리기">+</button></div></div>')

def versus_box(what):
    """결과 비교 상자 (assets/site.js T.versus). what: '연봉', '대출' 등"""
    return (f'<section class="vs" id="vs" hidden aria-label="{what} 비교"><div class="vs-h"><h3>A와 지금(B) 비교</h3>'
            '<button type="button" class="btn ghost sm" id="vs-x">비교 끝내기</button></div>'
            '<div class="tscroll"><table class="vs-t"><thead><tr><th></th><th scope="col">A (고정)</th><th scope="col">B (지금)</th></tr></thead>'
            '<tbody id="vs-body"></tbody></table></div><p class="hint" id="vs-note"></p></section>')

def result(extra=""):
    return (f'<div class="result" id="out" hidden><div class="k" id="k">{extra}</div><div class="big" id="big"></div>'
            '<div class="sub" id="sub"></div><div class="lines" id="lines"></div></div>'
            '<div class="btns"><button class="btn ghost" id="share" data-share="">결과 공유</button></div>')

# =================== 계산기 ===================
SALARY = dict(
    slug="salary", path="/calc/salary/", short="연봉 실수령액", icon="💵", blurb="4대보험·세금 빼고 매달 받는 돈",
    title="2026·2027 연봉 실수령액 계산기 – 4대보험·소득세 자동 계산",
    h1="연봉 실수령액 계산기",
    desc="2026년과 2027년 4대보험 요율(국민연금 4.75%→5%, 건강보험 3.595%)과 근로소득 간이세액표로 연봉·월급의 실수령액을 바로 계산합니다. 두 연봉을 나란히 비교할 수도 있습니다.",
    lead="연봉이나 월급을 넣으면 국민연금·건강보험·고용보험·소득세를 빼고 <b>매달 통장에 들어오는 돈</b>을 보여 줍니다.",
    og_big="연봉 실수령액 계산기", og_small="2026·2027년 4대보험·간이세액표 기준",
    scripts=["taxtable.js", "salary.js"],
    ui=(seg("mode", [("y", "연봉"), ("m", "월급"), ("n", "실수령에서")])
        + money_field("amt", "연봉 (세전)", value="40000000",
                      extra='<div class="chips"><button class="chip" data-y="1000000" data-m="100000" data-n="100000"></button>'
                            '<button class="chip" data-y="5000000" data-m="500000" data-n="500000"></button>'
                            '<button class="chip" data-y="10000000" data-m="1000000" data-n="1000000"></button></div>')
        + seg("sev", [("out", "퇴직금 별도"), ("in", "퇴직금 포함")], "연봉에 퇴직금이 포함돼 있나요?")
        + money_field("nontax", "비과세액 (월) · 식대 등", value="200000")
        + '<div class="row2">' + stepper("fam", "부양가족 수 (본인 포함)", 1) + stepper("kids", "8~20세 자녀 수", 0) + "</div>"
        + seg("yr", [("2026", "2026년 요율"), ("2027", "2027년 요율")], "기준 연도") + '<p class="hint yr-note" id="yr-note"></p>'
        + '<div class="result" id="out" hidden><div class="k" id="net-k">월 예상 실수령액</div><div class="big" id="net"></div>'
          '<div class="sub" id="net-sub"></div><div class="bar" id="bar"></div><div class="legend" id="legend"></div>'
          '<div class="lines" id="lines"></div></div>'
          '<div class="btns"><button class="btn ghost" id="share" data-share="">결과 공유</button><a class="btn ghost" href="/calc/salary-table/">연봉별 표 보기</a></div>'
          '<button type="button" class="btn ghost block vs-pin" id="vs-pin" hidden>이 결과 고정하고 비교</button>' + versus_box("연봉")),
    content="""
<h2>실수령액은 이렇게 계산합니다</h2>
<p>실수령액은 세전 월급에서 <b>4대보험 근로자 부담분</b>과 <b>소득세·지방소득세</b>를 뺀 금액입니다. 연봉을 넣으면 12로 나눠 월급을 구하고, '퇴직금 포함'을 고르면 13으로 나눕니다. 퇴직금이 포함된 연봉은 1/13이 퇴직금으로 따로 쌓이기 때문에 매달 받는 돈이 그만큼 줄어듭니다.</p>
<div class="tscroll"><table>
<tr><th>항목</th><th>2026년 근로자 부담</th><th>2027년 근로자 부담</th><th>계산 기준</th></tr>
<tr><td>국민연금</td><td>4.75%</td><td>5%</td><td>기준소득월액 41만~659만 원 (2026.7~2027.6)</td></tr>
<tr><td>건강보험</td><td>3.595%</td><td>3.595% (동결)</td><td>보수월액 (비과세 제외)</td></tr>
<tr><td>장기요양보험</td><td>건강보험료 × 13.14%</td><td>건강보험료 × 13.90%</td><td>소득 대비 0.9448% → 0.9994%의 절반</td></tr>
<tr><td>고용보험</td><td>0.9%</td><td>0.9% (인상안 확정 전)</td><td>보수월액</td></tr>
<tr><td>소득세</td><td colspan="2">근로소득 간이세액표</td><td>부양가족 수·자녀 수 반영</td></tr>
<tr><td>지방소득세</td><td colspan="2">소득세의 10%</td><td></td></tr>
</table></div>
<p>국민연금 보험료율은 연금개혁에 따라 2025년 9%에서 2026년 9.5%로 올랐고, 2033년 13%가 될 때까지 해마다 0.5%포인트씩 오릅니다. 회사와 근로자가 절반씩 내므로 근로자 몫은 2026년 4.75%, 2027년 5%입니다. 건강보험료율은 2027년에도 7.19%로 동결됐고, 장기요양보험료율은 0.9448%에서 0.9994%로 오릅니다.</p>
<h2>2027년에는 무엇이 바뀌나요?</h2>
<p>계산기의 기준 연도에서 <b>2027년 요율</b>을 누르면 2027년 1월부터 적용되는 요율로 계산합니다. 연봉 4,000만 원(부양가족 1명, 식대 20만 원)이면 국민연금이 월 약 7,840원, 장기요양보험이 월 약 850원 늘어 실수령액이 월 8,690원쯤 줄어듭니다. 실업급여 보험료율을 1.8%에서 2.0%로 올리는 정부안(근로자 0.9%→1.0%)도 나와 있지만 아직 법령 개정이 끝나지 않아 0.9%로 계산합니다. 확정되면 바로 반영합니다.</p>
<h2>두 연봉을 비교하려면</h2>
<p>결과 아래 <b>이 결과 고정하고 비교</b>를 누르면 지금 결과가 A로 고정됩니다. 그다음 연봉이나 조건을 바꾸면 A와 지금 결과(B)의 월 실수령액·4대보험·세금 차이를 표로 보여 줍니다. 이직 제안을 받았을 때나 2026년과 2027년을 비교할 때 써 보세요.</p>
<h2>비과세액이 왜 중요할까요?</h2>
<p>식대(월 20만 원까지), 자가운전보조금(월 20만 원까지), 출산·보육수당 같은 비과세 소득은 4대보험과 소득세 계산에서 빠집니다. 같은 연봉이라도 비과세 항목이 많으면 실수령액이 늘어납니다. 급여명세서에서 '식대'나 '차량유지비' 항목을 확인해 넣어 보세요.</p>
<h2>부양가족 수는 어떻게 세나요?</h2>
<p>본인을 포함해 기본공제를 받을 수 있는 가족 수를 넣습니다. 배우자와 소득이 없는 부모님, 자녀가 해당될 수 있습니다. 부양가족이 많을수록 매달 떼는 소득세가 줄어듭니다. 8세 이상 20세 이하 자녀가 있으면 자녀 1명은 월 20,830원, 2명은 45,830원, 3명부터는 1명당 33,330원씩 소득세를 더 줄여 줍니다.</p>
<h2>결과가 급여명세서와 조금 다른 이유</h2>
<ul>
<li>회사가 원천징수 비율을 80%나 120%로 신청했다면 소득세가 달라집니다.</li>
<li>건강보험은 전년도 보수로 정산하기 때문에 4월에 정산분이 더해지거나 빠질 수 있습니다.</li>
<li>매달 떼는 소득세는 미리 내는 세금이고, 실제 세금은 연말정산에서 확정됩니다.</li>
</ul>
<p class="note">기준: 국민연금·건강보험·장기요양보험 2026년·2027년 보험료율(2027년 장기요양 0.9994%는 2026.10.30 장기요양위원회 의결, 건강보험 7.19% 동결은 2026.9 건정심 의결), 국민연금 기준소득월액 상·하한(2026.7.1 적용), 소득세법 시행령 별표2 근로소득 간이세액표(월급여액·공제대상가족 수별 세액, 2026.3.1 시행 자녀 공제 금액 반영). 결과는 참고용입니다.</p>
""",
    faq=[("월 실수령 300만 원을 받으려면 연봉이 얼마여야 하나요?", "계산기 맨 위에서 '실수령에서'를 고르고 받고 싶은 금액을 넣으면 필요한 세전 연봉이 나옵니다. 2026년 요율, 부양가족 1명(본인), 비과세 식대 월 20만 원, 퇴직금 별도 기준으로 월 300만 원을 받으려면 세전 연봉 약 4,096만 원이 필요합니다."),
         ("연봉 4,000만 원이면 실수령액은 얼마인가요?", "부양가족 1명, 비과세 식대 20만 원, 퇴직금 별도 기준으로 위 계산기에 연봉 4,000만 원이 기본값으로 들어가 있습니다. 결과를 바로 확인하세요. 연봉별로 한눈에 보려면 <a href=\"/calc/salary-table/\">연봉별 실수령액 표</a>를 보세요."),
         ("퇴직금 포함 연봉은 무엇인가요?", "연봉 총액에 퇴직금이 들어 있는 계약입니다. 연봉을 13으로 나눈 금액을 매달 받고, 남은 1/13이 퇴직금으로 쌓입니다. 퇴직금 별도인 회사보다 월 실수령액이 적습니다."),
         ("수습 기간에도 똑같이 떼나요?", "수습 기간에도 4대보험과 소득세는 같은 방식으로 뗍니다. 다만 수습 급여가 정식 급여보다 적다면 그 금액을 '월급'으로 넣어 계산하세요."),
         ("상여금은 어떻게 반영하나요?", "상여금이 연봉에 포함돼 있고 매달 나눠 받는다면 연봉 그대로 넣으면 됩니다. 명절·성과 상여처럼 특정 달에만 받는다면 그 달은 실수령액이 따로 계산됩니다.")],
)

LOAN = dict(
    slug="loan", path="/calc/loan/", short="대출 이자", icon="🏦", blurb="원리금균등·원금균등 월 상환액 비교",
    title="대출 이자 계산기 – 원리금균등·원금균등·만기일시 비교",
    h1="대출 이자 계산기",
    desc="대출 금액, 금리, 기간을 넣으면 원리금균등·원금균등·만기일시 상환 방식별 월 상환액과 총 이자를 비교하고 회차별 상환 스케줄까지 보여 줍니다.",
    lead="금리와 기간을 넣으면 <b>매달 갚을 돈</b>과 <b>총 이자</b>를 상환 방식별로 비교합니다.",
    og_big="대출 이자 계산기", og_small="원리금균등 · 원금균등 · 만기일시 한 번에 비교",
    scripts=["loan.js"],
    ui=(money_field("p", "대출 금액", value="100000000",
                    extra='<div class="chips"><button class="chip" data-add="10000000">+1,000만</button><button class="chip" data-add="50000000">+5,000만</button><button class="chip" data-add="100000000">+1억</button></div>')
        + '<div class="row2">' + num_field("rate", "연 금리", "%", "4.5") + num_field("term", "기간", "", "30") + "</div>"
        + seg("unit", [("y", "년"), ("m", "개월")], "기간 단위")
        + seg("method", [("eq", "원리금균등"), ("prin", "원금균등"), ("bullet", "만기일시")], "상환 방식")
        + num_field("grace", "거치 기간 (이자만 내는 기간)", "개월", "0", mode="numeric")
        + result()
        + '<button type="button" class="btn ghost block vs-pin" id="vs-pin" hidden>이 결과 고정하고 비교</button>' + versus_box("대출")
        + '<h2 class="sub-h">상환 방식별 비교</h2><div class="tscroll"><table><thead><tr><th>방식</th><th>첫 달 납입</th><th>총 이자</th></tr></thead><tbody id="cmp"></tbody></table></div>'
        + '<h2 class="sub-h">회차별 상환 스케줄</h2><div class="tscroll"><table><thead><tr><th>회차</th><th>납입액</th><th>원금</th><th>이자</th><th>잔액</th></tr></thead><tbody id="sched"></tbody></table></div>'
        + '<button class="btn ghost block" id="more" style="margin-top:10px"></button>'
        + '<h2 class="sub-h">매달 이만큼 갚을 수 있다면 얼마까지 빌릴 수 있을까요?</h2>'
        + money_field("cap", "매달 갚을 수 있는 돈", value="1000000")
        + '<p class="cap-out" id="cap-out" role="status"></p>'),
    content="""
<h2>상환 방식 3가지, 무엇이 다를까요?</h2>
<h3>원리금균등상환</h3>
<p>매달 <b>같은 금액</b>(원금+이자)을 냅니다. 초반에는 이자 비중이 크고 갈수록 원금 비중이 커집니다. 매달 나가는 돈이 일정해 가계 계획을 세우기 쉬워 주택담보대출에서 가장 많이 씁니다.</p>
<h3>원금균등상환</h3>
<p>원금을 기간으로 똑같이 나눠 갚고, 이자는 남은 원금에 붙습니다. 첫 달 부담이 가장 크고 매달 줄어듭니다. <b>총 이자는 원리금균등보다 적습니다.</b> 초반 부담을 감당할 수 있다면 이자를 아끼는 방법입니다.</p>
<h3>만기일시상환</h3>
<p>기간 동안 이자만 내고 원금은 마지막에 한꺼번에 갚습니다. 매달 부담은 가장 적지만 원금이 줄지 않아 <b>총 이자가 가장 많습니다.</b> 신용대출이나 전세자금대출에서 흔합니다.</p>
<h2>계산 방법</h2>
<p>월 이자율은 연 금리를 12로 나눈 값입니다. 원리금균등의 월 상환액은 <code>원금 × 월이율 × (1+월이율)^n ÷ ((1+월이율)^n − 1)</code>로 구합니다. 거치 기간을 넣으면 그동안은 이자만 내고, 남은 기간 동안 원금을 갚는 것으로 계산합니다.</p>
<h2>이자를 줄이는 방법</h2>
<ul>
<li><b>중도상환</b>: 여유 자금이 생기면 일부를 먼저 갚으면 이후 이자가 줄어듭니다. 중도상환수수료(보통 3년 이내 1% 안팎)를 확인하세요.</li>
<li><b>금리인하요구권</b>: 연봉이 오르거나 신용점수가 좋아졌다면 은행에 금리 인하를 요청할 수 있습니다.</li>
<li><b>대환대출</b>: 더 낮은 금리 상품으로 갈아타면 남은 기간의 이자가 줄어듭니다. 이 계산기로 두 금리의 총 이자를 비교해 보세요.</li>
</ul>
<h2>두 대출을 나란히 비교하려면</h2>
<p>결과 아래 <b>이 결과 고정하고 비교</b>를 누르면 지금 조건이 A로 고정됩니다. 그다음 금리나 기간, 상환 방식을 바꾸면 A와 지금 조건(B)의 첫 달 납입액·총 이자·총 상환액 차이를 표로 보여 줍니다. 대환대출을 고민하거나 20년과 30년을 비교할 때 편합니다.</p>
<p class="note">실제 대출은 은행마다 이자 계산 일수(실제 일수/365 등)와 수수료가 달라 몇천 원씩 차이 날 수 있습니다. 결과는 참고용입니다.</p>
""",
    faq=[("1억을 4.5%로 30년 빌리면 매달 얼마인가요?", "원리금균등 기준 매달 약 50만 7천 원이고, 30년 동안 낸 이자는 약 8,240만 원입니다. 위 계산기에 기본값으로 들어가 있습니다."),
         ("변동금리는 어떻게 계산하나요?", "변동금리는 앞으로 금리가 바뀌므로 정확히 계산할 수 없습니다. 지금 금리와 1~2%포인트 높은 금리로 각각 넣어 보면 금리가 오를 때 부담이 얼마나 느는지 가늠할 수 있습니다."),
         ("거치 기간은 무엇인가요?", "대출 초반 일정 기간 이자만 내고 원금은 갚지 않는 기간입니다. 거치 기간이 끝나면 남은 기간에 원금을 나눠 갚아야 해서 월 상환액이 커집니다.")],
)

SEVERANCE = dict(
    slug="severance", path="/calc/severance/", short="퇴직금", icon="📦", blurb="입사일·퇴사일로 예상 퇴직금",
    title="퇴직금 계산기 – 입사일과 월급으로 예상 퇴직금 계산",
    h1="퇴직금 계산기",
    desc="입사일, 마지막 근무일, 월급을 넣으면 근로자퇴직급여 보장법의 평균임금 산식으로 예상 퇴직금을 계산합니다. 상여금·연차수당 반영, 1일 평균임금까지 보여 줍니다.",
    lead="입사일과 마지막 근무일, 월급만 넣으면 <b>예상 퇴직금</b>을 바로 계산합니다.",
    og_big="퇴직금 계산기", og_small="평균임금 × 30일 × 재직일수 ÷ 365",
    scripts=["severance.js"],
    ui=('<div class="row2"><div class="field"><label for="start">입사일</label><div class="inp"><input type="date" id="start"></div></div>'
        '<div class="field"><label for="end">마지막 근무일</label><div class="inp"><input type="date" id="end"></div></div></div>'
        + money_field("pay", "월 평균 급여 (세전, 수당 포함)", value="3000000")
        + money_field("bonus", "연간 상여금 (선택)")
        + money_field("leave", "연간 연차수당 (선택)")
        + '<div class="warn" id="warn" hidden>계속 근로 기간이 1년 미만이면 법정 퇴직금 대상이 아닙니다.</div>'
        + result("예상 퇴직금 (세전)")),
    content="""
<h2>퇴직금 계산 공식</h2>
<p>퇴직금은 <b>1일 평균임금 × 30일 × (재직일수 ÷ 365)</b>입니다. 1년 일할 때마다 30일치 평균임금을 받는 셈입니다.</p>
<ul>
<li><b>1일 평균임금</b> = 퇴직 전 3개월 동안 받은 임금 총액 ÷ 그 3개월의 총 일수(89~92일)</li>
<li>임금 총액에는 기본급과 매달 받는 수당이 들어가고, <b>연간 상여금과 연차수당은 3/12만큼</b> 더합니다.</li>
<li>재직일수는 입사일부터 마지막 근무일까지입니다. 퇴직일은 마지막 근무일의 다음 날입니다.</li>
</ul>
<h2>퇴직금을 받을 수 있는 조건</h2>
<p>근로자퇴직급여 보장법에 따라 <b>계속 근로 기간이 1년 이상</b>이고 4주 평균 <b>주 15시간 이상</b> 일했다면 정규직·계약직·아르바이트 구분 없이 퇴직금을 받습니다. 회사는 퇴직일로부터 14일 안에 지급해야 합니다.</p>
<h2>알아 두면 좋은 점</h2>
<ul>
<li>평균임금이 통상임금보다 적으면 통상임금으로 계산합니다. 퇴사 직전 무급휴직 등으로 급여가 줄었다면 회사에 확인하세요.</li>
<li>퇴직금에는 퇴직소득세가 붙지만 근속연수공제 등이 커서 일반 근로소득세보다 훨씬 적습니다. 이 계산기는 세전 금액입니다.</li>
<li>퇴직연금(DC형)에 가입돼 있다면 회사가 매년 적립한 금액과 운용 수익이 퇴직금이 되므로 계산 결과와 다를 수 있습니다.</li>
</ul>
<p class="note">기준: 근로자퇴직급여 보장법 제8조, 근로기준법 제2조(평균임금). 결과는 참고용입니다.</p>
""",
    faq=[("1년에서 며칠 모자라면 못 받나요?", "네. 계속 근로 기간이 1년(365일)에 하루라도 모자라면 법정 퇴직금 지급 대상이 아닙니다. 마지막 근무일을 정할 때 꼭 확인하세요."),
         ("월급 300만 원으로 3년 일하면 퇴직금은 얼마인가요?", "상여금 없이 매달 300만 원을 받았다면 약 900만 원 안팎입니다. 퇴직 전 3개월의 일수에 따라 조금 달라집니다. 위에 날짜를 넣어 정확히 계산해 보세요."),
         ("퇴직금 포함 연봉이면 따로 못 받나요?", "연봉에 퇴직금을 나눠 주는 방식은 원칙적으로 법에서 인정하지 않습니다. 퇴사 시 법정 퇴직금을 청구할 수 있지만, 이미 받은 금액의 처리 문제가 있어 고용노동부 상담(국번 없이 1350)을 권합니다.")],
)

RENT = dict(
    slug="rent", path="/calc/rent/", short="전월세 전환", icon="🏠", blurb="전세↔월세 바꿀 때 적정 금액",
    title="전월세 전환 계산기 – 전환율 5.25%로 월세·보증금 계산",
    h1="전월세 전환 계산기",
    desc=f"전세를 월세로, 월세를 전세로 바꿀 때 법정 전월세 전환율 상한(기준금리+2%p, 현재 {RENT_RATE}%)으로 적정 월세와 보증금을 계산합니다.",
    lead="보증금 일부를 월세로 돌릴 때, 집주인이 받을 수 있는 <b>법정 상한 월세</b>를 계산합니다.",
    og_big="전월세 전환 계산기", og_small=f"법정 전환율 상한 {RENT_RATE}% 기준",
    scripts=["rent.js"],
    ui=(seg("mode", [("r", "전세 → 월세"), ("j", "월세 → 전세")])
        + money_field("dep", "현재 전세 보증금", value="300000000")
        + '<div id="f-dep2">' + money_field("dep2", "바꾼 뒤 보증금", value="100000000") + '</div>'
        + '<div id="f-rent" hidden>' + money_field("rent", "현재 월세", value="500000") + '</div>'
        + f'<div class="field"><label for="rate">전월세 전환율</label><div class="inp"><input id="rate" class="has-unit" inputmode="decimal" data-def="{RENT_RATE}"><span class="unit">%</span></div>'
          f'<div class="note">법정 상한: 기준금리 3.25% + 2%p = {RENT_RATE}%</div></div>'
        + result()),
    content=f"""
<h2>전월세 전환율이란?</h2>
<p>전세 보증금의 일부를 월세로 바꿀 때 적용하는 연 이율입니다. 예를 들어 보증금 2억 원을 월세로 돌리고 전환율이 {RENT_RATE}%라면 월세는 <b>2억 × {RENT_RATE}% ÷ 12 = 약 {200_000_000 * RENT_RATE / 100 / 12:,.0f}원</b>입니다.</p>
<h2>법정 상한은 기준금리 + 2%p</h2>
<p>주택임대차보호법 제7조의2와 시행령 제9조에 따라, 계약 기간 중이나 갱신할 때 보증금을 월세로 바꾸면 전환율은 <b>연 10%</b>와 <b>한국은행 기준금리 + 2%p</b> 중 낮은 값을 넘을 수 없습니다. 현재 {BASE_RATE_NOTE}이므로 상한은 <b>{RENT_RATE}%</b>입니다.</p>
<p>이 상한은 기존 계약을 바꾸거나 갱신할 때 적용됩니다. 새로 계약하는 경우에는 시장 시세에 따라 정해지므로, 지역별 평균 전환율(한국부동산원 발표)과 함께 비교해 보세요.</p>
<h2>전세와 월세, 무엇이 유리할까요?</h2>
<p>전세 보증금을 마련하려고 대출을 받는다면 <b>대출 이자</b>와 <b>월세</b>를 비교하세요. 전세대출 금리가 전환율보다 낮다면 전세가, 높다면 월세가 매달 부담이 적습니다. 다만 전세는 보증금을 돌려받지 못할 위험이 있으므로 전세보증금 반환보증 가입 여부도 함께 따져 보세요.</p>
<p class="note">기준금리는 바뀔 수 있습니다. 전환율 칸에 직접 다른 값을 넣어 계산할 수 있습니다.</p>
""",
    faq=[("집주인이 전환율보다 높은 월세를 요구하면요?", "기존 계약을 갱신하면서 보증금을 월세로 바꾸는 경우라면 법정 상한을 넘는 부분은 무효입니다. 이미 냈다면 돌려 달라고 청구할 수 있습니다. 주택임대차분쟁조정위원회에 조정을 신청할 수도 있습니다."),
         ("기준금리가 바뀌면 전환율도 바뀌나요?", "네. 상한은 그때의 기준금리에 2%p를 더한 값이라 기준금리가 오르면 상한도 같이 오릅니다. 이 페이지는 기준금리가 바뀌면 함께 고칩니다."),
         ("월세를 보증금으로 바꿀 때도 같은 전환율인가요?", "법정 상한은 보증금을 월세로 바꿀 때만 정해져 있습니다. 반대 방향은 당사자끼리 합의하는데, 같은 비율로 환산하면 서로 공정한 기준이 됩니다.")],
)

CALCS = [SALARY, LOAN, SEVERANCE, RENT]

# =================== 파일 도구 ===================
DROP = ('<div class="drop" id="drop" role="button" tabindex="0"><b>{t}</b><span>{s}</span></div>'
        '<input type="file" id="pick" {a} hidden>')

IMAGE = dict(
    slug="image", path="/tools/image-compress/", short="이미지 압축", icon="🖼️", blurb="사진 용량 줄이기·WebP 변환",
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

PDF = dict(
    slug="pdf", path="/tools/pdf-merge/", short="PDF 합치기", icon="📄", blurb="여러 PDF를 하나로, 순서 조절",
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
<p class="note">암호가 걸린 PDF는 먼저 암호를 풀어야 합니다. 일부 양식(입력 칸) 기능은 합친 뒤 동작하지 않을 수 있습니다.</p>
""",
    faq=[("파일 크기나 개수 제한이 있나요?", "정해진 제한은 없지만 기기 메모리를 사용합니다. 스마트폰에서는 합계 200MB 이하를 권합니다."),
         ("사진(JPG)을 PDF로 합칠 수도 있나요?", "네. JPG·PNG 사진을 PDF와 함께 넣으면 사진 한 장이 A4 한 쪽이 되어 순서대로 들어갑니다. 가로 사진은 가로 A4로 들어가고, 사진 한 장만 넣어 PDF로 만들 수도 있습니다."),
         ("합친 PDF의 화질이 떨어지나요?", "아니요. 페이지를 그대로 옮겨 붙이기 때문에 화질과 글자는 원본과 같습니다.")],
)

GIF = dict(
    slug="gif", path="/tools/video-to-gif/", short="동영상 → GIF", icon="🎞️", blurb="영상 구간을 움짤 GIF로",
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

TOOLS = [IMAGE, PDF, GIF]

# =================== 연봉별 실수령액 표 (assets/salary.js와 같은 산식) ===================
import json as _json, pathlib as _pl
TAXTABLE = _json.loads((_pl.Path(__file__).parent / "data" / "taxtable.json").read_text())

def _f10(n): return math.floor(n / 10) * 10
def _table_tax(taxable, fam):
    t, k, col = TAXTABLE, taxable / 1000, min(fam, 11) - 1
    if k < t["rows"][0][0]: return 0
    if k < 10000:
        row = max((r for r in t["rows"] if r[0] <= k), key=lambda r: r[0])
        return (row[2 + col] if len(row) > 2 + col else 0)
    base, X = t["top"][col], taxable
    if X <= 1e7: return base
    if X <= 1.4e7: return base + (X - 1e7) * .98 * .35 + 25000
    if X <= 2.8e7: return base + 1397000 + (X - 1.4e7) * .98 * .38
    if X <= 3e7: return base + 6610600 + (X - 2.8e7) * .98 * .40
    if X <= 4.5e7: return base + 7394600 + (X - 3e7) * .40
    if X <= 8.7e7: return base + 13394600 + (X - 4.5e7) * .42
    return base + 31034600 + (X - 8.7e7) * .45

def _salary(monthly, nontax=200000, fam=1):
    """assets/salary.js와 같은 계산 (자녀 0명)"""
    taxable = max(0, monthly - nontax)
    pb = min(6590000, max(410000, taxable // 1000 * 1000))
    pension = _f10(pb * 0.0475)
    health = _f10(taxable * 0.03595)
    ltc = _f10(health * 0.9448 / 7.19)
    employ = _f10(taxable * 0.009)
    tax = _f10(_table_tax(taxable, fam))
    local = _f10(tax * .1)
    total = pension + health + ltc + employ + tax + local
    return dict(pension=pension, health=health, ltc=ltc, employ=employ, tax=tax, local=local, total=total, net=monthly - total)

def salary_table_page(ad):
    from amounts import SALARY_AMOUNTS, salary_path
    from config import VALUE_PAGES
    rows = []
    for man in list(range(2400, 10001, 200)) + [11000, 12000, 15000]:
        a = man * 10000
        r = _salary(a / 12)
        href = salary_path(man) if VALUE_PAGES and man in SALARY_AMOUNTS else f"/calc/salary/?m=y&a={a}"   # 금액별 페이지가 공개돼 있으면 그리로
        rows.append(f'<tr><td><a href="{href}">{man:,}만</a></td><td><b>{r["net"]:,.0f}</b></td>'
                    f'<td>{r["pension"] + r["health"] + r["ltc"] + r["employ"]:,}</td><td>{r["tax"] + r["local"]:,}</td><td>{r["net"] * 12 / 1e4:,.0f}만</td></tr>')
    r40 = _salary(40_000_000 / 12)
    body = ('<div class="card"><div class="tscroll"><table><thead><tr><th>연봉</th><th>월 실수령액</th><th>4대보험</th><th>세금</th><th>연 실수령</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div><p class="note">단위: 원. 부양가족 1명(본인), 비과세 식대 월 20만 원, 퇴직금 별도 기준. 연봉을 누르면 조건을 바꿔 계산할 수 있습니다.</p></div>'
            + ad("top") +
            f"""<div class="prose"><h2>표 보는 법</h2>
<p>연봉을 12개월로 나눈 월급에서 국민연금(4.75%), 건강보험(3.595%), 장기요양보험, 고용보험(0.9%)과 근로소득 간이세액표에 따른 소득세·지방소득세를 뺀 금액입니다. 예를 들어 연봉 4,000만 원이면 월급 약 333만 원에서 4대보험 약 {r40['pension'] + r40['health'] + r40['ltc'] + r40['employ']:,}원과 세금 약 {r40['tax'] + r40['local']:,}원을 빼고 <b>월 {r40['net']:,.0f}원</b> 정도를 받습니다.</p>
<p>부양가족이 있거나 비과세 수당이 다르면 금액이 달라집니다. 내 조건으로 정확히 계산하려면 <a href="/calc/salary/">연봉 실수령액 계산기</a>를 이용하세요. 연봉이 오를수록 실수령 비율이 낮아지는 이유는 소득세가 누진세율(6~45%)이기 때문입니다.</p>
<h2>함께 보면 좋은 계산기</h2><div class="related"><a href="/calc/salary/">연봉 실수령액 계산기</a><a href="/calc/year-end-tax/">연말정산 계산기</a><a href="/calc/severance/">퇴직금 계산기</a><a href="/calc/wage/">주휴수당 계산기</a><a href="/calc/loan/">대출 이자 계산기</a></div></div>""")
    return dict(path="/calc/salary-table/", h1="2026 연봉별 실수령액 표", title="2026 연봉별 실수령액 표 – 연봉 2,400만~1억5천 월급 한눈에",
                desc=f"2026년 4대보험 요율과 간이세액표 기준 연봉별 월 실수령액 표. 연봉 4,000만 원이면 월 약 {r40['net']/1e4:,.0f}만 원. 2,400만 원부터 1억 5천만 원까지 한눈에 비교합니다.",
                lead="연봉 2,400만 원부터 1억 5천만 원까지 <b>매달 받는 돈</b>을 한눈에 비교합니다.",
                body=body, crumbs=[("/", "홈"), ("/calc/", "계산기")], og="salary-table", og_big="2026 연봉별 실수령액 표",
                og_small="2,400만 ~ 1억 5천만 원 한눈에")

# =================== 환율 ===================
CURRENCIES = [
    dict(code="USD", name="미국 달러", short="달러", flag="🇺🇸", per=1, dec=2, country="미국"),
    dict(code="JPY", name="일본 엔", short="엔화", flag="🇯🇵", per=100, dec=0, country="일본"),
    dict(code="EUR", name="유로", short="유로", flag="🇪🇺", per=1, dec=2, country="유럽"),
    dict(code="CNY", name="중국 위안", short="위안화", flag="🇨🇳", per=1, dec=2, country="중국"),
    dict(code="GBP", name="영국 파운드", short="파운드", flag="🇬🇧", per=1, dec=2, country="영국"),
    dict(code="VND", name="베트남 동", short="베트남 동", flag="🇻🇳", per=100, dec=0, country="베트남"),
    dict(code="THB", name="태국 바트", short="바트", flag="🇹🇭", per=1, dec=2, country="태국"),
    dict(code="TWD", name="대만 달러", short="대만 달러", flag="🇹🇼", per=1, dec=2, country="대만"),
    dict(code="AUD", name="호주 달러", short="호주 달러", flag="🇦🇺", per=1, dec=2, country="호주"),
    dict(code="CAD", name="캐나다 달러", short="캐나다 달러", flag="🇨🇦", per=1, dec=2, country="캐나다"),
    dict(code="HKD", name="홍콩 달러", short="홍콩 달러", flag="🇭🇰", per=1, dec=2, country="홍콩"),
    dict(code="SGD", name="싱가포르 달러", short="싱가포르 달러", flag="🇸🇬", per=1, dec=2, country="싱가포르"),
    dict(code="PHP", name="필리핀 페소", short="페소", flag="🇵🇭", per=1, dec=2, country="필리핀"),
    dict(code="CHF", name="스위스 프랑", short="스위스 프랑", flag="🇨🇭", per=1, dec=2, country="스위스"),
    dict(code="NZD", name="뉴질랜드 달러", short="뉴질랜드 달러", flag="🇳🇿", per=1, dec=2, country="뉴질랜드"),
]

def josa(word, a, b):
    """받침 있으면 b, 없으면 a (예: josa('엔', '와', '과') → '엔과')"""
    ch = word[-1]
    has = 0xAC00 <= ord(ch) <= 0xD7A3 and (ord(ch) - 0xAC00) % 28 != 0
    return word + (b if has else a)

def _date_kr(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.month}월 {d.day}일"

SRC = '<p class="note">환율 출처: <a href="https://www.exchangerate-api.com" rel="nofollow noopener">Rates By Exchange Rate API</a>. 하루 한 번 갱신되는 시장 중간값으로, 은행 고시 매매기준율과 조금 다를 수 있습니다.</p>'

def fx_index(rates, hist, ad):
    rows = []
    for c in CURRENCIES:
        v = rates["rates"][c["code"]] * c["per"]
        ch = c.get("change")
        chs = f'<span class="{"up" if ch > 0 else "down"}">{"▲" if ch > 0 else "▼"} {abs(ch):,.2f}</span>' if ch else "-"
        rows.append(f'<tr><td><a href="/rates/{c["code"].lower()}/">{c["flag"]} {c["name"]}{" (100)" if c["per"] > 1 else ""}</a></td><td><b>{v:,.2f}</b></td><td>{chs}</td></tr>')
    usd = rates["rates"]["USD"]
    body = ('<div class="card"><div class="tscroll"><table><thead><tr><th>통화</th><th>원화 환산</th><th>전일 대비</th></tr></thead><tbody>'
            + "".join(rows) + f'</tbody></table></div><p class="note">{rates["date"]} 기준 · 매일 오전 자동 갱신</p></div>' + ad("top") +
            """<div class="prose"><h2>환율 표 보는 법</h2>
<p>표의 숫자는 외화 1단위(엔화와 베트남 동은 100단위)를 사려면 원화가 얼마나 필요한지를 나타냅니다. 숫자가 오르면 원화 가치가 떨어진 것(원화 약세)이고, 해외여행·직구 비용이 늘어납니다. 반대로 내리면 원화 강세로, 같은 돈으로 외화를 더 많이 살 수 있습니다.</p>
<h2>은행에서 환전하면 왜 다를까요?</h2>
<p>이 페이지의 환율은 사고파는 값의 중간인 시장 환율입니다. 은행은 여기에 환전 수수료(스프레드)를 붙여 '현찰 살 때' 가격을 정합니다. 주요 통화는 보통 1~2%, 동남아 통화는 그보다 큰 편입니다. 은행 앱의 환율 우대 쿠폰이나 외화 충전식 카드를 쓰면 이 차이를 많이 줄일 수 있습니다.</p></div>""" + SRC)
    return dict(path="/rates/", h1=f"오늘의 환율 ({_date_kr(rates['date'])})", title=f"오늘의 환율 – 달러 {usd:,.0f}원, 엔화·유로·위안 원화 환산 ({_date_kr(rates['date'])})",
                desc=f"{_date_kr(rates['date'])} 기준 달러 {usd:,.2f}원 등 주요 15개 통화의 원화 환율과 전일 대비 변동을 매일 자동으로 갱신합니다. 환율 계산기 포함.",
                lead="주요 통화의 원화 환율을 <b>매일 아침 자동으로</b> 갱신합니다.", body=body, crumbs=[("/", "홈")], section="/rates/",
                og="rates", og_big=f"오늘의 환율 · 달러 {usd:,.0f}원", og_small=f"{_date_kr(rates['date'])} 기준 · 15개 통화")

def fx_page(c, rates, hist, ad):
    code, per, dec = c["code"], c["per"], c["dec"]
    v = rates["rates"][code] * per
    unit = f'{per}{c["short"] if per == 1 else ""}' if per > 1 else f'1{c["short"]}'
    label = f'{c["short"]} {per}' if per > 1 else c["short"]
    ch = c.get("change")
    chs = (f'<span class="{"up" if ch > 0 else "down"}">전일 대비 {"▲" if ch > 0 else "▼"} {abs(ch):,.2f}원</span>' if ch
           else "")   # 전날 기록이 없으면 비워 둠 (준비 중처럼 보이지 않게)
    amts = [1, 10, 50, 100, 500, 1000, 5000, 10000] if per == 1 else [1000, 5000, 10000, 50000, 100000, 500000, 1000000]
    if code == "VND": amts = [10000, 50000, 100000, 500000, 1000000, 5000000, 10000000]
    one = rates["rates"][code]
    t1 = "".join(f'<tr><td>{a:,} {code}</td><td>{a * one:,.0f}원</td></tr>' for a in amts)
    t2 = "".join(f'<tr><td>{k:,}원</td><td>{k / one:,.{dec}f} {code}</td></tr>' for k in [10000, 50000, 100000, 500000, 1000000, 5000000])
    days = sorted(hist)[-30:][::-1]
    th = "".join(f'<tr><td>{d}</td><td>{hist[d][code] * per:,.2f}</td></tr>' for d in days if code in hist[d])
    quick = "".join(f'<button class="chip" data-fa="{a}">{a:,}</button>' for a in amts[1:5])
    conv = (f'<div id="fx" data-rate="{v:.6f}" data-per="{per}" data-dec="{dec}">'
            f'<div class="result" style="margin-bottom:16px"><div class="k">{c["flag"]} {label} =</div><div class="big">{v:,.2f}원</div><div class="sub">{chs + " · " if chs else ""}{rates["date"]} 기준</div></div>'
            f'<div class="field"><label for="fa">{c["name"]} ({code})</label><div class="inp"><input id="fa" class="has-unit" inputmode="decimal" value="{amts[2] if per == 1 else amts[2]}"><span class="unit">{code}</span></div>'
            f'<div class="chips">{quick}</div></div>'
            f'<div class="field"><label for="fk">원화 (KRW)</label><div class="inp"><input id="fk" class="has-unit" inputmode="numeric"><span class="unit">원</span></div><div class="hint" id="fkh"></div></div>'
            '<div class="btns"><button class="btn ghost" data-share="">공유</button></div></div>')
    body = (f'<div class="card">{conv}</div>' + ad("top") +
            f'<div class="prose"><h2>{c["short"]} → 원화 환산표</h2><div class="card tscroll"><table><thead><tr><th>{c["name"]}</th><th>원화</th></tr></thead><tbody>{t1}</tbody></table></div>'
            f'<h2>원화 → {c["short"]} 환산표</h2><div class="card tscroll"><table><thead><tr><th>원화</th><th>{c["name"]}</th></tr></thead><tbody>{t2}</tbody></table></div>' +
            (f'<h2>최근 {c["short"]} 환율 추이</h2><div class="card tscroll"><table><thead><tr><th>날짜</th><th>{label} 원화</th></tr></thead><tbody>{th}</tbody></table></div>'
             if len(days) >= 3 else "") +   # 기록이 사흘 이상 쌓이면 추이 표를 보여 줌
            f"""<h2>{c["country"]} 여행·직구 전 알아 두세요</h2>
<p>이 환율은 은행 간 거래에 쓰이는 시장 중간값입니다. 은행 창구에서 {josa(c["short"], "를", "을")} 현찰로 살 때는 수수료가 더해져 이보다 비싸고, 팔 때는 더 싸게 쳐 줍니다. 해외 카드 결제는 국제 브랜드 환율에 해외 이용 수수료(보통 1% 안팎)가 붙습니다.</p>
<ul><li>환전은 은행 앱에서 미리 신청하고 공항 지점에서 찾으면 우대율을 받기 쉽습니다.</li>
<li>외화 충전식 체크카드는 충전 시점 환율로 바꿔 두므로, 환율이 쌀 때 나눠 충전하면 유리합니다.</li>
<li>현지 결제 시 '원화로 결제(DCC)'를 고르면 수수료가 이중으로 붙을 수 있으니 현지 통화로 결제하세요.</li></ul></div>"""
            + ad("mid") + SRC +
            '<h2>다른 통화</h2><div class="related">' + "".join(f'<a href="/rates/{o["code"].lower()}/">{o["flag"]} {o["name"]}</a>' for o in CURRENCIES if o is not c)[:4000] + '</div>')
    dk = _date_kr(rates["date"])
    return dict(path=f"/rates/{code.lower()}/", h1=f"{c['short']} 환율 계산기", section="/rates/", scripts=["fx.js"],
                title=f"오늘 {c['short']} 환율 {v:,.2f}원 – {c['name']} 원화 계산기 ({dk})",
                desc=f"{dk} 기준 {c['name']}({code}) {label} = {v:,.2f}원. {c['short']}↔원화 계산기와 금액별 환산표, 최근 환율 추이를 매일 자동으로 갱신합니다.",
                lead=f"{josa(c['name'], '와', '과')} 원화를 바로 바꿔 계산합니다. 환율은 <b>매일 아침 자동 갱신</b>됩니다.",
                body=body, crumbs=[("/", "홈"), ("/rates/", "환율")], og=f"fx-{code.lower()}",
                og_big=f"{c['short']} 환율 {v:,.2f}원", og_small=f"{dk} 기준 · {label} 원화 환산", app="FinanceApplication")

# =================== 소개·정책 ===================
def STATIC_PAGES(email):
    contact = f'<a href="mailto:{email}">{email}</a>' if email else "(문의 이메일 준비 중)"
    about = f"""<div class="prose card">
<p><b>매일툴</b>은 글자수 세기, D-day, 만 나이, 타이머, QR 코드처럼 매일 찾게 되는 도구와 월급·대출·퇴직·이사 같은 돈 계산, 이미지·PDF·동영상 파일 작업을 설치나 회원가입 없이 바로 할 수 있도록 만든 무료 도구 모음입니다.</p>
<p>이름은 '매일 쓰는 도구'에서 왔습니다. 발음이 비슷해 '메일툴'로 찾는 분도 있지만, 이메일 도구가 아니라 매일 쓰는 도구라는 뜻입니다. 영어 이름은 MaeilTool이고 주소는 maeiltool.com입니다.</p>
<h2>이렇게 만듭니다</h2>
<ul><li>계산기는 관련 법령과 공단·한국은행이 발표한 요율을 기준으로 만들고, 페이지마다 계산 방법과 기준일을 적어 둡니다.</li>
<li>요율이나 기준금리가 바뀌면 계산식을 고칩니다. 환율은 매일 아침 자동으로 갱신합니다.</li>
<li>글자수 세기, QR 코드, 이미지 압축, PDF 합치기 등 대부분의 도구는 입력한 내용을 서버로 보내지 않고 이용자의 기기에서 처리합니다. 서버를 거치는 것은 동영상 GIF 변환뿐이며, 변환이 끝나면 바로 지웁니다.</li></ul>
<h2>주의</h2>
<p>모든 계산 결과는 참고용입니다. 실제 급여·대출·퇴직금은 회사, 금융기관, 관할 기관의 안내를 기준으로 확인하세요.</p>
<h2>문의</h2><p>오류 제보나 새 도구 제안은 {contact}로 보내 주세요.</p></div>"""
    privacy = f"""<div class="prose card">
<p>매일툴(이하 '사이트')은 이용자의 개인정보를 소중히 다루며, 다음과 같이 처리합니다. (시행일: 2026년 12월 5일)</p>
<h2>1. 수집하는 정보</h2>
<p>사이트는 회원가입이 없으며 이름, 연락처 같은 개인정보를 직접 수집하지 않습니다. 계산기에 입력한 숫자는 이용자의 브라우저 안에서만 계산되고 서버에 저장되지 않습니다. 결과 공유를 위해 입력값이 주소창(URL)에 담길 수 있으며, 이는 이용자가 링크를 공유할 때만 전달됩니다.</p>
<h2>2. 파일 처리</h2>
<p>이미지 압축과 PDF 합치기는 이용자의 기기에서 처리되며 파일이 서버로 전송되지 않습니다. 동영상 GIF 변환은 서버에서 처리하며, 업로드된 영상과 결과 파일은 변환이 끝나는 즉시 삭제하고 보관하지 않습니다.</p>
<h2>3. 자동으로 생성되는 정보</h2>
<p>서비스 운영과 보안을 위해 접속 IP, 브라우저 종류, 방문 일시 같은 접속 기록이 서버와 콘텐츠 전송망(CDN)에 일시적으로 남을 수 있습니다.</p>
<p>어떤 페이지가 많이 쓰이는지 알기 위해 사이트는 자체 방문 통계를 남깁니다. 기록하는 것은 방문 시각, 본 페이지 주소, 들어온 사이트의 도메인(예: google.com), 휴대폰인지 여부, 접속 국가, 그 페이지의 광고 자리 수, 홈 화면에 추가한 앱으로 열었는지, 사이트에서 처음 본 페이지인지, 링크에 붙은 캠페인 표시(utm), 그리고 카카오톡·네이버 같은 앱 안의 브라우저로 열었다면 그 앱 이름입니다. 같은 방문자를 하루 단위로 구분하기 위해 IP와 브라우저 정보를 매일 바뀌는 임의값과 섞어 되돌릴 수 없는 짧은 값으로 바꿔 저장하며, <b>IP와 브라우저 정보 원본은 저장하지 않습니다.</b> 이 값은 다음 날이 되면 같은 사람과도 연결되지 않습니다. 통계는 외부 분석 서비스로 보내지 않습니다. 운영자 본인의 방문을 통계에서 빼기 위해 들어온 요청의 IP를 운영자 주소와 메모리에서 비교하며, 이 비교에 쓴 IP도 저장하지 않습니다.</p>
<p>반응속도·타자 최고 기록, 최근 쓴 도구, 계산기에 마지막으로 넣은 값, 글자수 세기에 적던 글, 방문 통계 제외 설정 같은 편의 기능은 이용자 기기의 브라우저 저장소에만 보관되며 서버로 보내지 않습니다. 브라우저 데이터를 지우면 함께 지워집니다.</p>
<h2>4. 광고와 쿠키</h2>
<p>사이트는 Google AdSense 광고를 게재할 수 있습니다. Google을 비롯한 제3자 광고 사업자는 쿠키를 사용해 이용자의 이 사이트 및 다른 사이트 방문 기록을 바탕으로 광고를 게재합니다. Google의 광고 쿠키 사용으로 Google과 파트너는 이용자의 방문 기록에 맞는 광고를 보여 줄 수 있습니다.</p>
<p>이용자는 <a href="https://adssettings.google.com" rel="nofollow noopener">Google 광고 설정</a>에서 맞춤 광고를 끌 수 있으며, <a href="https://www.aboutads.info" rel="nofollow noopener">www.aboutads.info</a>에서 제3자 사업자의 맞춤 광고용 쿠키를 거부할 수 있습니다. 자세한 내용은 <a href="https://policies.google.com/technologies/ads?hl=ko" rel="nofollow noopener">Google 광고 정책</a>을 참고하세요. 브라우저 설정에서 쿠키 저장을 거부할 수도 있습니다.</p>
<h2>5. 외부 데이터</h2>
<p>환율 정보는 ExchangeRate-API에서 하루 한 번 받아 오며, 이 과정에서 이용자 정보는 전달되지 않습니다.</p>
<h2>6. 문의</h2>
<p>개인정보 관련 문의: {contact}</p>
<p>이 방침이 바뀌면 이 페이지에 알립니다.</p></div>"""
    contact_body = f"""<div class="prose card">
<p>매일툴에 대한 문의, 계산 오류 제보, 새 도구 제안은 아래 이메일로 보내 주세요. 보통 며칠 안에 답장합니다.</p>
<p style="font-size:20px"><b>{contact}</b></p>
<h2>이런 내용을 적어 주시면 빨리 확인할 수 있습니다</h2>
<ul><li>문제가 생긴 페이지 주소</li><li>넣은 값과 나온 결과, 기대한 결과</li><li>쓰신 기기와 브라우저 (예: 아이폰 사파리, 갤럭시 삼성 인터넷)</li></ul>
<p>계산기에 넣은 개인 금액이나 파일은 보내지 않으셔도 됩니다. 개인정보 처리에 관한 내용은 <a href="/privacy/">개인정보처리방침</a>을 참고하세요.</p></div>"""
    return [dict(path="/about/", alt="/en/about/", h1="매일툴 소개", title="매일툴 소개", desc="매일툴은 글자수 세기, D-day, 만 나이 같은 매일 쓰는 도구와 생활 돈 계산기, 파일 도구, 두뇌 게임을 설치·가입 없이 무료로 제공하는 사이트입니다.", body=about),
            dict(path="/privacy/", alt="/en/privacy/", h1="개인정보처리방침", title="개인정보처리방침", desc="매일툴이 어떤 정보를 처리하는지, 입력값이 서버로 가는지, 광고 쿠키를 어떻게 쓰는지와 거부 방법을 안내합니다.", body=privacy),
            dict(path="/contact/", h1="문의하기", title="문의하기", desc="매일툴 문의, 계산 오류 제보, 새 도구 제안을 받는 이메일 주소입니다.", body=contact_body)]


# =================== 연말정산 (2026년 귀속) ===================
def _chk(id_, label, note=""):
    return f'<label class="check ye-chk"><input type="checkbox" id="{id_}"><span>{label}{f"<small>{note}</small>" if note else ""}</span></label>'

def _grp(id_, title, body, open_=False):
    return f'<details class="ye-g" id="{id_}"{" open" if open_ else ""}><summary>{title}<em></em></summary><div class="ye-in">{body}</div></details>'

YEAREND = dict(
    slug="yearend", path="/calc/year-end-tax/", short="연말정산", icon="🧾", blurb="2026년 귀속 환급액 미리 계산",
    title="연말정산 계산기 – 2026년 귀속 환급액 미리 계산",
    h1="연말정산 계산기 (2026년 귀속)",
    desc="2027년 1~2월에 하는 2026년 귀속 연말정산을 미리 계산합니다. 총급여, 부양가족, 카드 사용액, 월세·연금저축·의료비·교육비를 넣으면 결정세액과 예상 환급액이 나옵니다.",
    lead="총급여와 공제 항목을 넣으면 <b>2026년 귀속 결정세액</b>과 <b>돌려받을 돈(또는 더 낼 돈)</b>을 계산합니다. 모르는 칸은 비워 두세요.",
    og_big="연말정산 계산기", og_small="2026년 귀속 · 예상 환급액 미리 계산",
    scripts=["yearend.js"],
    ui=(money_field("gross", "총급여 (연봉에서 비과세 식대 등을 뺀 금액)", value="40000000")
        + money_field("paid", "이미 낸 소득세 (기납부세액, 선택)")
        + _grp("g-fam", "가족", 
               _chk("spouse", "배우자 기본공제", "배우자 연 소득금액 100만 원 이하 (근로소득만 있으면 총급여 500만 원 이하)")
               + '<div class="row2">' + stepper("kids", "기본공제 받는 자녀 (20세 이하)", 0) + stepper("kidCredit", "그중 2006~2016년생", 0) + '</div>'
               + '<p class="hint">자녀세액공제는 2026년 귀속부터 9세 이상이고, 2017년생은 아동수당을 받으므로 빠집니다.</p>'
               + '<div class="row2">' + stepper("others", "그 밖의 부양가족 (부모님 등)", 0) + stepper("elder", "70세 이상 (1956년 이전 출생)", 0) + '</div>'
               + stepper("disabled", "장애인", 0)
               + seg("birth", [("0", "없음"), ("1", "첫째"), ("2", "둘째"), ("3", "셋째 이상")], "2026년에 출산·입양한 자녀")
               + _chk("marry", "결혼세액공제", "2024~2026년에 혼인신고를 했고 아직 받은 적 없음 (평생 한 번)")
               + _chk("single", "한부모 공제", "배우자 없이 기본공제 받는 자녀가 있음")
               + _chk("woman", "부녀자 공제", "여성으로 총급여 약 4,147만 원 이하이고, 배우자가 있거나 부양가족이 있는 세대주"), True)
        + _grp("g-card", "신용카드·체크카드·현금영수증",
               money_field("credit", "신용카드") + money_field("debit", "체크카드·현금영수증")
               + money_field("market", "전통시장 사용분") + money_field("transit", "대중교통 사용분")
               + '<div id="culture-field">' + money_field("culture", "도서·신문·공연·박물관·미술관·영화·체육시설") + '</div>'
               + '<p class="hint">전통시장·대중교통·문화 사용분은 신용카드 칸에 다시 넣지 마세요. 의료비는 카드로 냈어도 여기에도 넣어 둡니다.</p>', True)
        + _grp("g-house", "월세·주택청약",
               _chk("homeless", "무주택 세대주", "월세는 요건을 갖춘 세대주의 배우자도 받을 수 있음")
               + money_field("rent", "2026년에 낸 월세 합계") + money_field("subscription", "주택청약종합저축 납입액")
               + '<p class="hint" id="house-note"></p>')
        + _grp("g-pension", "연금저축·IRP", money_field("psave", "연금저축 납입액") + money_field("irp", "IRP(개인형 퇴직연금) 납입액"))
        + _grp("g-etc", "보험료·의료비·교육비·기부금",
               money_field("insure", "보장성 보험료 (자동차·실손·종신 등)")
               + money_field("medSelf", "의료비: 본인·6세 이하·65세 이상·장애인") + money_field("medOther", "의료비: 그 밖의 가족")
               + money_field("eduSelf", "교육비: 본인 (대학원 포함)")
               + '<div class="row2">' + money_field("eduSchool", "교육비: 유치원·초중고 자녀") + stepper("eduSchoolN", "해당 자녀 수", 0) + '</div>'
               + '<div class="row2">' + money_field("eduUniv", "교육비: 대학생 자녀") + stepper("eduUnivN", "해당 자녀 수", 0) + '</div>'
               + money_field("give", "기부금 (종교단체·공익단체 등)") + money_field("hometown", "고향사랑기부금"))
        + _grp("g-ins", "4대보험료 (자동 계산)",
               seg("insmode", [("auto", "자동 계산"), ("own", "직접 넣기")])
               + '<div id="ins-own" hidden>' + money_field("pension", "국민연금 (1년 합계)") + money_field("health", "건강·장기요양보험 (1년 합계)") + money_field("employ", "고용보험 (1년 합계)") + '</div>'
               + '<p class="hint">자동 계산은 2026년 근로자 요율로 어림합니다. 급여명세서나 원천징수영수증의 실제 금액을 넣으면 더 정확합니다.</p>')
        + '<div class="result" id="out" hidden><div class="k" id="k"></div><div class="big" id="big"></div><div class="sub" id="sub"></div>'
          '<div class="lines" id="lines"></div></div>'
          '<div class="ye-tips" id="tips-box" hidden><b>알아 두면 좋은 점</b><ul id="tips"></ul></div>'
          '<div class="btns"><button class="btn ghost" id="share" data-share="">결과 공유</button></div>'),
    content="""
<h2>계산 순서</h2>
<ol><li><b>근로소득금액</b> = 총급여 − 근로소득공제(총급여 구간별 70%~2%, 최대 2천만 원)</li>
<li><b>과세표준</b> = 근로소득금액 − 인적공제 − 국민연금 − 건강·고용보험 − 주택청약 − 신용카드 등 소득공제</li>
<li><b>산출세액</b> = 과세표준 × 기본세율(6~45%) − 누진공제</li>
<li><b>결정세액</b> = 산출세액 − 세액공제(근로소득·자녀·연금계좌·보험료·의료비·교육비·기부금·월세 등)</li>
<li>결정세액의 10%가 <b>지방소득세</b>로 붙고, 1년 동안 월급에서 미리 뗀 세금보다 적으면 그 차이를 돌려받습니다.</li></ol>
<h2>2026년 귀속에서 달라진 점</h2>
<div class="tscroll"><table>
<tr><th>항목</th><th>2025년 귀속</th><th>2026년 귀속</th></tr>
<tr><td>신용카드 등 기본 한도 (총급여 7천만 원 이하)</td><td>300만 원</td><td>자녀 1명 350만 원, 2명 이상 400만 원</td></tr>
<tr><td>신용카드 등 기본 한도 (7천만 원 초과)</td><td>250만 원</td><td>자녀 1명 275만 원, 2명 이상 300만 원</td></tr>
<tr><td>자녀세액공제 나이</td><td>8세 이상</td><td>9세 이상 (2017년생 제외)</td></tr>
<tr><td>고향사랑기부금 10만~20만 원 구간</td><td>15%</td><td>40%</td></tr>
<tr><td>교육비</td><td>소득이 있는 자녀는 제외</td><td>자녀 소득과 관계없이 공제, 초등 2학년 이하 예체능 학원비 추가</td></tr>
<tr><td>월세</td><td>세대주 1명만</td><td>주소가 다른 배우자도 요건을 갖추면 공제 (부부 합산 연 1,000만 원)</td></tr>
</table></div>
<p>자녀세액공제는 아동수당 지급 나이가 올라가는 데 맞춰 2027년 10세, 2028년 11세, 2029년 12세, 2030년부터 13세 이상으로 해마다 한 살씩 올라갑니다.</p>
<h2>주요 공제 한눈에 보기</h2>
<div class="tscroll"><table>
<tr><th>항목</th><th>공제</th><th>한도·조건</th></tr>
<tr><td>신용카드 등</td><td>총급여 25% 넘게 쓴 금액의 15%(신용)·30%(체크·현금·문화)·40%(전통시장·대중교통)</td><td>기본 한도 + 전통시장·대중교통·문화 추가 한도 300만 원(7천만 원 초과 200만 원)</td></tr>
<tr><td>연금저축·IRP</td><td>납입액의 15%(총급여 5,500만 원 이하) 또는 12%</td><td>연금저축 600만 원, IRP 합쳐 900만 원</td></tr>
<tr><td>월세</td><td>17%(총급여 5,500만 원 이하) 또는 15%</td><td>총급여 8천만 원 이하 무주택 세대주, 연 1,000만 원</td></tr>
<tr><td>의료비</td><td>총급여 3%를 넘는 금액의 15%</td><td>본인·6세 이하·65세 이상·장애인은 한도 없음, 그 밖의 가족 700만 원</td></tr>
<tr><td>교육비</td><td>15%</td><td>유치원·초중고 1명당 300만 원, 대학생 900만 원, 본인 한도 없음</td></tr>
<tr><td>보장성 보험료</td><td>12%</td><td>100만 원</td></tr>
<tr><td>자녀세액공제</td><td>1명 25만 원, 2명 55만 원</td><td>셋째부터 1명당 40만 원 더</td></tr>
<tr><td>출산·입양</td><td>첫째 30만 원, 둘째 50만 원, 셋째 이상 70만 원</td><td>그해 출산·입양한 자녀</td></tr>
<tr><td>결혼세액공제</td><td>50만 원</td><td>2024~2026년 혼인신고, 평생 한 번</td></tr>
<tr><td>주택청약</td><td>납입액의 40%</td><td>총급여 7천만 원 이하 무주택 세대주, 납입 300만 원까지</td></tr>
</table></div>
<h2>이 계산기가 다루지 않는 것</h2>
<ul><li>중소기업 취업자 소득세 감면, 주택 임차차입금·장기주택저당차입금 이자 공제, 정치자금기부금, 장애인 전용 보험, 난임 시술비 공제율(30%)은 넣지 않았습니다.</li>
<li>4대보험 자동 계산은 2026년 근로자 요율로 어림한 값입니다. 정확한 금액은 원천징수영수증이나 급여명세서를 보고 직접 넣으세요.</li>
<li>근로소득 외에 사업·금융 소득이 있거나 중도 입사·퇴사한 경우에는 결과가 달라질 수 있습니다.</li></ul>
<p class="note">기준: 소득세법·조세특례제한법(2026년 1월 1일 이후 소득분, 2026년 4월 21일 개정 자녀세액공제 나이 포함). 결과는 참고용이며, 실제 금액은 홈택스 연말정산 간소화 자료와 회사 정산 결과로 확인하세요.</p>
""",
    faq=[("2026년 귀속 연말정산은 언제 하나요?", "회사 근로자는 2027년 1월 중순 홈택스 간소화 자료가 열린 뒤 1~2월에 회사를 통해 정산하고, 2월 급여에서 환급받거나 추가로 냅니다. 회사 일정은 담당 부서에 확인하세요."),
         ("이미 낸 소득세는 어디서 보나요?", "작년 원천징수영수증의 '기납부세액' 또는 1년치 급여명세서의 소득세를 더하면 됩니다. 연말 전에 계산한다면 지금까지 낸 소득세에 남은 달 몫을 더해 넣으세요."),
         ("결정세액이 0원이면 어떻게 되나요?", "미리 낸 소득세와 지방소득세를 모두 돌려받습니다. 다만 세액공제가 산출세액보다 많아도 넘는 만큼을 더 돌려주지는 않습니다."),
         ("맞벌이 부부는 누가 공제받는 게 유리한가요?", "부양가족 인적공제는 보통 세율이 높은(총급여가 많은) 쪽이 유리하고, 카드 공제는 총급여 25% 문턱이 낮은 쪽에 몰아 쓰면 유리할 때가 많습니다. 두 사람 조건으로 각각 넣어 비교해 보세요.")],
)
CALCS.append(YEAREND)
