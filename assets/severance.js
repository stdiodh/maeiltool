// 퇴직금: 1일 평균임금 × 30일 × (재직일수 / 365)
(function(){
  const {$, num, money, won, kor, saveState, loadState} = T;
  const s = loadState();
  const start = $('#start'), end = $('#end'), pay = $('#pay'), bonus = $('#bonus'), leave = $('#leave');
  const today = new Date(), iso = d => new Date(d.getTime() - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
  start.value = s.st || iso(new Date(today.getFullYear() - 3, today.getMonth(), today.getDate()));
  end.value = s.en || iso(today);
  if (s.p) pay.value = s.p; if (s.b) bonus.value = s.b; if (s.l) leave.value = s.l;
  [pay, bonus, leave].forEach(money);
  [start, end, pay, bonus, leave].forEach(e => e.addEventListener('input', run));
  const D = 864e5;
  function run() {
    const out = $('#out'), a = new Date(start.value), b = new Date(end.value);
    // 흔한 실수: 날짜 순서가 뒤바뀜, 월급 칸에 연봉
    T.chk(!isNaN(a) && !isNaN(b) && b < a ? '마지막 근무일이 입사일보다 빠릅니다. 두 날짜를 확인하세요.'
      : num(pay) >= 30000000 ? `월 급여 ${kor(num(pay))}은 아주 큰 금액입니다. 연봉이라면 12로 나눈 ${kor(Math.round(num(pay) / 12 / 10000) * 10000)}쯤을 넣으세요.` : '');
    if (isNaN(a) || isNaN(b) || b < a || !num(pay)) { out.hidden = true; $('#warn').hidden = true; T.how([], ''); return; }
    out.hidden = false;
    const quit = new Date(b.getTime() + D);                          // 퇴직일 = 마지막 근무일 다음 날
    const days = Math.round((quit - a) / D);                         // 재직일수
    const from = new Date(quit); from.setMonth(from.getMonth() - 3);
    const d3 = Math.round((quit - from) / D);                        // 퇴직 전 3개월 일수 (89~92일)
    const wages3 = num(pay) * 3 + num(bonus) * 3 / 12 + num(leave) * 3 / 12;
    const avg = wages3 / d3;
    const sev = avg * 30 * days / 365;
    const y = Math.floor(days / 365), rem = days - y * 365;
    $('#warn').hidden = days >= 365;
    $('#big').textContent = days >= 365 ? won(sev) : '0원';
    $('#sub').textContent = `재직 ${days.toLocaleString()}일 (약 ${y}년 ${rem}일)`;
    $('#lines').innerHTML = [
      ['퇴직 전 3개월 임금', wages3], ['3개월 일수', d3 + '일'], ['1일 평균임금', avg], ['계속근로 1년당', avg * 30],
    ].map(([k, v]) => `<div class="line"><span>${k}</span><span>${typeof v === 'number' ? won(v) : v}</span></div>`).join('') +
      `<div class="line total"><span>예상 퇴직금 (세전)</span><span>${days >= 365 ? won(sev) : '대상 아님'}</span></div>`;
    const fd = d => `${d.getFullYear()}. ${d.getMonth() + 1}. ${d.getDate()}.`;
    T.how([
      ['재직일수', `입사일 ${fd(a)}부터 퇴직일 ${fd(quit)}(마지막 근무일 다음 날) 전날까지`, `${days.toLocaleString()}일`],
      ['퇴직 전 3개월 임금', `월급 ${won(num(pay))} × 3` + (num(bonus) ? ` + 연 상여 ${won(num(bonus))} × 3/12` : '') + (num(leave) ? ` + 연차수당 ${won(num(leave))} × 3/12` : ''), won(wages3)],
      ['3개월 일수', `${fd(from)} ~ ${fd(new Date(quit.getTime() - D))}`, `${d3}일`],
      ['1일 평균임금', `${won(wages3)} ÷ ${d3}일`, won(avg)],
      ['퇴직금', days >= 365 ? `${won(avg)} × 30일 × ${days.toLocaleString()}일 ÷ 365` : '계속근로 1년(365일) 미만이라 법정 퇴직금 대상 아님', days >= 365 ? won(sev) : '0원'],
    ], '근거: 근로자퇴직급여 보장법 제8조(1년에 30일분 평균임금), 근로기준법 제2조 제1항 제6호(평균임금 = 3개월 임금 ÷ 그 기간 총일수) · 세전 · 기준일 2026. 12. 15.');
    saveState({st: start.value, en: end.value, p: num(pay), b: num(bonus) || '', l: num(leave) || ''});
    $('#share').dataset.share = `예상 퇴직금 ${kor(sev)}`;
  }
  run();
  T.opts(() => `상여금 ${num(bonus) ? '연 ' + kor(num(bonus)) : '없음'} · 연차수당 ${num(leave) ? '연 ' + kor(num(leave)) : '없음'}`);
})();
