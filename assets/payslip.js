// 월급 명세서 검사기: 명세서의 공제 6줄을 법정 계산값(salarycalc.js의 salary)과 줄마다 맞춰 봄
// 허용 오차 10원: 각 보험료·세액은 10원 미만을 버리는데(국민건강보험법 시행령 등), 회사 급여 프로그램이 원 단위에서 버리거나
// 반올림하면 10원 안쪽 차이가 생김. 이 차이는 '맞음'으로 봄 (docs/superpowers/specs/2026-12-15-adsense-features-design.md)
const PS_TOL = 10;
const PS_KEYS = [['pension', '국민연금'], ['health', '건강보험'], ['ltc', '장기요양보험'], ['employ', '고용보험'], ['tax', '소득세'], ['local', '지방소득세']];

// slip: {pension, health, ...} 명세서 값 (넣지 않은 줄은 null). 돌려주는 rows: [{key, name, slip, law, diff, ok, why}]
function checkSlip({pay, nontax, fam, kids}, slip) {
  const taxable = Math.max(0, pay - nontax);
  const law = salary({monthly: pay, nontax, fam, kids});
  const all = salary({monthly: pay, nontax: 0, fam, kids});   // 비과세를 빼지 않았을 때
  const near = (a, b) => Math.abs(a - b) <= PS_TOL;
  const base = (v, rate) => Math.round(v / rate / 1000) * 1000;   // 명세서 금액을 거꾸로 나눠 본 보험료 기준 금액
  const rows = PS_KEYS.map(([key, name]) => {
    const s = slip[key], l = law[key];
    if (s == null) return {key, name, slip: null, law: l};
    const diff = s - l, ok = near(s, l);
    let why = '';
    if (!ok) {
      if (nontax && near(s, all[key])) why = `비과세 ${T.comma(nontax)}원까지 넣어 계산한 값과 같습니다. 식대 등 비과세 항목이 과세로 처리됐는지 회사에 물어보세요.`;
      else if (key === 'pension') why = `명세서 금액은 기준소득월액 약 ${T.comma(base(s, R.pension))}원에 해당합니다. 국민연금은 이번 달 월급이 아니라 신고된 기준소득월액(보통 지난해 소득, 매년 7월에 바뀜)으로 냅니다. 입사 첫해나 연봉이 오른 해에는 이 차이가 흔합니다.`;
      else if (key === 'health') why = `명세서 금액은 보수월액 약 ${T.comma(base(s, R.health))}원에 해당합니다. 건강보험은 신고된 보수월액으로 떼고, 매년 4월에 지난해 실제 보수로 정산합니다. 4월 명세서라면 정산분이 더해지거나 빠졌을 수 있습니다.`;
      else if (key === 'ltc' && slip.health != null && near(s, f10(slip.health * R.ltc / (R.health * 200)))) why = '명세서의 건강보험료로 계산하면 맞습니다. 건강보험 줄의 차이가 그대로 옮겨 온 것입니다.';
      else if (key === 'employ') why = `명세서 금액은 보수 약 ${T.comma(base(s, R.employ))}원에 해당합니다. 고용보험은 그달 보수로 떼므로, 상여·수당이 함께 나온 달이면 지급 총액을 그 금액으로 넣어 보세요.`;
      else if (key === 'tax') why = taxWhy(s, taxable, fam, kids);
      else if (key === 'local' && slip.tax != null && near(s, f10(slip.tax * 0.1))) why = '명세서 소득세의 10%로는 맞습니다. 소득세 줄의 차이 때문입니다.';
      else why = '회사 급여 담당자에게 이 줄의 계산 기준을 물어보세요.';
    }
    return {key, name, slip: s, law: l, diff, ok, why};
  });
  return {rows, law};
}

// 소득세가 다를 때: 원천징수 80%·120% 선택, 신고된 부양가족·자녀 수가 다른 경우를 차례로 맞춰 봄
function taxWhy(s, taxable, fam, kids) {
  const base = incomeTaxMonthly(taxable, fam, kids);
  for (const [p, t] of [[80, '적게'], [120, '많이']]) if (base && Math.abs(f10(base * p / 100) - s) <= PS_TOL)
    return `간이세액표 금액의 ${p}%와 같습니다. 회사에 원천징수 비율을 ${p}%로 신청한 경우입니다(매달 ${t} 떼고 연말정산에서 맞춤). 직접 신청하지 않았다면 확인해 보세요.`;
  let best = null;
  for (let f = 1; f <= 11; f++) for (let k = 0; k <= Math.min(5, f - 1); k++) {
    if (f === fam && k === kids) continue;
    if (Math.abs(incomeTaxMonthly(taxable, f, k) - s) <= PS_TOL && (!best || Math.abs(f - fam) + Math.abs(k - kids) < Math.abs(best[0] - fam) + Math.abs(best[1] - kids))) best = [f, k];
  }
  if (best) return `부양가족 ${best[0]}명${best[1] ? `(8~20세 자녀 ${best[1]}명)` : ''}으로 계산한 값과 같습니다. 회사에 낸 '근로소득자 소득·세액 공제신고서'의 가족 수가 넣은 값과 다른지 확인하세요.`;
  return '상여·수당이 함께 나온 달은 그 달 지급액 전체로 세액을 정하고, 연말정산 환급·추징분이 더해진 달(보통 2~3월)도 다릅니다. 그런 달이 아니라면 회사에 신고된 부양가족 수와 원천징수 비율을 확인하세요.';
}

