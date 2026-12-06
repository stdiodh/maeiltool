// 주유비 계산: 거리 ÷ 연비 × 리터당 가격. 왕복, 여럿이 나누기
(function(){
  const {$, seg, comma, num, money, saveState, loadState} = T;
  const PRICE = {gas: 1854, diesel: 1841};   // 오피넷 전국 평균 (2026년 11월 넷째 주)
  const s = loadState(), dist = $('#dist'), eff = $('#eff'), price = $('#price'), ppl = $('#ppl'), rt = $('#rt');
  money(price);
  const kind = seg($('#kind'), k => { if (PRICE[k]) T.setMoney(price, PRICE[k]); run(); });
  if (s.d) dist.value = s.d; if (s.e) eff.value = s.e; if (s.n) ppl.value = s.n; if (s.r === '1') rt.checked = true;
  if (s.k) kind.set(s.k);
  T.setMoney(price, s.p ? +s.p : PRICE[kind.get()] || PRICE.gas);
  const N = el => { const v = parseFloat(String(el.value).replace(/,/g, '')); return isFinite(v) ? v : NaN; };
  function run() {
    const out = $('#out'), d0 = N(dist), e = N(eff), p = num(price), n = Math.max(1, Math.round(N(ppl) || 1));
    if (!(d0 > 0) || !(e > 0) || !(p > 0)) { out.hidden = !(dist.value && eff.value); if (!out.hidden) { $('#big').textContent = '-'; $('#sub').textContent = '거리, 연비, 기름값을 0보다 크게 넣어 주세요.'; $('#lines').innerHTML = ''; } return; }
    if (e > 60) { out.hidden = false; $('#big').textContent = '-'; $('#sub').textContent = '연비는 보통 5~25km/L입니다. km/L 단위로 넣어 주세요.'; $('#lines').innerHTML = ''; return; }
    out.hidden = false;
    const d = d0 * (rt.checked ? 2 : 1), liters = d / e, cost = Math.round(liters * p);
    $('#big').textContent = comma(cost) + '원';
    $('#sub').textContent = `${comma(+d.toFixed(1))}km${rt.checked ? ' (왕복)' : ''} · 연료 약 ${liters.toFixed(1)}L`;
    const L = [['1km당 기름값', `약 ${comma(Math.round(p / e))}원`]];
    if (n > 1) L.unshift([`${n}명이 나누면 1인당`, `${comma(Math.ceil(cost / n / 100) * 100)}원 (100원 단위 올림)`]);
    L.push(['리터당 가격', `${comma(p)}원`]);
    $('#lines').innerHTML = L.map(([k, v]) => `<div class="line"><span>${k}</span><span>${v}</span></div>`).join('');
    saveState({d: d0, e, n: n > 1 ? n : '', r: rt.checked ? 1 : '', k: kind.get() === 'gas' ? '' : kind.get(), p: PRICE[kind.get()] === p ? '' : p});
    $('#share').dataset.share = `${comma(+d.toFixed(1))}km 주유비 약 ${comma(cost)}원` + (n > 1 ? ` · 1인당 ${comma(Math.ceil(cost / n / 100) * 100)}원` : '');
  }
  [dist, eff, price, ppl].forEach(x => x.addEventListener('input', run)); rt.addEventListener('change', run);
  price.addEventListener('input', () => { const p = num(price); if (p && p !== PRICE[kind.get()]) { kind.set('own'); } });
  run();
})();
