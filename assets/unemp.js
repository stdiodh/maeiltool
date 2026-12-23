// 실업급여(구직급여) 계산. 확인: node scripts/check_money.js
// 이직한 해마다 최저시급과 기초일액 상한(고용보험법 시행령 제68조). 2027년 상한 개정안은 공포 전이라 지금 시행 중인 값을 씀
const UB_YEAR = {2026: {wage: 10320, cap: 113500}, 2027: {wage: 10700, cap: 113500}};
const UB_DAYS = {young: [120, 150, 180, 210, 240], old: [120, 180, 210, 240, 270]};   // 법 별표 1

// 주 소정근로시간 → 이직 전 1일 소정근로시간 (시행규칙 제91조의2). 주 15시간 이상이면 유급휴일(주휴) 시간을 더함
const ubHours = week => Math.min(8, (week >= 15 ? week * 1.2 : week) / 48 * 8);

// 하루 금액: 평균임금(상한까지)의 60%와 최저구직급여일액(최저시급 × 시간 × 80%) 중 큰 쪽 (법 제45조·제46조)
function ubDaily(pay, days3, week, year) {
  const y = UB_YEAR[year], avg = pay * 3 / days3, base = Math.min(avg, y.cap);
  const pct = Math.floor(base * 0.6 + 1e-6), min = Math.floor(ubHours(week) * y.wage * 0.8 + 1e-6);
  return {avg, pct, min, daily: Math.max(pct, min), kind: pct < min ? 'min' : avg > y.cap ? 'cap' : 'pct'};
}

// 이직일 다음 날부터 12개월 안에서만 주므로, 모두 받으려면 늦어도 이날 신고해야 함 (대기 7일 + 받는 날수)
function ubLastApply(last, days) {
  const end = new Date(last); end.setUTCFullYear(end.getUTCFullYear() + 1);
  if (end.getUTCDate() !== last.getUTCDate()) end.setUTCDate(0);   // 2월 29일 → 이듬해 2월 28일
  return {end, apply: new Date(end.getTime() - (days + 6) * 864e5)};
}

