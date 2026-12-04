// 더치페이(N빵) 계산
(function(){
  const {$, num, money, won, seg, stepper, saveState, loadState, comma} = T;
  const s = loadState(), total = $('#total');
  if (s.a) total.value = s.a;
  money(total);
  const ppl = stepper($('#ppl'), 2, 50, run);
  if (s.p) ppl.set(+s.p);
  $('#unit').dataset.value = '100';
  const unit = seg($('#unit'), run);
  if (s.u) unit.set(s.u);
  total.addEventListener('input', run);
  function run() {
    const t = num(total), n = ppl.get(), u = +unit.get(), out = $('#out');
    if (!t) { out.hidden = true; return; }
    out.hidden = false;
    const each = Math.ceil(t / n / u) * u;                 // 단위로 올림
    const extra = each * n - t;
    $('#big').textContent = won(each);
    $('#sub').textContent = `${comma(n)}명 · 총 ${won(t)}`;
    $('#lines').innerHTML = (extra ? `<div class="line"><span>정확히 나누면</span><span>${won(Math.round(t / n * 100) / 100)}</span></div>` +
      `<div class="line"><span>모두 ${won(each)}씩 내면 남는 돈</span><span>${won(extra)}</span></div>` : '') +
      `<div class="line total"><span>결제한 사람이 받을 돈</span><span>${won(each * (n - 1))}</span></div>`;
    const msg = `[정산] 총 ${won(t)} ÷ ${n}명 = 1인 ${won(each)}${extra ? ` (남는 ${won(extra)}은 총무가 정리)` : ''}`;
    $('#msg').value = msg;
    saveState({a: t, p: n, u: u === 100 ? '' : u});
    $('#share').dataset.share = msg;
  }
  $('#copy').addEventListener('click', async () => { try { await navigator.clipboard.writeText($('#msg').value); T.toast('정산 메시지를 복사했습니다'); } catch (e) { $('#msg').select(); } });
  run();
})();
