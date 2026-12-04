// 평수 계산: ㎡ 칸과 평 칸 어느 쪽에 넣어도 서로 바뀜
(function(){
  const {$, saveState, loadState} = T;
  const R = 400 / 121, m2 = $('#m2'), py = $('#py'), s = loadState();
  const n = e => parseFloat(e.value.replace(/,/g, ''));
  const f = (v, d) => (+v.toFixed(d)).toLocaleString('ko-KR', {maximumFractionDigits: d});
  let last = 'm2';
  if (s.p) { py.value = s.p; last = 'py'; } else if (s.m) m2.value = s.m;
  function run() {
    const out = $('#out');
    const a = last === 'm2' ? n(m2) : n(py) * R;   // ㎡
    if (!isFinite(a) || a <= 0) { out.hidden = true; (last === 'm2' ? py : m2).value = ''; return; }
    if (last === 'm2') py.value = f(a / R, 2); else m2.value = f(a, 2);
    out.hidden = false;
    const big = last === 'm2' ? `${f(a / R, 2)}평` : `${f(a, 2)}㎡`;
    $('#big').textContent = big;
    $('#sub').textContent = last === 'm2' ? `${f(a, 2)}㎡ = ${f(a / R, 2)}평` : `${f(n(py), 2)}평 = ${f(a, 2)}㎡`;
    $('#lines').innerHTML = [['제곱피트', f(a / 0.09290304, 1) + ' ft²'], ['가로×세로 정사각형이면', `약 ${f(Math.sqrt(a), 1)}m × ${f(Math.sqrt(a), 1)}m`]]
      .map(([k, v]) => `<div class="line"><span>${k}</span><span>${v}</span></div>`).join('');
    saveState(last === 'm2' ? {m: m2.value} : {p: py.value});
    $('#share').dataset.share = $('#sub').textContent;
  }
  m2.addEventListener('input', () => { last = 'm2'; run(); });
  py.addEventListener('input', () => { last = 'py'; run(); });
  document.querySelectorAll('[data-m2],[data-py]').forEach(b => b.addEventListener('click', () => {
    if (b.dataset.m2) { m2.value = b.dataset.m2; last = 'm2'; } else { py.value = b.dataset.py; last = 'py'; }
    run();
  }));
  run();
})();