if (typeof document !== 'undefined') (function(){
  const {$, num, money, won, comma, seg, stepper, saveState, loadState} = T;
  const s = loadState();
  const pay = $('#pay'), nontax = $('#nontax');
  const fields = PS_KEYS.map(([k]) => $('#s-' + k));
  if (s.p) pay.value = s.p; if (s.n != null) nontax.value = s.n;
  PS_KEYS.forEach(([k], i) => { if (s[k] != null) fields[i].value = s[k]; });
  [pay, nontax, ...fields].forEach(e => { money(e); e.addEventListener('input', run); });
  const yr = seg($('#yr'), run);
  yr.set(s.y === '2026' || s.y === '2027' ? s.y : new Date() >= new Date(2027, 0, 1) ? '2027' : '2026');
  const fam = stepper($('#fam'), 1, 11, run), kids = stepper($('#kids'), 0, 10, run);
  if (s.f) fam.set(+s.f); if (s.k) kids.set(+s.k);
  const val = el => el.value.trim() === '' ? null : num(el);
  function run() {
    R = RATES[yr.get()];
    const p = num(pay), n = num(nontax);
    T.chk(p && n >= p ? '비과세 금액이 지급 총액보다 큽니다. 명세서의 지급 합계와 비과세 항목(식대 등)을 다시 확인하세요.'
      : p >= 30000000 ? `한 달 지급 총액 ${T.kor(p)}은 아주 큰 금액입니다. 연봉이 아니라 이번 달 명세서의 지급 합계를 넣으세요.` : '');
    const out = $('#out');
    if (!p || n >= p) { out.hidden = true; return; }
    out.hidden = false;
    const slip = {}; PS_KEYS.forEach(([k], i) => slip[k] = val(fields[i]));
    const {rows, law} = checkSlip({pay: p, nontax: n, fam: fam.get(), kids: kids.get()}, slip);
    const done = rows.filter(r => r.slip != null), bad = done.filter(r => !r.ok);
    $('#k').textContent = done.length ? `명세서 ${done.length}줄 검사` : '법정 공제액 (명세서 값을 넣으면 비교)';
    $('#big').textContent = !done.length ? won(law.total) : bad.length ? `${bad.length}줄이 다릅니다` : `${done.length}줄 모두 맞습니다`;
    $('#sub').textContent = !done.length ? `실수령 ${won(law.net)} · 아래 칸에 명세서 공제액을 넣어 보세요`
      : bad.length > 1 && bad.every(r => r.why.startsWith('비과세')) ? '모든 차이가 비과세를 빼지 않고 계산한 값과 같습니다'
      : bad.length ? bad.map(r => r.name).join(', ') + '에서 10원 넘게 차이 납니다' : `법정 계산과 10원 안쪽으로 같습니다`;
    $('#lines').innerHTML = rows.map(r => {
      const st = r.slip == null ? '<span class="ps-st">계산값</span>' : r.ok ? '<span class="ps-st ok">맞음</span>'
        : `<span class="ps-st bad">${r.diff > 0 ? '+' : '−'}${comma(Math.abs(r.diff))}원</span>`;
      const vals = r.slip == null ? `법정 ${won(r.law)}` : `명세서 ${won(r.slip)} · 법정 ${won(r.law)}`;
      return `<div class="ps-row"><div class="line"><span>${r.name}</span>${st}</div><div class="ps-v">${vals}</div>${r.why ? `<p class="ps-why">${r.why}</p>` : ''}</div>`;
    }).join('') + (done.length === 6 ? `<div class="line total"><span>명세서 공제 합계</span><span>${won(done.reduce((a, r) => a + r.slip, 0))}</span></div>` : '')
      + `<div class="line total"><span>법정 공제 합계</span><span>${won(law.total)}</span></div>`;
    $('#out .src').textContent = `${yr.get()}년 4대보험 요율 · 소득세법 시행령 별표2 근로소득 간이세액표 · 10원 안쪽 차이는 맞음으로 봄 · 참고용`;
    T.how([
      ['과세 대상 급여', `지급 총액 ${won(p)} − 비과세 ${won(n)}`, won(p - n)],
      ['국민연금', `기준소득월액(천 원 미만 버림, ${comma(PB.min)}~${comma(PB.max)}원) × ${(R.pension * 100).toFixed(2)}%`, won(law.pension)],
      ['건강보험', `과세 대상 급여 × ${(R.health * 100).toFixed(3)}%`, won(law.health)],
      ['장기요양보험', `건강보험료 × ${(R.ltc / (R.health * 2)).toFixed(2)}% (소득 대비 ${R.ltc}%의 절반)`, won(law.ltc)],
      ['고용보험', `과세 대상 급여 × ${(R.employ * 100).toFixed(1)}%`, won(law.employ)],
      ['소득세', `간이세액표 (과세 대상 ${comma(p - n)}원, 가족 ${fam.get()}명${kids.get() ? `, 자녀 ${kids.get()}명 공제` : ''})`, won(law.tax)],
      ['지방소득세', '소득세 × 10%', won(law.local)],
    ], '각 금액은 10원 미만을 버립니다. 근거: 국민연금법·국민건강보험법·노인장기요양보험법·고용보험법 보험료율 고시, 소득세법 시행령 별표2');
    saveState({p: num(pay), n: nontax.value.trim() === '' ? '' : n, f: fam.get(), k: kids.get(), y: yr.get(),
      ...Object.fromEntries(PS_KEYS.map(([k], i) => [k, slip[k] == null ? '' : slip[k]]))});
    $('#share').dataset.share = done.length ? `월급 명세서 검사: ${bad.length ? bad.length + '줄 차이' : done.length + '줄 모두 맞음'}` : `법정 공제 ${won(law.total)} · 실수령 ${won(law.net)}`;
  }
  T.opts(() => `가족 ${fam.get()}명` + (kids.get() ? `·자녀 ${kids.get()}` : '') + ` · ${yr.get()}년 요율`);
  run();
})();
