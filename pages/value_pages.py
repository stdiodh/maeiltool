"""사람들이 그대로 검색하는 값마다 만든 개별 페이지 ("연봉 3000 실수령액", "1995년생 나이")
숫자만 바꾼 껍데기가 되지 않도록, 페이지마다 그 값으로 실제 계산한 표와 비교를 넣는다."""
import datetime
from config import VALUE_PAGES
from core.salary import net_pay
from pages.calc_money import SALARY
from pages.calc_life import AGE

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
    r = net_pay(m)
    net, ded = r["net"], r["total"]
    ins = r["pension"] + r["health"] + r["ltc"] + r["employ"]
    taxes = r["tax"] + r["local"]
    i = SALARY_AMOUNTS.index(man)
    fams = [(f, net_pay(m, fam=f)["net"]) for f in (1, 2, 3, 4)]
    sev_in = net_pay(a / 13)["net"]
    no_meal = net_pay(m, nontax=0)["net"]
    up1 = net_pay((a + 1_000_000) / 12)["net"] - net
    up5 = net_pay((a + 5_000_000) / 12)["net"] - net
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
        slug=f"salary-{man}", path=salary_path(man), short=f"연봉 {short} 실수령액",
        blurb=f"월 {manwon(net)}", title=f"연봉 {short} 실수령액 – 2026년 월 {manwon(net)} (공제 내역·조건별 비교)",
        h1=f"연봉 {label} 실수령액",
        desc=f"2026년 기준 연봉 {label}의 월 실수령액은 {won(net)}입니다. 국민연금·건강보험·고용보험·소득세 공제 내역과 부양가족·퇴직금 포함 여부에 따른 차이를 확인하세요.",
        lead=f"연봉 {label}이면 매달 <b>약 {won(net)}</b>을 받습니다. 조건을 바꿔 바로 다시 계산해 보세요.",
        og_big=f"연봉 {short} 실수령액", og_small=f"월 {won(net)} · 2026년 기준",
        scripts=SALARY["scripts"], ui=ui, content=content, faq=faq,
        base_slug="salary", value_page=True,
    )

def salary_pages():
    return [salary_page(x) for x in SALARY_AMOUNTS]

# ---------- 출생 연도별 나이 ----------
BIRTH_YEARS = list(range(1960, 2021))
ZODIAC = ["원숭이", "닭", "개", "돼지", "쥐", "소", "호랑이", "토끼", "용", "뱀", "말", "양"]
GAN = "경신임계갑을병정무기"
JI = "신유술해자축인묘진사오미"

def age_path(y):
    return f"/calc/age/{y}/"

def pension_age(y):
    """국민연금 노령연금 수령 시작 나이 (출생 연도별)"""
    return 60 if y <= 1952 else 61 if y <= 1956 else 62 if y <= 1960 else 63 if y <= 1964 else 64 if y <= 1968 else 65

