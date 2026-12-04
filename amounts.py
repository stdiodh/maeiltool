# 사람들이 그대로 검색하는 값마다 만든 개별 페이지 ("연봉 3000 실수령액")
# 숫자만 바꾼 껍데기가 되지 않도록, 페이지마다 그 값으로 실제 계산한 표와 비교를 넣는다.
from content import SALARY, _salary, money_field, seg, stepper

MIN_WAGE = 10320            # 2026 최저시급
MIN_HOURS = 209             # 주 40시간 + 주휴 기준 월 소정근로시간

# ---------- 연봉별 실수령액 ----------
# 검색이 몰리는 2,400만~6,000만은 100만 원 단위, 그 위는 500만 원 단위, 고연봉 몇 개
SALARY_AMOUNTS = list(range(2400, 6001, 100)) + list(range(6500, 10001, 500)) + [12000, 15000]

def man_label(man):
    """3000 → '3,000만 원', 10000 → '1억 원', 15000 → '1억 5,000만 원'"""
    eok, rest = divmod(man, 10000)
    if not eok:
        return f"{man:,}만 원"
    return f"{eok}억 원" if not rest else f"{eok}억 {rest:,}만 원"

def short_label(man):
    """제목용: 3000 → '3000', 10000 → '1억', 15000 → '1억5천'"""
    eok, rest = divmod(man, 10000)
    if not eok:
        return str(man)
    return f"{eok}억" + (f"{rest // 1000}천" if rest and rest % 1000 == 0 else (str(rest) if rest else ""))

def won(n):
    return f"{round(n):,}원"

def manwon(n):
    return f"{n / 1e4:,.0f}만 원"

def salary_path(man):
    return f"/calc/salary/{man}/"

