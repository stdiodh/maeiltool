// 연봉 실수령액 계산 (2026년 기준, 근로자 부담분)
const R = {
  pension: 0.0475, pensionMin: 410000, pensionMax: 6590000,   // 국민연금 9.5%의 절반, 기준소득월액 2026.7~2027.6
  health: 0.03595,                                             // 건강보험 7.19%의 절반
  ltcOfHealth: 0.9448 / 7.19,                                  // 장기요양 0.9448% (건강보험료에 연동)
  employ: 0.009,                                               // 고용보험(실업급여) 근로자 0.9%
};
const f10 = n => Math.floor(n / 10) * 10;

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
  const pb = Math.min(R.pensionMax, Math.max(R.pensionMin, Math.floor(taxable / 1000) * 1000));
  const pension = taxable > 0 ? f10(pb * R.pension) : 0;
  const health = f10(taxable * R.health);
  const ltc = f10(health * R.ltcOfHealth);
  const employ = f10(taxable * R.employ);
  const tax = incomeTaxMonthly(taxable, fam, kids);
  const local = f10(tax * 0.1);
  const total = pension + health + ltc + employ + tax + local;
  return {pension, health, ltc, employ, tax, local, total, net: monthly - total};
}

(function(){
  const {$, num, money, won, kor, seg, stepper, saveState, loadState, setMoney} = T;
  const s = loadState();
  const amt = $('#amt'), nontax = $('#nontax');
  if (s.a) amt.value = s.a; if (s.n) nontax.value = s.n;
  const mode = seg($('#mode'), () => { sync(); run(); });
  const sev = seg($('#sev'), run);
  if (s.m) mode.set(s.m); if (s.s) sev.set(s.s);
  const fam = stepper($('#fam'), 1, 11, run), kids = stepper($('#kids'), 0, 10, run);
  if (s.f) fam.set(+s.f); if (s.k) kids.set(+s.k);
  money(amt); money(nontax);
  const sync = () => { $('#amt-lbl').textContent = mode.get() === 'y' ? '연봉 (세전)' : '월급 (세전)'; $('#sev-field').hidden = mode.get() !== 'y';
    adds.forEach(b => b.textContent = '+' + kor(+b.dataset[mode.get()]).replace('원', '')); };
  const adds = document.querySelectorAll('[data-y]');
  adds.forEach(b => b.addEventListener('click', () => { setMoney(amt, num(amt) + +b.dataset[mode.get()]); run(); }));
  amt.addEventListener('input', run); nontax.addEventListener('input', run);
  sync();
  function run() {
    const a = num(amt);
    const monthly = mode.get() === 'y' ? a / (sev.get() === 'in' ? 13 : 12) : a;
    const r = salary({monthly, nontax: num(nontax), fam: fam.get(), kids: kids.get()});
    const out = $('#out');
    if (!a) { out.hidden = true; return; }
    out.hidden = false;
    $('#net').textContent = won(r.net);
    $('#net-sub').textContent = `연 ${kor(r.net * 12)} · 공제율 ${(r.total / monthly * 100).toFixed(1)}%`;
    const rows = [['국민연금', r.pension, '#8b5cf6'], ['건강보험', r.health, '#0a9c6a'], ['장기요양보험', r.ltc, '#3ec7a1'],
                  ['고용보험', r.employ, '#f5a524'], ['소득세', r.tax, '#e5484d'], ['지방소득세', r.local, '#f28b8e']];
    $('#lines').innerHTML = `<div class="line"><span>월 지급액</span><span>${won(monthly)}</span></div>` +
      rows.map(([k, v]) => `<div class="line"><span>${k}</span><span>-${won(v)}</span></div>`).join('') +
      `<div class="line total"><span>공제 합계</span><span>-${won(r.total)}</span></div>`;
    $('#bar').innerHTML = `<i style="width:${r.net / monthly * 100}%;background:var(--pri)"></i>` + rows.map(([, v, c]) => `<i style="width:${v / monthly * 100}%;background:${c}"></i>`).join('');
    $('#legend').innerHTML = `<span><b style="background:var(--pri)"></b>실수령</span>` + rows.map(([k, , c]) => `<span><b style="background:${c}"></b>${k}</span>`).join('');
    saveState({m: mode.get(), a: amt.value.replace(/,/g, ''), n: nontax.value.replace(/,/g, ''), f: fam.get(), k: kids.get(), s: mode.get() === 'y' ? sev.get() : ''});
    $('#share').dataset.share = `월 실수령액 ${won(r.net)}`;
  }
  run();
})();
