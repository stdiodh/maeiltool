"""월급에서 떼는 돈 계산 (미리 만드는 표·연봉별 쪽용). 화면의 계산은 assets/salarycalc.js.
규칙이나 요율을 바꾸면 양쪽을 같은 커밋에서 바꿈 (scripts/check_salary.js가 둘이 같은지 봄)."""
import json, math, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TAXTABLE = json.loads((ROOT / "data" / "taxtable.json").read_text())

def _f10(n): return math.floor(n / 10 + 1e-9) * 10   # 소수 오차로 10원 덜 나오지 않게 (salarycalc.js와 같음)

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

_RATES = {2026: (0.0475, 0.9448), 2027: (0.05, 0.9994)}   # 국민연금 근로자 몫, 장기요양(소득 대비 %). assets/salarycalc.js의 RATES와 같음

def net_pay(monthly, nontax=200000, fam=1, year=2026):
    """assets/salarycalc.js와 같은 계산 (자녀 0명)"""
    p_rate, l_rate = _RATES[year]
    taxable = max(0, monthly - nontax)
    pb = min(6590000, max(410000, taxable // 1000 * 1000))
    pension = _f10(pb * p_rate)
    health = _f10(taxable * 0.03595)
    ltc = _f10(health * l_rate / 7.19)
    employ = _f10(taxable * 0.009)
    tax = _f10(_table_tax(taxable, fam))
    local = _f10(tax * .1)
    total = pension + health + ltc + employ + tax + local
    return dict(pension=pension, health=health, ltc=ltc, employ=employ, tax=tax, local=local, total=total, net=monthly - total)
