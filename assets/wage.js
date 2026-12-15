// 시급·주휴수당 계산
(function(){
  const {$, num, money, won, seg, stepper, saveState, loadState, setMoney} = T;
  const s = loadState(), wage = $('#wage'), hrs = $('#hrs');
  // 최저시급: 2026년 10,320원, 2027년 1월 1일부터 10,700원 (고용노동부 고시 2026.8.5)
  const Y27 = new Date() >= new Date(2027, 0, 1), MIN = Y27 ? 10700 : 10320;
  $('#low').textContent = `${Y27 ? 2027 : 2026}년 최저시급(${T.comma(MIN)}원)보다 낮습니다. 수습 3개월 감액(90%) 등 예외가 아니라면 최저임금법 위반일 수 있습니다.`;
  if (s.w) wage.value = s.w; else if (Y27) wage.value = '10700'; if (s.h) hrs.value = s.h;
  money(wage);
  const days = stepper($('#days'), 1, 7, run);
  if (s.d) days.set(+s.d);
  const tax = seg($('#tax'), run);
  if (s.t) tax.set(s.t);
  [wage, hrs].forEach(e => e.addEventListener('input', run));
  document.querySelectorAll('[data-w]').forEach(b => b.addEventListener('click', () => { setMoney(wage, +b.dataset.w); run(); }));
  const WEEKS = 365 / 7 / 12;   // 한 달 평균 4.345주
  function run() {
    const w = num(wage), h = Math.min(24, Math.max(0, num(hrs))), wk = h * days.get(), out = $('#out');
    T.chk(num(hrs) > 24 ? '하루는 24시간까지만 계산합니다. 하루 근무시간을 확인하세요.' : w >= 1000000 ? `시급 ${T.comma(w)}원이 맞나요? 월급이라면 아래 '받는 월급을 시급으로'에 넣으세요.` : '');
    if (!w || !wk) { out.hidden = true; T.how([], ''); return; }
    out.hidden = false;
    const paidH = wk >= 15 ? Math.min(wk, 40) / 40 * 8 : 0;          // 주휴시간
    const base = w * wk, ju = w * paidH, week = base + ju;
    const mh = Math.round((wk + paidH) * WEEKS);   // 월 환산 시간 (주 40시간이면 209시간, 노동부 방식)
    const month = mh * w;
    const cut = tax.get() === '33' ? 0.033 : 0;
    const net = v => Math.floor(v * (1 - cut) / 10) * 10;
    $('#k').textContent = cut ? '예상 월급 (3.3% 공제 후)' : '예상 월급 (세전)';
    $('#big').textContent = won(net(month));
    $('#sub').textContent = wk >= 15 ? `주 ${wk}시간 근무 · 주휴수당 포함` : `주 ${wk}시간: 주 15시간 미만이라 주휴수당이 없습니다`;
    $('#lines').innerHTML = [['주 근무시간', `${wk}시간`], ['주휴시간', `${+paidH.toFixed(2)}시간`], ['주급 (근무분)', won(base)], ['주휴수당 (주)', won(ju)],
      ['주급 합계', won(week)], ['월 환산 시간', `${mh}시간`]]
      .map(([k, v], i) => `<div class="line${i === 4 ? ' total' : ''}"><span>${k}</span><span>${v}</span></div>`).join('') +
      (cut ? `<div class="line"><span>3.3% 공제 (월)</span><span class="minus">-${won(Math.ceil(month * cut / 10) * 10)}</span></div>` : '');
    $('#low').hidden = w >= MIN;
    T.how([
      ['주 근무시간', `하루 ${h}시간 × ${days.get()}일`, `${wk}시간`],
      ['주휴시간', wk >= 15 ? `${Math.min(wk, 40)}시간 ÷ 40 × 8시간 (주 40시간까지만 셈)` : '주 15시간 미만이라 없음', `${+paidH.toFixed(2)}시간`],
      ['주휴수당 (주)', `시급 ${won(w)} × ${+paidH.toFixed(2)}시간`, won(ju)],
      ['월 환산 시간', `(${wk} + ${+paidH.toFixed(2)})시간 × 4.345주 (365 ÷ 7 ÷ 12), 반올림`, `${mh}시간`],
      ['월급 (세전)', `${mh}시간 × ${won(w)}`, won(month)],
      ...(cut ? [['3.3% 공제 후', `${won(month)} × (1 − 3.3%), 10원 미만 버림`, won(net(month))]] : []),
    ], `근거: 근로기준법 제55조·시행령 제30조(주 15시간 이상이면 주휴일 유급), 최저임금 ${Y27 ? '2027년 10,700원' : '2026년 10,320원'}(고용노동부 고시) · 기준일 2026. 12. 15.`);
    saveState({w, h: hrs.value, d: days.get(), t: tax.get() === '33' ? '33' : ''});
    $('#share').dataset.share = `시급 ${won(w)}, 월 ${won(net(month))}`;
  }
  // 거꾸로: 월급을 위의 근무시간(주휴 포함 월 환산 시간)으로 나눠 시급으로 바꾸고 최저시급과 견줌
  const mpay = $('#mpay');
  money(mpay);
  function revRun() {
    const out = $('#mpay-out'), m = num(mpay), h = Math.min(24, Math.max(0, num(hrs))), wk = h * days.get();
    out.textContent = '';
    if (!m || !wk) return;
    const paidH = wk >= 15 ? Math.min(wk, 40) / 40 * 8 : 0, mh = Math.round((wk + paidH) * WEEKS), hw = Math.floor(m / mh);
    const b = document.createElement('b'); b.textContent = `시급 약 ${won(hw)}`;
    out.append(`하루 ${h}시간, 주 ${days.get()}일(월 ${mh}시간)이면 `, b, '입니다. ');
    const ok = document.createElement('span');
    ok.textContent = hw >= MIN ? `${Y27 ? 2027 : 2026}년 최저시급(${T.comma(MIN)}원) 이상입니다.` : `${Y27 ? 2027 : 2026}년 최저시급(${T.comma(MIN)}원)보다 ${won(MIN - hw)} 적습니다.`;
    ok.style.color = hw >= MIN ? 'var(--good-text)' : 'var(--bad-text)'; ok.style.fontWeight = '600';
    out.append(ok);
  }
  mpay.addEventListener('input', revRun);
  hrs.addEventListener('input', revRun);
  document.querySelectorAll('#days button').forEach(x => x.addEventListener('click', () => setTimeout(revRun, 0)));
  run(); revRun();
})();
