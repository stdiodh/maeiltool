// 예금·적금 이자: 단리·월복리, 이자에서 세금을 뺀 만기 금액
(function(){
  const {$, $$, num, money, won, kor, seg, saveState, loadState} = T;
  const s = loadState(), amt = $('#amt'), rate = $('#rate'), mon = $('#mon');
  if (s.a) amt.value = s.a; if (s.r) rate.value = s.r; if (s.n) mon.value = s.n;
  money(amt);
  // 기본값 그대로면 종류에 맞는 금액으로 바꿈 (적금 월 50만 ↔ 예금 1천만)
  const kind = seg($('#kind'), v => { const d = {save: 500000, dep: 10000000}; if (num(amt) === d[v === 'save' ? 'dep' : 'save']) T.setMoney(amt, d[v]); sync(); run(); }), calc = seg($('#calc'), run), tax = seg($('#tax'), run);
  if (s.k) kind.set(s.k); if (s.c) calc.set(s.c); if (s.t) tax.set(s.t);
  const R = el => { const v = parseFloat(String(el.value).replace(/,/g, '')); return isFinite(v) ? v : NaN; };
  function sync() { $('#amt-lbl').textContent = kind.get() === 'save' ? '월 납입액' : '맡길 돈 (원금)'; }
  function chips() { $$('[data-m]').forEach(b => b.setAttribute('aria-pressed', b.dataset.m === String(parseInt(mon.value, 10)))); }
  function run() {
    chips();
    const out = $('#out'), M = num(amt), r = R(rate), n = Math.round(R(mon));
    T.chk(r > 10 && r <= 30 ? `연 이자율 ${r}%가 맞나요?` : kind.get() === 'save' && M >= 100000000 ? `매달 ${kor(M)}씩 넣는 적금이 맞나요? 한 번에 맡기는 돈이면 '예금'을 고르세요.` : '');
    if (!M || !(r >= 0 && r <= 30) || !(n >= 1 && n <= 600)) {
      out.hidden = !M;
      if (M) { $('#big').textContent = '-'; $('#sub').textContent = '이자율은 0~30%, 기간은 1~600개월로 넣어 주세요.'; $('#lines').innerHTML = ''; }
      return;
    }
    out.hidden = false;
    const i = r / 100 / 12, save = kind.get() === 'save', comp = calc.get() === 'comp';
    const principal = save ? M * n : M;
    let interest;
    if (save) interest = comp ? (i ? M * ((1 + i) * (Math.pow(1 + i, n) - 1) / i - n) : 0) : M * i * n * (n + 1) / 2;
    else interest = comp ? M * (Math.pow(1 + i, n) - 1) : M * i * n;
    const tr = +tax.get() / 1000;                                       // 154 → 15.4%
    const t = Math.floor(interest * tr / 10) * 10;                       // 세금은 10원 아래를 버림
    const after = interest - t;
    $('#big').textContent = won(principal + after);
    $('#sub').textContent = `원금 ${kor(principal)} + 세후 이자 ${kor(after)}`;
    const L = [['원금 합계', won(principal)], ['세전 이자', won(interest)], [`이자 세금 (${(tr * 100).toFixed(1).replace(/\.0$/, '')}%)`, t ? '−' + won(t) : '0원'], ['세후 이자', won(after)]];
    if (save) L.push(['같은 총액을 처음에 한꺼번에 예금했다면', `세전 이자 ${won(comp ? principal * (Math.pow(1 + i, n) - 1) : principal * i * n)}`]);
    $('#lines').innerHTML = L.map(([k, v], x) => `<div class="line${x === 3 ? ' total' : ''}"><span>${k}</span><span>${v}</span></div>`).join('');
    const ipc = (i * 100).toFixed(4).replace(/0+$/, '').replace(/\.$/, '');
    T.how([
      ['월 이자율', `연 ${r}% ÷ 12`, `${ipc}%`],
      ['세전 이자', save ? (comp ? `월 ${won(M)}을 ${n}번, 넣은 달마다 매달 복리 (월이율 ${ipc}%)` : `${won(M)} × ${ipc}% × (${n} × ${n + 1} ÷ 2)개월`)
                          : (comp ? `${won(M)} × ((1 + ${ipc}%)^${n} − 1)` : `${won(M)} × ${ipc}% × ${n}개월`), won(interest)],
      ['이자 세금', `${won(interest)} × ${(tr * 100).toFixed(1).replace(/\.0$/, '')}% (10원 미만 버림)`, won(t)],
      ['만기 수령액', `원금 ${won(principal)} + 세후 이자 ${won(after)}`, won(principal + after)],
    ], '적금 단리는 첫 달 넣은 돈이 n개월, 마지막 달 넣은 돈이 1개월 이자를 받아 1+2+…+n개월분입니다. 이자소득세: 소득세법 제129조(14%) + 지방소득세(소득세의 10%) = 15.4% · 기준일 2026. 12. 15.');
    saveState({a: M, r: r, n: n, k: save ? '' : 'dep', c: comp ? 'comp' : '', t: tax.get() === '154' ? '' : tax.get()});
    $('#share').dataset.share = `${save ? '적금 월 ' + kor(M) : '예금 ' + kor(M)}, 연 ${r}% ${n}개월 → 만기 ${kor(principal + after)} (세후 이자 ${kor(after)})`;
  }
  // 거꾸로: 만기에 받고 싶은 돈(세후)에서 필요한 월 납입액(적금)이나 원금(예금). 만기 금액은 넣는 돈에 비례하므로 1원일 때의 배수로 나눔
  const goal = $('#goal');
  money(goal);
  function goalRun() {
    const out = $('#goal-out'), G = num(goal), r = R(rate), n = Math.round(R(mon)), save = kind.get() === 'save', comp = calc.get() === 'comp';
    $('#goal-h').textContent = save ? '목표 금액을 모으려면 매달 얼마씩 넣어야 할까요?' : '목표 금액을 받으려면 처음에 얼마를 맡겨야 할까요?';
    out.textContent = '';
    if (!G || !(r >= 0 && r <= 30) || !(n >= 1 && n <= 600)) return;
    const i = r / 100 / 12, tr = +tax.get() / 1000;
    const int1 = save ? (comp ? (i ? (1 + i) * (Math.pow(1 + i, n) - 1) / i - n : 0) : i * n * (n + 1) / 2) : (comp ? Math.pow(1 + i, n) - 1 : i * n);
    const per1 = (save ? n : 1) + int1 * (1 - tr);
    const need = Math.ceil(G / per1 / 1000) * 1000;                     // 천 원 단위로 올림
    const b = document.createElement('b'); b.textContent = save ? `매달 ${won(need)}` : won(need);
    out.append(`연 ${r}% ${calc.get() === 'comp' ? '월복리' : '단리'}, ${n}개월이면 `, b, save ? '씩 넣으면 됩니다. ' : '을 맡기면 됩니다. ');
    const go = document.createElement('button'); go.type = 'button'; go.className = 'linkbtn'; go.textContent = '이 금액으로 위에서 계산';
    go.onclick = () => { T.setMoney(amt, need); run(); amt.scrollIntoView({behavior: 'smooth', block: 'center'}); };
    out.append(go);
  }
  $$('[data-m]').forEach(b => b.addEventListener('click', () => { mon.value = b.dataset.m; run(); goalRun(); }));
  sync();
  [amt, rate, mon].forEach(e => e.addEventListener('input', run));
  [goal, rate, mon].forEach(e => e.addEventListener('input', goalRun));
  $$('#kind button, #calc button, #tax button').forEach(x => x.addEventListener('click', goalRun));
  run(); goalRun();
  T.opts(() => `${calc.get() === 'comp' ? '월복리' : '단리'} · ${{154: '일반과세 15.4%', 14: '조합 예탁금 1.4%', 0: '비과세'}[tax.get()]}`);
})();