def age_page(y, today):
    t = today.year
    after, before = t - y, t - y - 1
    yy = y % 100
    near = [x for x in BIRTH_YEARS if abs(x - y) <= 4 and x != y]
    ani = ZODIAC[y % 12]
    ganji = GAN[y % 10] + JI[y % 12]
    school = y + 7              # 초등학교 입학 (만 6세가 된 다음 해 3월)
    events = [("초등학교 입학", school), ("중학교 입학", school + 6), ("고등학교 입학", school + 9),
              ("고등학교 졸업·대학 입학 (재수 없이)", school + 12), ("술·담배 살 수 있는 해 (연 나이 19세)", y + 19),
              ("국민연금 받기 시작하는 해", y + pension_age(y))]
    rows = "".join(f"<tr><td>{k}</td><td>{v}년</td><td>{'지남' if v < t else '올해' if v == t else f'{v - t}년 뒤'}</td></tr>" for k, v in events)
    content = f"""
<h2>{y}년생은 {t}년에 몇 살?</h2>
<p>{t}년 기준 {y}년생의 만 나이는 <b>올해 생일이 지났으면 {after}세</b>, <b>아직 생일 전이면 {before}세</b>입니다. 연 나이(현재 연도 − 출생 연도)는 {after}세, 예전 방식의 세는 나이는 {after + 1}세입니다.</p>
<div class="tscroll"><table>
<tr><th>구분</th><th>{y}년생 ({t}년)</th></tr>
<tr><td>만 나이 (생일 지남)</td><td><b>{after}세</b></td></tr>
<tr><td>만 나이 (생일 전)</td><td><b>{before}세</b></td></tr>
<tr><td>연 나이</td><td>{after}세</td></tr>
<tr><td>세는 나이</td><td>{after + 1}세</td></tr>
<tr><td>띠</td><td>{ani}띠 ({ganji}년)</td></tr>
<tr><td>학번 (재수 없이 입학 시)</td><td>{(school + 12) % 100:02d}학번</td></tr></table></div>
<p class="note">띠는 설날(또는 입춘)에 바뀐다고 보는 경우가 많아, 1~2월생은 한 해 앞 띠일 수 있습니다. 1~2월생은 예전 '빠른 년생'으로 한 해 일찍 입학했을 수 있습니다.</p>
<h2>{y}년생의 주요 연도</h2>
<div class="tscroll"><table><tr><th>일</th><th>연도</th><th>{t}년 기준</th></tr>{rows}</table></div>
<p>초등학교는 만 6세가 된 해의 다음 해 3월에 입학합니다. 국민연금 노령연금은 출생 연도에 따라 받기 시작하는 나이가 다르며, {y}년생은 만 {pension_age(y)}세부터입니다.</p>
<h2>다른 출생 연도 보기</h2>
<div class="related">{"".join(f'<a href="{age_path(x)}">{x}년생</a>' for x in near)}</div>
"""
    faq = [(f"{y}년생은 {t}년에 만 몇 살인가요?", f"생일이 지났으면 만 {after}세, 생일 전이면 만 {before}세입니다. 정확한 나이는 위 계산기에 생년월일을 넣으면 바로 나옵니다."),
           (f"{y}년생은 무슨 띠인가요?", f"{ganji}년, {ani}띠입니다. 다만 1~2월생은 설날 전이면 한 해 앞 띠로 보기도 합니다.")]
    ui = AGE["ui"].replace('<input type="date" id="birth">', f'<input type="date" id="birth" data-def="{y}-01-01">', 1)
    return dict(
        slug=f"age-{y}", path=age_path(y), short=f"{y}년생 나이", blurb=f"{t}년 만 {before}~{after}세",
        title=f"{y}년생 나이 – {t}년 만 나이 {after}세(생일 전 {before}세), {ani}띠, {yy:02d}년생",
        h1=f"{y}년생 나이 ({t}년 기준)",
        desc=f"{y}년생({yy:02d}년생)은 {t}년에 생일이 지났으면 만 {after}세, 생일 전이면 만 {before}세입니다. 연 나이·띠·학번과 초등학교 입학·국민연금 수령 연도까지 확인하세요.",
        lead=f"{y}년생은 {t}년에 <b>만 {after}세</b>(생일 전이면 {before}세)입니다. 아래 생년월일의 월·일을 내 생일로 바꾸면 정확히 계산합니다.",
        og_big=f"{y}년생 나이", og_small=f"{t}년 만 {after}세 · {ani}띠",
        scripts=AGE["scripts"], ui=ui, content=content, faq=faq, base_slug="age", value_page=True,
    )

def age_pages(today=None):
    today = today or datetime.date.today()
    return [age_page(y, today) for y in BIRTH_YEARS]

