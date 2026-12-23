// 퇴직금: 1일 평균임금 × 30일 × (재직일수 / 365), 퇴직소득세. 확인: node scripts/check_money.js
// 구간 표: [이 금액까지, 앞 구간까지의 공제, 앞 구간 끝, 이 구간의 비율]
const RT_YEARS = [[5, 0, 0, 1e6], [10, 5e6, 5, 2e6], [20, 15e6, 10, 25e5], [Infinity, 4e7, 20, 3e6]];   // 근속연수공제
const RT_PAY = [[8e6, 0, 0, 1], [7e7, 8e6, 8e6, .6], [1e8, 452e5, 7e7, .55], [3e8, 617e5, 1e8, .45], [Infinity, 1517e5, 3e8, .35]];   // 환산급여공제
const RT_RATE = [[14e6, .06, 0], [5e7, .15, 126e4], [88e6, .24, 576e4], [15e7, .35, 1544e4], [3e8, .38, 1994e4], [5e8, .4, 2594e4], [1e9, .42, 3594e4], [Infinity, .45, 6594e4]];
// 소득세법 제48조·제55조. years: 근속연수(1년 미만은 1년으로 올림). 소득세·지방소득세는 10원 미만 버림
function retireTax(sev, years) {
  const step = (tab, v) => { const [, add, from, rate] = tab.find(r => v <= r[0]); return add + (v - from) * rate; };
  const yd = Math.min(sev, step(RT_YEARS, years)), conv = (sev - yd) * 12 / years, base = Math.max(0, conv - step(RT_PAY, conv));
  const [, rate, less] = RT_RATE.find(r => base <= r[0]);
  const tax = Math.floor((base * rate - less) / 12 * years / 10 + 1e-6) * 10, local = Math.floor(tax / 100) * 10;
  return {yd, conv, base, tax, local, net: sev - tax - local};
}
// 입사일부터 퇴직일(마지막 근무일 다음 날)까지의 근속연수, 남는 달·날은 1년으로 올림
function serviceYears(start, quit) {
  let y = quit.getUTCFullYear() - start.getUTCFullYear();
  const md = d => d.getUTCMonth() * 100 + d.getUTCDate();
  return Math.max(1, md(quit) > md(start) ? y + 1 : y);
}

(function(){
  if (typeof document === 'undefined') return;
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
    const {from, quit, days: d3} = T.last3(b);                       // 퇴직일 = 마지막 근무일 다음 날, 퇴직 전 3개월 일수 (89~92일)
    const days = Math.round((quit - a) / D);                         // 재직일수
    const wages3 = num(pay) * 3 + num(bonus) * 3 / 12 + num(leave) * 3 / 12;
    const avg = wages3 / d3;
    const sev = avg * 30 * days / 365;
    const yrs = serviceYears(a, quit), t = retireTax(Math.round(sev), yrs), ok = days >= 365;
    const y = Math.floor(days / 365), rem = days - y * 365;
    $('#warn').hidden = days >= 365;
    $('#big').textContent = days >= 365 ? won(sev) : '0원';
    $('#sub').textContent = `재직 ${days.toLocaleString()}일 (약 ${y}년 ${rem}일)`;
    $('#lines').innerHTML = [
      ['1일 평균임금', avg], ['계속근로 1년당', avg * 30],
    ].map(([k, v]) => `<div class="line"><span>${k}</span><span>${typeof v === 'number' ? won(v) : v}</span></div>`).join('') +
      (ok ? `<div class="line"><span>퇴직소득세</span><span class="minus">−${won(t.tax)}</span></div><div class="line"><span>지방소득세</span><span class="minus">−${won(t.local)}</span></div>` : '') +
      `<div class="line total"><span>세금 빼고 받는 돈</span><span>${ok ? won(t.net) : '대상 아님'}</span></div>`;
    const fd = d => `${d.getFullYear()}. ${d.getMonth() + 1}. ${d.getDate()}.`;
    T.how([
      ['재직일수', `입사일 ${fd(a)}부터 퇴직일 ${fd(quit)}(마지막 근무일 다음 날) 전날까지`, `${days.toLocaleString()}일`],
      ['퇴직 전 3개월 임금', `월급 ${won(num(pay))} × 3` + (num(bonus) ? ` + 연 상여 ${won(num(bonus))} × 3/12` : '') + (num(leave) ? ` + 연차수당 ${won(num(leave))} × 3/12` : ''), won(wages3)],
      ['3개월 일수', `${fd(from)} ~ ${fd(new Date(quit.getTime() - D))}`, `${d3}일`],
      ['1일 평균임금', `${won(wages3)} ÷ ${d3}일`, won(avg)],
      ['퇴직금', days >= 365 ? `${won(avg)} × 30일 × ${days.toLocaleString()}일 ÷ 365` : '계속근로 1년(365일) 미만이라 법정 퇴직금 대상 아님', days >= 365 ? won(sev) : '0원'],
      ...(ok ? [
        ['환산급여', `(${won(sev)} − 근속연수공제 ${won(t.yd)}) × 12 ÷ ${yrs}년`, won(t.conv)],
        ['과세표준', `환산급여 − 환산급여공제 ${won(t.conv - t.base)}`, won(t.base)],
        ['퇴직소득세', `과세표준에 기본세율(6~45%)을 곱하고 ÷ 12 × ${yrs}년`, won(t.tax)],
        ['세금 빼고 받는 돈', `${won(sev)} − ${won(t.tax)} − 지방소득세 ${won(t.local)}`, won(t.net)]] : []),
    ], '근거: 근로자퇴직급여 보장법 제8조(1년에 30일분 평균임금), 근로기준법 제2조 제1항 제6호(평균임금 = 3개월 임금 ÷ 그 기간 총일수), 소득세법 제48조·제55조(퇴직소득세) · 기준일 2026. 12. 23.');
    saveState({st: start.value, en: end.value, p: num(pay), b: num(bonus) || '', l: num(leave) || ''});
    $('#share').dataset.share = ok ? `예상 퇴직금 ${kor(sev)} (세금 빼고 ${kor(t.net)})` : `예상 퇴직금 0원 (재직 ${days}일)`;
  }
  run();
  T.opts(() => `상여금 ${num(bonus) ? '연 ' + kor(num(bonus)) : '없음'} · 연차수당 ${num(leave) ? '연 ' + kor(num(leave)) : '없음'}`);
})();