(function(){
  if (typeof document === 'undefined') return;
  const {$, num, money, won, kor, seg, saveState, loadState} = T, D = 864e5;
  const s = loadState(), last = $('#last'), pay = $('#pay'), term = $('#term'), week = $('#week');
  const now = new Date(Date.now() + 9 * 36e5), iso = d => d.toISOString().slice(0, 10);   // 한국 날짜
  const fd = d => `${d.getUTCFullYear()}. ${d.getUTCMonth() + 1}. ${d.getUTCDate()}.`;
  last.value = s.d || iso(now);
  if (s.p) pay.value = s.p; if (s.t) term.value = s.t; if (s.h) week.value = s.h;
  if (s.a) $('#age').dataset.value = s.a; if (s.w) $('#why').dataset.value = s.w;
  money(pay);
  const age = seg($('#age'), run), why = seg($('#why'), run);
  [last, pay, term, week].forEach(e => e.addEventListener('input', run));
  document.querySelectorAll('[data-end]').forEach(b => b.addEventListener('click', () => {   // 이번 달·다음 달 말일
    last.value = iso(new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() + 1 + +b.dataset.end, 0))); run();
  }));
  function run() {
    const out = $('#out'), d = new Date(last.value + 'T00:00:00Z'), h = num(week), p = num(pay), yr = d.getUTCFullYear(), more = $('#ub-more');
    T.chk(p >= 3e7 ? `월급 ${kor(p)}은 아주 큰 금액입니다. 연봉이라면 12로 나눈 ${kor(Math.round(p / 12 / 1e4) * 1e4)}쯤을 넣으세요.`
      : !(h > 0 && h <= 40) ? '일주일 근무시간은 1~40시간으로 넣으세요. 연장근로는 빼고 계약서에 적힌 시간입니다.'
      : last.value && !UB_YEAR[yr] ? '2026년과 2027년에 그만두는 경우만 계산합니다. 마지막 근무일을 확인하세요.' : '');
    $('#self').hidden = why.get() !== 'self';
    if (isNaN(d) || !p || !(h > 0 && h <= 40) || !UB_YEAR[yr]) { out.hidden = more.hidden = true; T.how([], ''); return; }
    out.hidden = more.hidden = false;
    const q = T.last3(d), r = ubDaily(p, q.days, h, yr), days = UB_DAYS[age.get()][+term.value], total = r.daily * days, lim = ubLastApply(d, days);
    $('#k').textContent = why.get() === 'self' ? '정당한 사유가 인정되면 모두' : '모두 받으면';
    $('#big').textContent = won(total);
    $('#sub').textContent = `하루 ${won(r.daily)} × ${days}일`;
    $('#lines').innerHTML = [
      ['하루 금액', won(r.daily) + {min: ' (하한액)', cap: ' (상한액)', pct: ''}[r.kind]],
      ['28일마다 받는 돈', won(r.daily * 28)],
      ['받는 날수', `${days}일 (약 ${Math.round(days / 30)}개월)`],
    ].map(([k, v]) => `<div class="line"><span>${k}</span><span>${v}</span></div>`).join('') +
      `<div class="line total"><span>늦어도 신청할 날</span><span>${fd(lim.apply)}</span></div>`;
    // 같은 조건으로 해만 바꿔 비교
    $('#ub-cmp').innerHTML = [2026, 2027].map(y => {
      const v = ubDaily(p, q.days, h, y).daily;
      return `<tr${y === yr ? ' class="on"' : ''}><th scope="row">${y}년${y === yr ? ' (지금)' : ''}</th><td>${won(v)}</td><td>${won(v * days)}</td></tr>`;
    }).join('');
    const gap = (ubDaily(p, q.days, h, 2027).daily - ubDaily(p, q.days, h, 2026).daily) * days;
    $('#ub-cmp-t').textContent = gap > 0 ? `2027년에 그만두면 모두 ${won(gap)} 더 받습니다` : '두 해의 금액이 같습니다';
    const step = (t, b) => `<li><b>${t}</b><span>${b}</span></li>`;
    $('#ub-steps').innerHTML =
      step(`${fd(new Date(d.getTime() + D))}부터`, '고용24에서 구직 등록을 하고 고용센터에 실업을 신고합니다. 회사가 이직확인서를 냈는지도 확인합니다.')
      + step('신고한 날부터 7일', '대기기간이라 돈이 나오지 않습니다.')
      + step('그 뒤 1~4주마다', '실업인정일에 구직 활동을 확인받으면 그동안의 날수만큼 들어옵니다.')
      + step(`${fd(lim.end)}까지`, `이날이 지나면 받을 날이 남아 있어도 끝납니다. 그래서 ${fd(lim.apply)}보다 늦게 신청하면 늦은 날만큼 줄어듭니다.`);
    const hrs = Math.round(ubHours(h) * 100) / 100, y = UB_YEAR[yr];
    T.how([
      ['1일 평균임금', `${won(p)} × 3 ÷ ${q.days}일 (${fd(q.from)} ~ ${fd(d)})`, won(r.avg)],
      ['평균임금의 60%', r.avg > y.cap ? `상한 ${won(y.cap)} × 60%` : `${won(r.avg)} × 60%`, won(r.pct)],
      ['하한액', `${yr}년 최저시급 ${won(y.wage)} × 하루 ${hrs}시간 × 80%`, won(r.min)],
      ['하루 금액', '위 두 금액 중 큰 쪽', won(r.daily)],
      ['모두 받으면', `${won(r.daily)} × ${days}일`, won(total)],
    ], '근거: 고용보험법 제45조·제46조·제48조·제49조·제50조와 별표 1, 시행령 제68조, 시행규칙 제91조의2 · 기준일 2026. 12. 23.');
    saveState({d: last.value, p, t: term.value, a: age.get() === 'young' ? '' : age.get(), w: why.get() === 'out' ? '' : why.get(), h: h === 40 ? '' : h});
    $('#share').dataset.share = `예상 실업급여 하루 ${won(r.daily)} × ${days}일, 모두 ${kor(total)}`;
  }
  T.opts(() => `주 ${num(week)}시간 근무`);
  run();
})();
