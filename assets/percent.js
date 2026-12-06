// 퍼센트 계산: 네 가지 계산을 한 화면에서
(function(){
  const {$$, L} = T;
  const f = v => isFinite(v) ? (+v.toFixed(4)).toLocaleString('ko-KR', {maximumFractionDigits: 4}) : '-';
  const N = el => { const v = parseFloat(el.value.replace(/,/g, '')); return isFinite(v) ? v : NaN; };
  const calcs = {
    of: (a, b) => [f(a * b / 100), L(`${f(a)}의 ${f(b)}%`, `${f(b)}% of ${f(a)}`)],
    ratio: (a, b) => [f(a / b * 100) + '%', L(`${f(b)} 중 ${f(a)}`, `${f(a)} out of ${f(b)}`)],
    change: (a, b) => { const r = (b - a) / a * 100; return [(r > 0 ? '+' : '') + f(r) + '%', r > 0 ? L('증가', 'increase') : r < 0 ? L('감소', 'decrease') : L('변화 없음', 'no change')]; },
    up: (a, b) => [f(a * (1 + b / 100)), L(`${f(b)}% 올리면 (내리면: ${f(a * (1 - b / 100))})`, `after +${f(b)}% (after −${f(b)}%: ${f(a * (1 - b / 100))})`)],
  };
  $$('[data-calc]').forEach(box => {
    const [a, b] = $$('input', box), out = box.querySelector('.res'), note = box.querySelector('.res-note');
    const run = () => {
      const x = N(a), y = N(b);
      if (isNaN(x) || isNaN(y)) { out.textContent = '-'; note.textContent = ''; return; }
      const [v, n] = calcs[box.dataset.calc](x, y);
      if (/-%$|^-$/.test(v)) { out.textContent = '-'; note.textContent = L('0으로는 나눌 수 없습니다', 'Cannot divide by zero'); return; }   // 0으로 나누면 -% 같은 이상한 표시 대신 안내
      out.textContent = v; note.textContent = n;
    };
    [a, b].forEach(e => e.addEventListener('input', run));
    run();
  });
  // 할인 가격: 할인 뒤 추가 할인은 남은 금액에 다시 적용 (30% + 10% = 37% 할인)
  const sa = document.getElementById('sa');
  if (sa) {
    const sb = document.getElementById('sb'), sc = document.getElementById('sc'), out = document.getElementById('sres'), note = document.getElementById('snote');
    T.money(sa);
    const run = () => {
      const a = T.num(sa), b = N(sb), c = sc.value.trim() ? N(sc) : 0;
      if (!(a > 0) || isNaN(b) || isNaN(c) || b < 0 || c < 0 || b > 100 || c > 100) { out.textContent = '-'; note.textContent = a > 0 ? L('할인율은 0~100% 사이로 넣어 주세요', 'Use 0 to 100%') : ''; return; }
      const fin = Math.round(a * (1 - b / 100) * (1 - c / 100)), rate = (1 - fin / a) * 100;
      out.textContent = fin.toLocaleString('ko-KR') + L('원', '');
      note.textContent = L(`${(a - fin).toLocaleString('ko-KR')}원 할인 · 실제 할인율 ${f(rate)}%`, `${(a - fin).toLocaleString()} off · ${f(rate)}% total`);
    };
    [sa, sb, sc].forEach(e => e.addEventListener('input', run)); run();
  }
})();
