// 연봉 실수령액 계산 (근로자 부담분). 기준 연도별 요율
const RATES = {
  2026: {pension: 0.0475, health: 0.03595, ltc: 0.9448, employ: 0.009},   // 국민연금 9.5%, 건강 7.19%, 장기요양 0.9448%
  2027: {pension: 0.05, health: 0.03595, ltc: 0.9994, employ: 0.009},     // 국민연금 10%(개정 국민연금법), 건강 7.19% 동결, 장기요양 0.9994%(2026.10.30 의결). 고용보험 인상안은 확정 전이라 0.9% 유지
};
const PB = {min: 410000, max: 6590000};   // 국민연금 기준소득월액 2026.7~2027.6 (2027.7 이후 값은 발표 전)
let R = RATES[2026];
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

(function(){
  const {$, num, money, won, kor, seg, stepper, saveState, loadState, setMoney} = T;
  const s = loadState();
  const amt = $('#amt'), nontax = $('#nontax');
  if (s.a) amt.value = s.a; if (s.n) nontax.value = s.n;
  const mode = seg($('#mode'), () => { sync(); run(); });
  const sev = seg($('#sev'), run);
  const yr = seg($('#yr'), run);
  yr.set(s.y === '2026' || s.y === '2027' ? s.y : new Date() >= new Date(2027, 0, 1) ? '2027' : '2026');
  if (s.m) mode.set(s.m); if (s.s) sev.set(s.s);
  const fam = stepper($('#fam'), 1, 11, run), kids = stepper($('#kids'), 0, 10, run);
  if (s.f) fam.set(+s.f); if (s.k) kids.set(+s.k);
  money(amt); money(nontax);
  // 모드가 바뀌면 금액 칸도 그 모드에 흔한 값으로 (연봉 4,000만 ↔ 월급 300만 ↔ 받고 싶은 실수령 300만). 사람이 고친 값은 그대로
  const DEF = {y: 40000000, m: 3000000, n: 3000000};
  let prevMode = mode.get();
  const sync = () => { const m = mode.get();
    if (m !== prevMode && num(amt) === DEF[prevMode]) setMoney(amt, DEF[m]);
    prevMode = m;
    $('#amt-lbl').textContent = {y: '연봉 (세전)', m: '월급 (세전)', n: '받고 싶은 월 실수령액'}[m]; $('#sev-field').hidden = m === 'm';
    adds.forEach(b => b.textContent = '+' + kor(+b.dataset[mode.get()]).replace('원', '')); };
  const adds = document.querySelectorAll('[data-y]');
  adds.forEach(b => b.addEventListener('click', () => { setMoney(amt, num(amt) + +b.dataset[mode.get()]); run(); }));
  amt.addEventListener('input', run); nontax.addEventListener('input', run);
  sync();
  function run() {
    const a = num(amt);
    R = RATES[yr.get()];
    $('#yr-note').textContent = yr.get() === '2027'
      ? '2027년: 국민연금 5%(연금개혁 일정), 장기요양보험 0.9994%(확정), 건강보험 동결. 고용보험은 1.0%로 올리는 정부안이 아직 확정되지 않아 0.9%로 계산합니다.'
      : '2026년 요율입니다. 2027년 1월부터 바뀌는 금액은 2027년 요율을 눌러 보세요.';
    const rev = mode.get() === 'n', per = sev.get() === 'in' ? 13 : 12, opt = {nontax: num(nontax), fam: fam.get(), kids: kids.get()};
    let monthly = mode.get() === 'y' ? a / per : a;
    // 실수령 → 연봉: 실수령이 목표 이상이 되는 가장 작은 세전 월급을 10원 단위로 찾음 (공제는 월급이 늘면 같이 늘어 순서가 유지됨)
    if (rev && a) {
      let lo = a, hi = a * 3 + 1e6;
      while (salary({monthly: hi, ...opt}).net < a && hi < 1e10) hi *= 2;
      while (hi - lo > 10) { const mid = Math.floor((lo + hi) / 20) * 10; if (salary({monthly: mid, ...opt}).net >= a) hi = mid; else lo = mid; }
      monthly = hi;
    }
    const r = salary({monthly, ...opt});
    const per12 = sev.get() === 'in' ? '퇴직금 포함' : '퇴직금 별도';
    $('#opts-sum').textContent = [mode.get() !== 'm' ? per12 : '', num(nontax) ? `비과세 ${kor(num(nontax)).replace(/원$/, '')}` : '비과세 없음',
      `가족 ${fam.get()}명` + (kids.get() ? `·자녀 ${kids.get()}` : ''), `${yr.get()}년`].filter(Boolean).join(' · ');
    warn(a, monthly);
    if (!a) {   // 빈 칸: 결과 자리는 남겨 두고 무엇을 하면 되는지 알려 줌
      $('#net-k').textContent = rev ? '필요한 세전 연봉' : '월 예상 실수령액'; $('#net').textContent = '-';
      $('#net-sub').textContent = '금액을 넣으면 바로 계산합니다.';
      ['#bar', '#legend', '#lines', '#src'].forEach(q => $(q).replaceChildren());
      last = null; vs(); return;
    }
    $('#net-k').textContent = rev ? `필요한 세전 연봉${per === 13 ? ' (퇴직금 포함)' : ''}` : '월 예상 실수령액';
    $('#net').textContent = rev ? won(Math.ceil(monthly * per / 10000) * 10000) : won(r.net);
    $('#net-sub').textContent = rev ? `세전 월급 ${won(monthly)} → 실수령 ${won(r.net)} · 공제율 ${(r.total / monthly * 100).toFixed(1)}%`
      : `연 ${kor(r.net * 12)} · 공제율 ${(r.total / monthly * 100).toFixed(1)}%`;
    const rows = [['국민연금', r.pension], ['건강보험', r.health], ['장기요양보험', r.ltc], ['고용보험', r.employ], ['소득세', r.tax], ['지방소득세', r.local]];
    $('#lines').innerHTML = `<div class="line"><span>월 지급액</span><span>${won(monthly)}</span></div>` +
      rows.map(([k, v]) => `<div class="line"><span>${k}</span><span>-${won(v)}</span></div>`).join('') +
      `<div class="line total"><span>공제 합계</span><span>-${won(r.total)}</span></div>`;
    // 막대는 실수령과 공제 두 칸만: 1% 안 되는 항목은 막대로 보이지 않아 자세한 금액은 아래 표가 맡음
    const np = r.net / monthly * 100, dp = 100 - np;
    $('#bar').innerHTML = `<i class="net" style="width:${np}%"></i><i class="ded" style="width:${dp}%"></i>`;
    $('#legend').innerHTML = `<span><b class="net"></b>실수령 ${np.toFixed(1)}%</span><span><b class="ded"></b>공제 ${dp.toFixed(1)}%</span>`;
    $('#src').textContent = `${yr.get()}년 4대보험 요율 · 소득세법 시행령 별표2 근로소득 간이세액표 기준 · 참고용`;
    saveState({y: yr.get(), m: mode.get(), a: amt.value.replace(/,/g, ''), n: nontax.value.replace(/,/g, ''), f: fam.get(), k: kids.get(), s: mode.get() !== 'm' ? sev.get() : ''});
    $('#share').dataset.share = rev ? `월 실수령 ${kor(a)}을 받으려면 세전 연봉 약 ${kor(Math.ceil(monthly * per / 10000) * 10000)}` : `월 실수령액 ${won(r.net)}`;
    last = {t: `${{y: '연봉', m: '월급', n: '실수령'}[mode.get()]} ${kor(a).replace(/원$/, '')}${mode.get() === 'y' && sev.get() === 'in' ? '(퇴직금 포함)' : ''} · ${yr.get()}년` + (fam.get() > 1 || kids.get() ? ` · 가족 ${fam.get()}명` + (kids.get() ? `·자녀 ${kids.get()}` : '') : ''),
      v: [{k: '월 실수령액', n: r.net, up: true}, {k: '4대보험', n: r.pension + r.health + r.ltc + r.employ, up: false}, {k: '세금', n: r.tax + r.local, up: false}, {k: '연 실수령액', n: r.net * 12, up: true}]};
    vs();
  }
  // 흔한 실수: 연봉 칸에 월급, 월급 칸에 연봉. 한 번 누르면 맞는 쪽으로 바꿔 계산
  const fix = $('#amt-fix');
  let fixTo = null;
  fix.addEventListener('click', () => { if (!fixTo) return; mode.set(fixTo); prevMode = fixTo; sync(); run(); amt.focus(); });
  function warn(a, monthly) {
    const m = mode.get(); let t = '', to = null;
    if (m === 'y' && a > 0 && a < 12000000) { t = `연봉 ${kor(a)}은 월 ${kor(Math.floor(a / 120000) * 10000)}쯤입니다. 월급을 넣으셨나요?`; to = 'm'; }
    else if ((m === 'm' || m === 'n') && a >= 30000000) { t = `한 달에 ${kor(a)}은 아주 큰 금액입니다. 연봉을 넣으셨나요?`; to = 'y'; }
    else if (a > 0 && m !== 'n' && num(nontax) >= monthly) t = '비과세액이 월급보다 큽니다. 조건 바꾸기에서 비과세액을 확인하세요.';
    fixTo = to; fix.hidden = !to; fix.textContent = to === 'm' ? '월급으로 계산' : '연봉으로 계산';
    $('#amt-warn-t').textContent = t; $('#amt-warn').hidden = !t;
  }
  let last = null;
  const vs = T.versus('salary', () => last);
  run();
})();
