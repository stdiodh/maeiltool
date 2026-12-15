// 이직 제안 비교: 지금 조건과 제안 조건의 월·연 실수령액, 퇴직금 1년치를 나란히. 실수령 계산식은 salarycalc.js
// 상여(연봉 밖)는 12달에 나눠 받는다고 보고 연 실수령을 셈 (실제로는 받는 달에 세금이 몰리지만 연말정산 뒤 1년 합계는 거의 같음)
// 퇴직금 1년치 = (월 임금 + 상여 ÷ 12) × 30일 ÷ (365 ÷ 12일). 연봉에 퇴직금이 포함된 계약은 연봉의 1/13
function offer({amt, sev, bonus, nontax}, fam) {
  const base = amt / (sev === 'in' ? 13 : 12);
  const m = salary({monthly: base, nontax, fam, kids: 0});
  const y = salary({monthly: base + bonus / 12, nontax, fam, kids: 0});
  const severance = sev === 'in' ? amt / 13 : (base + bonus / 12) * 30 / (365 / 12);
  const day = base / 209 * 8;   // 1일 통상임금 어림 (주 40시간, 월 209시간)
  return {base, net: m.net, yearNet: y.net * 12, severance, total: y.net * 12 + severance, day};
}

if (typeof document !== 'undefined') (function(){
  const {$, num, money, won, seg, stepper, saveState, loadState} = T;
  const s = loadState();
  const yr = seg($('#yr'), run);
  yr.set(s.y === '2026' || s.y === '2027' ? s.y : new Date() >= new Date(2027, 0, 1) ? '2027' : '2026');
  const fam = stepper($('#fam'), 1, 11, run);
  if (s.f) fam.set(+s.f);
  const side = p => {
    const el = k => $(`#${p}-${k}`);
    ['amt', 'bonus', 'nontax', 'leave'].forEach(k => { if (s[p + k] != null) el(k).value = s[p + k]; });
    ['amt', 'bonus', 'nontax'].forEach(k => money(el(k)));
    ['amt', 'bonus', 'nontax', 'leave'].forEach(k => el(k).addEventListener('input', run));
    const sev = seg(el('sev'), run); if (s[p + 'sev']) sev.set(s[p + 'sev']);
    return () => ({amt: num(el('amt')), bonus: num(el('bonus')), nontax: num(el('nontax')), leave: Math.min(40, Math.max(0, Math.round(num(el('leave'))))), sev: sev.get()});
  };
  const A = side('a'), B = side('b');
  const sign = n => (n > 0 ? '+' : n < 0 ? '−' : '') + won(Math.abs(n));
  function run() {
    R = RATES[yr.get()];
    const a = A(), b = B(), out = $('#out');
    T.chk([a, b].some(x => x.amt > 0 && x.amt < 12000000) ? '연봉 칸에 월급을 넣으셨나요? 1년 치 금액을 넣어 주세요.'
      : [a, b].some(x => x.amt && x.nontax * 12 >= x.amt) ? '비과세액은 한 달 금액입니다. 연봉보다 클 수 없습니다.' : '');
    if (!a.amt || !b.amt || [a, b].some(x => x.nontax * 12 >= x.amt)) { out.hidden = true; T.how([], ''); return; }
    out.hidden = false;
    const fa = offer(a, fam.get()), fb = offer(b, fam.get());
    const dm = fb.net - fa.net, dt = fb.total - fa.total;
    $('#k').textContent = '제안을 받아들이면';
    $('#big').textContent = `월 ${sign(Math.round(dm / 10) * 10)}`;
    $('#sub').textContent = `1년 합계(실수령 + 퇴직금) ${sign(Math.round(dt / 10000) * 10000).replace(/원$/, '')}원 · 연차 ${b.leave - a.leave ? (b.leave > a.leave ? '+' : '−') + Math.abs(b.leave - a.leave) + '일' : '같음'}`;
    const card = (h, x, f) => `<div class="jo-card"><h3>${h}</h3>` +
      [['연봉', won(x.amt) + (x.sev === 'in' ? ' (퇴직금 포함)' : '')], ['매달 세전', won(f.base)], ['월 실수령', won(f.net), 1],
       ['연 상여 (연봉 밖)', x.bonus ? won(x.bonus) : '없음'], ['연 실수령 (상여 포함)', won(f.yearNet)], ['퇴직금 1년치 (세전)', won(f.severance)],
       ['1년 합계', won(f.total), 2], ['연차', `${x.leave}일 · 하루 약 ${won(Math.round(f.day / 100) * 100)}`]]
        .map(([k, v, t]) => `<div class="line${t === 2 ? ' total' : ''}"><span>${k}</span><span>${t === 1 ? `<b>${v}</b>` : v}</span></div>`).join('') + '</div>';
    $('#lines').innerHTML = `<div class="jo-cols">${card('지금', a, fa)}${card('제안', b, fb)}</div>`;
    T.how([
      ['매달 세전', `연봉 ÷ 12 (퇴직금 포함 연봉은 ÷ 13): 지금 ${won(a.amt)} ÷ ${a.sev === 'in' ? 13 : 12}, 제안 ${won(b.amt)} ÷ ${b.sev === 'in' ? 13 : 12}`, `${won(fa.base)} / ${won(fb.base)}`],
      ['월 실수령', `매달 세전에서 ${yr.get()}년 4대보험·간이세액표 소득세를 뺌 (비과세 ${won(a.nontax)} / ${won(b.nontax)}, 가족 ${fam.get()}명)`, `${won(fa.net)} / ${won(fb.net)}`],
      ['연 실수령', '상여를 12달에 나눠 더한 월급으로 계산한 실수령 × 12', `${won(fa.yearNet)} / ${won(fb.yearNet)}`],
      ['퇴직금 1년치', '퇴직금 별도: (매달 세전 + 상여 ÷ 12) × 30일 ÷ 30.4일, 포함: 연봉 ÷ 13', `${won(fa.severance)} / ${won(fb.severance)}`],
      ['하루 임금 (연차 1일)', '매달 세전 ÷ 209시간 × 8시간', `${won(fa.day)} / ${won(fb.day)}`],
    ], '근거: 4대보험 요율·소득세법 시행령 별표2(실수령), 근로자퇴직급여 보장법 제8조(퇴직금), 최저임금법 시행령(월 209시간 환산) · 상여는 12달에 나눠 셈 · 기준일 2026. 12. 15.');
    const st = {y: yr.get(), f: fam.get()};
    [['a', a], ['b', b]].forEach(([p, x]) => { st[p + 'amt'] = x.amt; st[p + 'bonus'] = x.bonus || ''; st[p + 'nontax'] = x.nontax; st[p + 'leave'] = x.leave; st[p + 'sev'] = x.sev === 'in' ? 'in' : ''; });
    saveState(st);
    $('#share').dataset.share = `이직 제안 비교: 월 실수령 ${sign(Math.round(dm / 10) * 10)}, 1년 합계 ${sign(Math.round(dt / 10000) * 10000)}`;
  }
  T.opts(() => `가족 ${fam.get()}명 · ${yr.get()}년 요율`);
  run();
})();
