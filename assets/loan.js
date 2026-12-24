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
const MAX_MONTHS = 1200;   // 회차마다 한 줄씩 만들므로, 기간을 잘못 넣으면(예: 9억 개월) 화면이 멈춤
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
    T.chk(n > MAX_MONTHS ? '기간은 100년(1,200개월)까지 계산합니다. 기간을 줄여 주세요.' : unit.get() === 'y' && num(term) > 50 ? `기간 ${num(term)}년이 맞나요? 개월이라면 기간 단위를 '개월'로 바꾸세요.`
      : r > 25 ? `연 금리 ${r}%가 맞나요?` : '');
    if (!p || !n || n > MAX_MONTHS || r < 0) { out.hidden = true; last = null; vs(); T.how([], ''); return; }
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
    const i = r / 100 / 12, m = n - g, ip = (i * 100).toFixed(4).replace(/0+$/, '');
    T.how([
      ['월 이자율', `연 ${r}% ÷ 12`, `${ip}%`],
      ...(g ? [['거치 기간 매달 이자', `${won(p)} × ${ip}% (${g}개월, 원금은 그대로)`, won(p * i)]] : []),
      mt === 'eq' ? ['매달 상환액', `원금 × 월이율 ÷ (1 − (1 + 월이율)^−${m})`, won(first.pay)]
        : mt === 'prin' ? ['매달 갚는 원금', `${won(p)} ÷ ${m}개월`, won(p / m)] : ['매달 이자', `${won(p)} × ${ip}%`, won(p * i)],
      mt === 'bullet' ? ['마지막 달', `원금 ${won(p)} + 그달 이자`, won(p + p * i)] : ['첫 상환 달 이자', `남은 원금 ${won(p)} × ${ip}%`, won(first.int)],
      ['총 이자', `${res.rows.length}회차 이자를 모두 더함 (남은 원금이 줄수록 이자도 줄어듦)`, won(res.interest)],
    ], '은행 상환 방식 표준 산식(월 이자율 = 연 이율 ÷ 12) · 실제 은행은 날짜별(일할) 이자 계산과 원 단위 처리로 몇 원~몇백 원 다를 수 있습니다 · 기준일 2026. 12. 15.');
    saveState({p, r, t: num(term), u: unit.get(), mt, g: g || ''});
    $('#share').dataset.share = `${names[mt]} 월 ${won(first.pay)}, 총 이자 ${won(res.interest)}`;
    last = {t: `${kor(p).replace(/원$/, '')} · ${r}% · ${unit.get() === 'y' && n % 12 === 0 ? n / 12 + '년' : n + '개월'} · ${names[mt]}${g ? ` · 거치 ${g}개월` : ''}`,
      v: [{k: '첫 달 납입액', n: mt === 'bullet' ? res.rows[0].int : first.pay, up: false}, {k: '총 이자', n: res.interest, up: false}, {k: '총 상환액', n: res.total, up: false}]};
    vs();
  }
  // 거꾸로: 매달 낼 수 있는 돈으로 빌릴 수 있는 원금. 위의 금리·기간·상환 방식·거치 기간을 그대로 씀
  const cap = $('#cap');
  money(cap);
  function capRun() {
    const c = num(cap), r = num(rate) / 100 / 12, n = Math.round(num(term) * (unit.get() === 'y' ? 12 : 1)), out = $('#cap-out');
    const g = Math.min(Math.max(0, Math.round(num(grace))), Math.max(0, n - 1)), m = n - g, mt = method.get();
    if (!c || !n || n > MAX_MONTHS || r < 0) { out.textContent = ''; return; }
    let P;
    if (mt === 'eq') P = r ? c * (1 - Math.pow(1 + r, -m)) / r : c * m;     // 원리금균등 월 상환액 공식을 원금에 대해 푼 값
    else if (mt === 'prin') P = c / (1 / m + r);                            // 원금균등은 첫 달이 가장 크므로 첫 달 기준
    else P = r ? c / r : Infinity;                                           // 만기일시는 매달 이자만
    if (g && r) P = Math.min(P, c / r);                                      // 거치 기간에는 이자만 내므로 그것도 넘지 않게
    const cond = `연 ${num(rate)}%, ${unit.get() === 'y' && n % 12 === 0 ? n / 12 + '년' : n + '개월'}, ${names[mt]}${g ? `, 거치 ${g}개월` : ''}`;
    out.innerHTML = '';
    if (!isFinite(P)) { out.textContent = '금리가 0%인 만기일시 상환은 매달 낼 돈이 없어 한도를 계산할 수 없습니다.'; return; }
    const big = Math.floor(P / 10000) * 10000;
    const b = document.createElement('b'); b.textContent = `약 ${kor(big)}`;
    out.append(`${cond}이면 `, b, '까지 빌릴 수 있습니다. ');
    const go = document.createElement('button'); go.type = 'button'; go.className = 'linkbtn'; go.textContent = '이 금액으로 위에서 계산';
    go.onclick = () => { setMoney(P0, big); run(); P0.scrollIntoView({behavior: 'smooth', block: 'center'}); };
    out.append(go, document.createElement('br'));
    const note = document.createElement('small'); note.textContent = '실제 대출 한도는 은행의 DSR·LTV 심사로 따로 정해집니다.'; out.append(note);
  }
  const P0 = P;
  cap.addEventListener('input', capRun);
  [rate, term, grace].forEach(e => e.addEventListener('input', capRun));
  document.querySelectorAll('#unit button, #method button').forEach(b => b.addEventListener('click', capRun));
  let last = null;
  const vs = T.versus('loan', () => last);
  run(); capRun();
  T.opts(() => `${names[method.get()]} · ${Math.round(num(grace)) > 0 ? '거치 ' + Math.round(num(grace)) + '개월' : '거치 없음'}`);
})();
