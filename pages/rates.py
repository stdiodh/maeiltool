"""환율: /rates/ 모음과 통화별 계산기. 환율 값은 fetch_rates.py가 매일 받은 data/rates.json에서 build.py가 넣습니다."""
import datetime


CURRENCIES = [
    dict(code="USD", index=True, name="미국 달러", short="달러", flag="🇺🇸", per=1, dec=2, country="미국"),
    dict(code="JPY", index=True, name="일본 엔", short="엔화", flag="🇯🇵", per=100, dec=0, country="일본"),
    dict(code="EUR", index=True, name="유로", short="유로", flag="🇪🇺", per=1, dec=2, country="유럽"),
    dict(code="CNY", index=True, name="중국 위안", short="위안화", flag="🇨🇳", per=1, dec=2, country="중국"),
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
    if not c.get("index"): ad = lambda *a, **k: ""   # 검색 제외 쪽은 광고 스크립트도 없으니 빈 자리를 두지 않음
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
    # 숫자만 다른 통화 쪽이 '얇은 중복'으로 보이지 않게, 많이 찾는 4개만 검색에 둠 (나머지는 계산기로만 씀)
    return dict(path=f"/rates/{code.lower()}/", h1=f"{c['short']} 환율 계산기", section="/rates/", scripts=["fx.js"], noindex=not c.get("index"),
                title=f"오늘 {c['short']} 환율 {v:,.2f}원 – {c['name']} 원화 계산기 ({dk})",
                desc=f"{dk} 기준 {c['name']}({code}) {label} = {v:,.2f}원. {c['short']}↔원화 계산기와 금액별 환산표, 최근 환율 추이를 매일 자동으로 갱신합니다.",
                lead=f"{josa(c['name'], '와', '과')} 원화를 바로 바꿔 계산합니다. 환율은 <b>매일 아침 자동 갱신</b>됩니다.",
                body=body, crumbs=[("/", "홈"), ("/rates/", "환율")], og=f"fx-{code.lower()}",
                og_big=f"{c['short']} 환율 {v:,.2f}원", og_small=f"{dk} 기준 · {label} 원화 환산", app="FinanceApplication")
