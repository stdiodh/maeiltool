// 월급날 한눈에: 연봉·입사일·월급날로 다음 월급날, 실수령액, 연차, 지금 그만두면 퇴직금을 한 번에. 실수령 계산식은 salarycalc.js
(function(){
  const {$, num, money, won, kor, seg, stepper, saveState, loadState} = T;
  const s = loadState();
  const amt = $('#amt'), join = $('#join'), pday = $('#pday'), nontax = $('#nontax');
  const D = 864e5, today = new Date(); today.setHours(0, 0, 0, 0);
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const parse = v => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); return m ? new Date(+m[1], m[2] - 1, +m[3]) : null; };
  const fs = d => `${d.getFullYear() !== today.getFullYear() ? String(d.getFullYear()).slice(2) + '. ' : ''}${d.getMonth() + 1}. ${d.getDate()}.`;   // 결과 줄에 맞게 짧게
  const WD = '일월화수목금토', fmt = d => `${d.getFullYear() !== today.getFullYear() ? d.getFullYear() + '년 ' : ''}${d.getMonth() + 1}월 ${d.getDate()}일(${WD[d.getDay()]})`;
  const addM = (d, k) => { const y = d.getFullYear(), m = d.getMonth() + k, last = new Date(y, m + 1, 0).getDate(); return new Date(y, m, Math.min(d.getDate(), last)); };
  const yearly = y => Math.min(25, 15 + Math.floor((y - 1) / 2));
  if (s.a) amt.value = s.a; if (s.n) nontax.value = s.n; if (s.d) pday.value = s.d;
  join.value = s.j || iso(addM(today, -15));
  const fam = stepper($('#fam'), 1, 11, run), wk = seg($('#wknd'), run);
  if (s.f) fam.set(+s.f); if (s.w) wk.set(s.w);
  money(amt); money(nontax);
  [amt, join, pday, nontax].forEach(e => e.addEventListener('input', run));
  R = RATES[today >= new Date(2027, 0, 1) ? 2027 : 2026];

  // 이번 달(또는 다음 달) 월급날. 없는 날(31일 등)은 그달 말일, 주말이면 앞당기거나 미룸
  function nextPay(n) {
    for (let k = 0; k < 3; k++) {
      const y = today.getFullYear(), m = today.getMonth() + k;
      const d = new Date(y, m, Math.min(n, new Date(y, m + 1, 0).getDate())), w = d.getDay();
      if (w === 6) d.setDate(d.getDate() + (wk.get() === 'before' ? -1 : 2));
      if (w === 0) d.setDate(d.getDate() + (wk.get() === 'before' ? -2 : 1));
      if (d >= today) return {d, moved: w === 0 || w === 6};
    }
  }
  function run() {
    const a = num(amt), j = parse(join.value), n = Math.round(+pday.value);
    T.chk(a > 0 && a < 12000000 ? `연봉 ${kor(a)}은 월 ${kor(Math.floor(a / 120000) * 10000)}쯤입니다. 월급이 아니라 1년 치 금액을 넣어 주세요.`
      : j && j > today ? '입사일이 오늘보다 뒤입니다. 날짜를 확인해 주세요.' : !(n >= 1 && n <= 31) && pday.value !== '' ? '월급날은 1일부터 31일 사이로 넣어 주세요.' : '');
    const out = $('#out');
    if (!a || !j || j > today || !(n >= 1 && n <= 31)) { out.hidden = true; $('#go').hidden = true; T.how([], ''); return; }
    out.hidden = false; $('#go').hidden = false;
    const monthly = a / 12, r = salary({monthly, nontax: num(nontax), fam: fam.get(), kids: 0});
    const p = nextPay(n), left = Math.round((p.d - today) / D);
    $('#big').textContent = left ? `D-${left}` : '오늘';
    $('#sub').textContent = `${fmt(p.d)}${p.moved ? ' (주말이라 ' + (wk.get() === 'before' ? '앞당김' : '미룸') + ')' : ''} · 실수령 약 ${won(r.net)}`;
    // 근속·연차 (leave.js와 같은 규칙)
    let m = 0; while (addM(j, m + 1) <= today) m++;
    const y = Math.floor(m / 12), rm = m % 12;
    const leave = y ? [`${yearly(y)}일`, `${yearly(y + 1)}일 (${fs(addM(j, 12 * (y + 1)))})`]
                    : [`${Math.min(11, m)}일 (매달 1일씩)`, m < 11 ? `1일 (${fs(addM(j, m + 1))})` : `15일 (${fs(addM(j, 12))})`];
    // 오늘까지 일하고 그만둔다면 (severance.js와 같은 식, 상여·연차수당 없이 연봉 ÷ 12)
    const quit = new Date(today.getTime() + D), from = addM(quit, -3);
    const days = Math.round((quit - j) / D), d3 = Math.round((quit - from) / D), sev = monthly * 3 / d3 * 30 * days / 365;
    const one = new Date(addM(j, 12).getTime() - D), toOne = Math.round((one - today) / D);   // 입사 1년이 되는 전날까지 일하면 재직 365일
    const L = [
      ['세전 월급', won(monthly)], ['4대보험·세금', '-' + won(r.total)], ['월 실수령액', won(r.net)],
      ['근속 기간', y ? `${y}년 ${rm}개월` : `${rm}개월`], ['지금 생긴 연차', leave[0]], ['다음 연차', leave[1]],
      days >= 365 ? ['오늘 퇴사 시 퇴직금', won(sev)] : ['퇴직금 받으려면', `${fs(one)}까지 (${toOne}일)`],
    ];
    $('#lines').innerHTML = L.map(([k, v]) => `<div class="line"><span>${k}</span><span${String(v)[0] === '-' ? ' class="minus"' : ''}>${v}</span></div>`).join('');
    T.how([
      ['다음 월급날', `매달 ${n}일${n > 28 ? '(없는 달은 말일)' : ''}, 주말이면 ${wk.get() === 'before' ? '앞 금요일' : '다음 월요일'}`, fmt(p.d)],
      ['월 실수령액', `연봉 ${won(a)} ÷ 12 = ${won(monthly)}에서 4대보험·소득세 ${won(r.total)}을 뺌`, won(r.net)],
      ['연차', y ? `입사 ${y}년 지남: 15일 + 2년마다 1일 (최대 25일)` : '입사 1년 전에는 한 달 개근마다 1일 (최대 11일)', leave[0]],
      days >= 365 ? ['오늘 퇴사 시 퇴직금', `월급 × 3 ÷ ${d3}일 × 30일 × ${days.toLocaleString()}일 ÷ 365`, won(sev)]
        : ['퇴직금 생기는 날', `입사 1년(재직 365일)이 되는 날까지 일하면`, fs(one)],
    ], `근거: ${R === RATES[2027] ? 2027 : 2026}년 4대보험 요율·소득세법 시행령 별표2(실수령), 근로기준법 제60조(연차), 근로자퇴직급여 보장법 제8조(퇴직금) · 기준일 2026. 12. 15.`);
    // 같은 값을 그대로 들고 자세한 계산기로
    const q = o => new URLSearchParams(o).toString();
    $('#go-salary').href = '/calc/salary/?' + q({m: 'y', a, n: num(nontax), f: fam.get()});
    $('#go-leave').href = '/calc/annual-leave/?' + q({j: join.value});
    $('#go-sev').href = '/calc/severance/?' + q({st: join.value, en: iso(today), p: Math.round(monthly)});
    saveState({a, j: join.value, d: n, n: num(nontax), f: fam.get() > 1 ? fam.get() : '', w: wk.get() === 'after' ? 'after' : ''});
    $('#share').dataset.share = `다음 월급날까지 ${$('#big').textContent} · 월 실수령 약 ${kor(r.net)}`;
  }
  run();
  T.opts(() => `비과세 ${num(nontax) ? kor(num(nontax)).replace(/원$/, '') : '없음'} · 가족 ${fam.get()}명 · 주말이면 ${wk.get() === 'before' ? '앞당김' : '미룸'}`);
})();