def salary_page(man):
    a = man * 10000
    m = a / 12
    r = _salary(m)
    net, ded = r["net"], r["total"]
    ins = r["pension"] + r["health"] + r["ltc"] + r["employ"]
    taxes = r["tax"] + r["local"]
    i = SALARY_AMOUNTS.index(man)
    fams = [(f, _salary(m, fam=f)["net"]) for f in (1, 2, 3, 4)]
    sev_in = _salary(a / 13)["net"]
    no_meal = _salary(m, nontax=0)["net"]
    up1 = _salary((a + 1_000_000) / 12)["net"] - net
    up5 = _salary((a + 5_000_000) / 12)["net"] - net
    hourly = m / MIN_HOURS
    label, short = man_label(man), short_label(man)

    ui = SALARY["ui"].replace('value="40000000"', f'value="{a}"', 1)
    rows = [("국민연금 (4.75%)", r["pension"]), ("건강보험 (3.595%)", r["health"]), ("장기요양보험", r["ltc"]),
            ("고용보험 (0.9%)", r["employ"]), ("소득세 (간이세액표)", r["tax"]), ("지방소득세 (소득세의 10%)", r["local"])]
    near = [x for x in SALARY_AMOUNTS if abs(SALARY_AMOUNTS.index(x) - i) <= 4 and x != man]
    content = f"""
<h2>연봉 {label}, 매달 받는 돈은 {won(net)}</h2>
<p>연봉 {label}을 12개월로 나누면 세전 월급은 <b>{won(m)}</b>입니다. 여기서 4대보험 {won(ins)}과 소득세·지방소득세 {won(taxes)}, 모두 {won(ded)}을 떼면 통장에 들어오는 돈은 <b>월 {won(net)}</b>, 1년이면 약 <b>{manwon(net * 12)}</b>입니다. 세전 금액의 {net / m * 100:.1f}%를 받는 셈입니다.</p>
<div class="tscroll"><table>
<tr><th>항목</th><th>월 금액</th></tr>
<tr><td>세전 월급</td><td>{won(m)}</td></tr>
{"".join(f"<tr><td>{k}</td><td>-{won(v)}</td></tr>" for k, v in rows)}
<tr><td><b>월 실수령액</b></td><td><b>{won(net)}</b></td></tr></table></div>
<p class="note">2026년 요율, 부양가족 1명(본인), 비과세 식대 월 20만 원, 퇴직금 별도 기준입니다. 위 계산기에서 조건을 바꾸면 바로 다시 계산합니다.</p>
<h2>조건에 따라 이렇게 달라집니다</h2>
<div class="tscroll"><table>
<tr><th>조건</th><th>월 실수령액</th></tr>
{"".join(f"<tr><td>부양가족 {f}명{' (본인만)' if f == 1 else ''}</td><td>{won(v)}{'' if f == 1 else f'<br><small>+{won(v - net)}</small>'}</td></tr>" for f, v in fams)}
<tr><td>퇴직금 포함 연봉</td><td>{won(sev_in)}<br><small>-{won(net - sev_in)}</small></td></tr>
<tr><td>비과세 식대 없음</td><td>{won(no_meal)}<br><small>-{won(net - no_meal)}</small></td></tr></table></div>
<p>부양가족이 늘면 소득세가 줄어 실수령액이 늘어납니다. 반대로 연봉에 퇴직금이 포함돼 있으면 연봉의 1/13이 퇴직금으로 따로 쌓여 매달 받는 돈이 {won(net - sev_in)} 줄어듭니다.</p>
<h2>연봉이 오르면 실수령은 얼마나 늘까</h2>
<p>연봉이 100만 원 오르면 월 실수령액은 약 <b>{won(up1)}</b>, 500만 원 오르면 약 <b>{won(up5)}</b> 늘어납니다. 세전으로는 월 {won(1_000_000 / 12)}, {won(5_000_000 / 12)}이 오르지만 4대보험과 누진 소득세가 함께 늘기 때문입니다.</p>
<h2>시급으로 바꾸면</h2>
<p>주 40시간 근무(주휴 포함 월 209시간)로 나누면 세전 시급은 약 <b>{won(hourly)}</b>입니다. 2026년 최저시급 {MIN_WAGE:,}원의 {hourly / MIN_WAGE:.1f}배{"로, 최저임금보다 낮을 수 있으니 근로계약을 확인하세요" if hourly < MIN_WAGE else ""}입니다. 1년을 채우고 퇴사하면 퇴직금은 대략 한 달 치 평균임금인 {manwon(m)} 안팎입니다(<a href="/calc/severance/">퇴직금 계산기</a>로 정확히 계산할 수 있습니다).</p>
<h2>다른 연봉도 보기</h2>
<div class="related">{"".join(f'<a href="{salary_path(x)}">연봉 {man_label(x)}</a>' for x in near)}<a href="/calc/salary-table/">전체 표 보기</a></div>
"""
    faq = [(f"연봉 {label}이면 월급 실수령액은 얼마인가요?",
            f"2026년 기준 부양가족 1명, 비과세 식대 20만 원이면 매달 약 {won(net)}을 받습니다. 세전 월급 {won(m)}에서 4대보험과 세금 {won(ded)}을 뺀 금액입니다."),
           (f"연봉 {label}에 퇴직금이 포함돼 있으면요?",
            f"연봉을 13으로 나눠 월 {won(a / 13)}을 기준으로 계산하므로, 실수령액은 약 {won(sev_in)}입니다."),
           ("연말정산을 하면 달라지나요?",
            "매달 떼는 소득세는 간이세액표에 따른 예상치입니다. 연말정산에서 카드 사용액, 의료비, 교육비 공제 등을 반영해 실제 세금이 확정되고, 차액을 돌려받거나 더 냅니다.")]
    return dict(
        slug=f"salary-{man}", path=salary_path(man), short=f"연봉 {short} 실수령액", icon="💵",
        blurb=f"월 {manwon(net)}", title=f"연봉 {short} 실수령액 – 2026년 월 {manwon(net)} (공제 내역·조건별 비교)",
        h1=f"연봉 {label} 실수령액",
        desc=f"2026년 기준 연봉 {label}의 월 실수령액은 {won(net)}입니다. 국민연금·건강보험·고용보험·소득세 공제 내역과 부양가족·퇴직금 포함 여부에 따른 차이를 확인하세요.",
        lead=f"연봉 {label}이면 매달 <b>약 {won(net)}</b>을 받습니다. 조건을 바꿔 바로 다시 계산해 보세요.",
        og_big=f"연봉 {short} 실수령액", og_small=f"월 {won(net)} · 2026년 기준",
        scripts=SALARY["scripts"], ui=ui, content=content, faq=faq,
        base_slug="salary",
    )

def salary_pages():
    return [salary_page(x) for x in SALARY_AMOUNTS]
