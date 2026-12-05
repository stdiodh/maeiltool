// 대출 이자 계산: 원리금균등, 원금균등, 만기일시
function schedule(P, ratePct, n, method, grace) {
  const r = ratePct / 100 / 12, rows = [];
  let bal = P;
  for (let i = 1; i <= grace; i++) rows.push({i, pay: bal * r, prin: 0, int: bal * r, bal});
  const m = n - grace;
  const pmt = r ? P * r / (1 - Math.pow(1 + r, -m)) : P / m;
  for (let i = 1; i <= m; i++) {
    const int = bal * r;
    let prin = method === 'eq' ? pmt - int : method === 'prin' ? P / m : (i === m ? bal : 0);
    if (i === m) prin = bal;
    bal -= prin;
    rows.push({i: grace + i, pay: prin + int, prin, int, bal: Math.max(0, bal)});
  }
  const interest = rows.reduce((a, x) => a + x.int, 0);
  return {rows, interest, total: P + interest};
}
(function(){
  const {$, num, money, won, kor, seg, saveState, loadState, setMoney} = T;
  const s = loadState();
  const P = $('#p'), rate = $('#rate'), term = $('#term'), grace = $('#grace');
  if (s.p) P.value = s.p; if (s.r) rate.value = s.r; if (s.t) term.value = s.t; if (s.g) grace.value = s.g;
  const unit = seg($('#unit'), run), method = seg($('#method'), run);
  if (s.u) unit.set(s.u); if (s.mt) method.set(s.mt);
  money(P);
  [P, rate, term, grace].forEach(e => e.addEventListener('input', run));
  document.querySelectorAll('[data-add]').forEach(b => b.addEventListener('click', () => { setMoney(P, num(P) + +b.dataset.add); run(); }));
  const names = {eq: '원리금균등', prin: '원금균등', bullet: '만기일시'};
  let showAll = false;
  $('#more').addEventListener('click', () => { showAll = !showAll; run(); });
  function run() {
    const p = num(P), r = num(rate), n = Math.round(num(term) * (unit.get() === 'y' ? 12 : 1));
    const g = Math.min(Math.max(0, Math.round(num(grace))), Math.max(0, n - 1));
    const out = $('#out');
    if (!p || !n || r < 0) { out.hidden = true; last = null; vs(); return; }
    out.hidden = false;
    const mt = method.get(), res = schedule(p, r, n, mt, g);
    const first = res.rows[g] || res.rows[0];
    $('#k').textContent = mt === 'bullet' ? '매달 내는 이자' : mt === 'prin' ? '첫 달 상환액 (매달 줄어듦)' : '매달 상환액';
    $('#big').textContent = won(mt === 'bullet' ? res.rows[0].int : first.pay);
    $('#sub').textContent = `${n}개월 동안 총 이자 ${kor(res.interest)}`;
    $('#lines').innerHTML = [['대출 원금', p], ['총 이자', res.interest], ['총 상환액', res.total]]
      .map(([k, v], i) => `<div class="line${i === 2 ? ' total' : ''}"><span>${k}</span><span>${won(v)}</span></div>`).join('');
    // 방식별 비교
    const cmp = ['eq', 'prin', 'bullet'].map(m => [m, schedule(p, r, n, m, g)]);
    const minI = Math.min(...cmp.map(([, x]) => x.interest));
    $('#cmp').innerHTML = cmp.map(([m, x]) => `<tr${m === mt ? ' style="font-weight:700"' : ''}><td>${names[m]}</td><td>${won(m === 'bullet' ? x.rows[0].int : x.rows[g].pay)}</td><td>${won(x.interest)}${x.interest === minI ? ' ✓' : ''}</td></tr>`).join('');
    const rows = showAll ? res.rows : res.rows.slice(0, 12);
    $('#sched').innerHTML = rows.map(x => `<tr><td>${x.i}회</td><td>${T.comma(x.pay)}</td><td>${T.comma(x.prin)}</td><td>${T.comma(x.int)}</td><td>${T.comma(x.bal)}</td></tr>`).join('');
    $('#more').hidden = res.rows.length <= 12;
    $('#more').textContent = showAll ? '접기' : `전체 ${res.rows.length}회차 보기`;
    saveState({p, r, t: num(term), u: unit.get(), mt, g: g || ''});
    $('#share').dataset.share = `${names[mt]} 월 ${won(first.pay)}, 총 이자 ${won(res.interest)}`;
    last = {t: `${kor(p).replace(/원$/, '')} · ${r}% · ${unit.get() === 'y' && n % 12 === 0 ? n / 12 + '년' : n + '개월'} · ${names[mt]}${g ? ` · 거치 ${g}개월` : ''}`,
      v: [{k: '첫 달 납입액', n: mt === 'bullet' ? res.rows[0].int : first.pay, up: false}, {k: '총 이자', n: res.interest, up: false}, {k: '총 상환액', n: res.total, up: false}]};
    vs();
  }
  let last = null;
  const vs = T.versus('loan', () => last);
  run();
})();