# ---------- 연봉별 실수령액 표 (/calc/salary-table/) ----------
def salary_table_page(ad):
    rows = []
    for man in list(range(2400, 10001, 200)) + [11000, 12000, 15000]:
        a = man * 10000
        r, old = net_pay(a / 12, year=2027), net_pay(a / 12)
        href = salary_path(man) if VALUE_PAGES and man in SALARY_AMOUNTS else f"/calc/salary/?m=y&a={a}&y=2027"   # 금액별 페이지가 공개돼 있으면 그리로
        rows.append(f'<tr><td><a href="{href}">{man:,}만</a></td><td><b>{r["net"]:,.0f}</b></td><td>−{round(old["net"]) - round(r["net"]):,}</td><td>{old["net"]:,.0f}</td>'
                    f'<td>{r["pension"] + r["health"] + r["ltc"] + r["employ"]:,}</td><td>{r["tax"] + r["local"]:,}</td><td>{r["net"] * 12 / 1e4:,.0f}만</td></tr>')
    r40, o40 = net_pay(40_000_000 / 12, year=2027), net_pay(40_000_000 / 12)
    body = ('<div class="card"><div class="tscroll"><table><thead><tr><th>연봉</th><th>2027년<br>월 실수령액</th><th>달라지는 돈</th><th>2026년<br>월 실수령액</th><th>2027년 4대보험</th><th>세금</th><th>2027년 연 실수령</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div><p class="note">단위: 원. 부양가족 1명(본인), 비과세 식대 월 20만 원, 퇴직금 별도 기준. 2027년 고용보험 요율과 간이세액표 개정은 발표 전이라 2026년 값으로 계산했습니다(2026년 12월 23일 기준). 연봉을 누르면 조건을 바꿔 계산할 수 있습니다.</p></div>'
            + ad("top") +
            f"""<div class="prose"><h2>2027년에는 왜 실수령액이 줄어드나요?</h2>
<p>국민연금 근로자 몫이 4.75%에서 <b>5%</b>로, 장기요양보험이 소득의 0.9448%에서 <b>0.9994%</b>(회사와 반씩 부담)로 오르기 때문입니다. 건강보험은 7.19%로 그대로입니다. 연봉 4,000만 원이면 월 실수령액이 {o40['net']:,.0f}원에서 {r40['net']:,.0f}원으로 <b>{round(o40['net']) - round(r40['net']):,}원</b> 줄어듭니다. 국민연금은 기준소득월액 659만 원까지만 매기므로, 연봉이 그보다 높으면 국민연금이 늘어나는 금액은 월 16,475원에서 멈춥니다. 출처와 발표 전 항목은 <a href="/calc/changes-2027/">2027년부터 바뀌는 것</a>에 있습니다.</p>
<h2>표 보는 법</h2>
<p>연봉을 12개월로 나눈 월급에서 국민연금(5%), 건강보험(3.595%), 장기요양보험, 고용보험(0.9%)과 근로소득 간이세액표에 따른 소득세·지방소득세를 뺀 금액입니다. 예를 들어 연봉 4,000만 원이면 월급 약 333만 원에서 4대보험 약 {r40['pension'] + r40['health'] + r40['ltc'] + r40['employ']:,}원과 세금 약 {r40['tax'] + r40['local']:,}원을 빼고 <b>월 {r40['net']:,.0f}원</b> 정도를 받습니다.</p>
<p>부양가족이 있거나 비과세 수당이 다르면 금액이 달라집니다. 내 조건으로 정확히 계산하려면 <a href="/calc/salary/">연봉 실수령액 계산기</a>를 이용하세요. 연봉이 오를수록 실수령 비율이 낮아지는 이유는 소득세가 누진세율(6~45%)이기 때문입니다.</p>
<h2>함께 보면 좋은 계산기</h2><div class="related"><a href="/calc/salary/">연봉 실수령액 계산기</a><a href="/calc/payslip/">급여명세서 계산기</a><a href="/calc/job-offer/">이직 제안 비교</a><a href="/calc/year-end-tax/">연말정산 계산기</a><a href="/calc/severance/">퇴직금 계산기</a><a href="/calc/wage/">주휴수당 계산기</a><a href="/calc/loan/">대출 이자 계산기</a></div></div>""")
    return dict(path="/calc/salary-table/", h1="2027 연봉 실수령액 표", title="2027 연봉 실수령액 표 – 2026년과 비교한 연봉별 월급",
                desc=f"2027년 4대보험 요율로 계산한 연봉별 월 실수령액 표. 연봉 4,000만 원이면 월 {r40['net']:,.0f}원으로 2026년보다 {round(o40['net']) - round(r40['net']):,}원 적습니다. 2,400만 원부터 1억 5천만 원까지 2026년과 나란히 봅니다.",
                lead="연봉 2,400만 원부터 1억 5천만 원까지 2027년에 <b>매달 받는 돈</b>을 2026년과 나란히 봅니다.",
                body=body, crumbs=[("/", "홈"), ("/calc/", "계산기")], og="salary-table", og_big="2027 연봉 실수령액 표",
                og_small="2,400만 ~ 1억 5천만 원 한눈에")
