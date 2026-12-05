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
    saveState({a: M, r: r, n: n, k: save ? '' : 'dep', c: comp ? 'comp' : '', t: tax.get() === '154' ? '' : tax.get()});
    $('#share').dataset.share = `${save ? '적금 월 ' + kor(M) : '예금 ' + kor(M)}, 연 ${r}% ${n}개월 → 만기 ${kor(principal + after)} (세후 이자 ${kor(after)})`;
  }
  $$('[data-m]').forEach(b => b.addEventListener('click', () => { mon.value = b.dataset.m; run(); }));
  sync();
  [amt, rate, mon].forEach(e => e.addEventListener('input', run));
  run();
})();
