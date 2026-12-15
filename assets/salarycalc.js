// 연봉 실수령액 계산식 (근로자 부담분). salary.js와 payday.js가 함께 씀. 기준 연도별 요율
const RATES = {
  2026: {pension: 0.0475, health: 0.03595, ltc: 0.9448, employ: 0.009},   // 국민연금 9.5%, 건강 7.19%, 장기요양 0.9448%
  2027: {pension: 0.05, health: 0.03595, ltc: 0.9994, employ: 0.009},     // 국민연금 10%(개정 국민연금법), 건강 7.19% 동결, 장기요양 0.9994%(2026.10.30 의결). 고용보험 인상안은 확정 전이라 0.9% 유지
};
const PB = {min: 410000, max: 6590000};   // 국민연금 기준소득월액 2026.7~2027.6 (2027.7 이후 값은 발표 전)
let R = RATES[2026];
const f10 = n => Math.floor(n / 10 + 1e-9) * 10;   // 3,300,000 × 0.009 = 29,699.999…처럼 소수 오차로 10원 덜 나오지 않게

// 근로소득 간이세액표(소득세법 시행령 별표2) 조회. 표 데이터는 assets/taxtable.js (TAXTABLE)
function tableTax(taxable, fam) {
  const t = window.TAXTABLE, k = taxable / 1000, col = Math.min(fam, 11) - 1;
  const cell = (row, c) => row[2 + c] || 0;
  let v;
  if (k < t.rows[0][0]) return 0;
  if (k < 10000) {
    let lo = 0, hi = t.rows.length - 1;                 // 이진 탐색
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (t.rows[m][0] <= k) lo = m; else hi = m - 1; }
    const row = t.rows[lo];
    v = cell(row, col);
    if (fam > 11) v = cell(row, 10) - (cell(row, 9) - cell(row, 10)) * (fam - 11);
  } else {
    const base = fam > 11 ? t.top[10] - (t.top[9] - t.top[10]) * (fam - 11) : t.top[col], X = taxable;
    if (X <= 1e7) v = base;
    else if (X <= 1.4e7) v = base + (X - 1e7) * 0.98 * 0.35 + 25000;
    else if (X <= 2.8e7) v = base + 1397000 + (X - 1.4e7) * 0.98 * 0.38;
    else if (X <= 3e7) v = base + 6610600 + (X - 2.8e7) * 0.98 * 0.40;
    else if (X <= 4.5e7) v = base + 7394600 + (X - 3e7) * 0.40;
    else if (X <= 8.7e7) v = base + 13394600 + (X - 4.5e7) * 0.42;
    else v = base + 31034600 + (X - 8.7e7) * 0.45;
  }
  return Math.max(0, v);
}
function incomeTaxMonthly(taxable, fam, kids) {
  let m = tableTax(taxable, fam);
  if (kids >= 1) m -= kids === 1 ? 20830 : 45830 + Math.max(0, kids - 2) * 33330;   // 8~20세 자녀 (2026.3.1~)
  return f10(Math.max(0, m));
}
function salary({monthly, nontax, fam, kids}) {
  const taxable = Math.max(0, monthly - nontax);
  const pb = Math.min(PB.max, Math.max(PB.min, Math.floor(taxable / 1000) * 1000));
  const pension = taxable > 0 ? f10(pb * R.pension) : 0;
  const health = f10(taxable * R.health);
  const ltc = f10(health * R.ltc / (R.health * 200));
  const employ = f10(taxable * R.employ);
  const tax = incomeTaxMonthly(taxable, fam, kids);
  const local = f10(tax * 0.1);
  const total = pension + health + ltc + employ + tax + local;
  return {pension, health, ltc, employ, tax, local, total, net: monthly - total};
}
