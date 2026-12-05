// 부가세: 합계 ÷ 1.1 = 공급가액 (원 단위 반올림), 부가세 = 합계 − 공급가액
(function(){
  const {$, num, money, won, kor, seg, saveState, loadState, setMoney} = T;
  const s = loadState(), amt = $('#amt');
  if (s.a) amt.value = s.a;
  money(amt);
  const mode = seg($('#mode'), () => { sync(); run(); });
  if (s.m) mode.set(s.m);
  function sync() { $('#amt-lbl').textContent = mode.get() === 'total' ? '합계 금액 (부가세 포함)' : '공급가액 (부가세 별도)'; }
  function run() {
    const out = $('#out'), v = num(amt);
    if (!v) { out.hidden = true; return; }
    out.hidden = false;
    let supply, vat, total;
    if (mode.get() === 'total') { total = v; supply = Math.round(v / 1.1); vat = total - supply; }
    else { supply = v; vat = Math.floor(v / 10); total = supply + vat; }   // 공급가액의 10%, 원 단위 아래는 버림
    const tot = mode.get() === 'total';
    $('#k').textContent = tot ? '공급가액' : '합계 금액 (부가세 포함)';
    $('#big').textContent = won(tot ? supply : total);
    $('#sub').textContent = `부가세 ${won(vat)}`;
    $('#lines').innerHTML = [['공급가액', supply], ['부가세 (10%)', vat], ['합계', total]]
      .map(([k, x], i) => `<div class="line${i === 2 ? ' total' : ''}"><span>${k}</span><span>${won(x)}</span></div>`).join('');
    saveState({a: v, m: tot ? '' : 'supply'});
    $('#share').dataset.share = `공급가액 ${kor(supply)} + 부가세 ${kor(vat)} = 합계 ${kor(total)}`;
  }
  sync();
  amt.addEventListener('input', run);
  run();
})();
