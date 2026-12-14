// 전월세 전환: 월세 = 보증금 차액 × 전환율 / 12
(function(){
  const {$, num, money, won, kor, seg, saveState, loadState} = T;
  const s = loadState();
  const dep = $('#dep'), dep2 = $('#dep2'), rent = $('#rent'), rate = $('#rate');
  rate.value = s.r || rate.dataset.def;
  if (s.d) dep.value = s.d; if (s.d2) dep2.value = s.d2; if (s.m) rent.value = s.m;
  const mode = seg($('#mode'), () => { sync(); run(); });
  if (s.o) mode.set(s.o);
  [dep, dep2, rent].forEach(money);
  [dep, dep2, rent, rate].forEach(e => e.addEventListener('input', run));
  function sync() {
    const toRent = mode.get() === 'r';
    $('#f-dep2').hidden = !toRent; $('#f-rent').hidden = toRent;
    $('#dep-lbl').textContent = toRent ? '현재 전세 보증금' : '현재 보증금';
  }
  sync();
  function run() {
    const out = $('#out'), r = num(rate) / 100, D = num(dep);
    if (!D || !r) { out.hidden = true; return; }
    out.hidden = false;
    T.chk(mode.get() === 'r' && num(dep2) > D ? '바꾼 뒤 보증금이 지금 보증금보다 큽니다. 월세로 바뀌는 돈이 없어 0원으로 계산했습니다.'
      : r > 0.1 ? `전환율 ${(r * 100).toFixed(2)}%는 법정 상한(${rate.dataset.def}%)보다 높습니다.` : '');
    if (mode.get() === 'r') {
      const D2 = Math.min(num(dep2), D), m = (D - D2) * r / 12;
      $('#k').textContent = '전환되는 월세';
      $('#big').textContent = won(m);
      $('#sub').textContent = `보증금 ${kor(D)} → ${kor(D2)}, 연 ${kor(m * 12)}`;
      $('#lines').innerHTML = `<div class="line"><span>월세로 바뀌는 보증금</span><span>${won(D - D2)}</span></div><div class="line"><span>적용 전환율</span><span>연 ${(r * 100).toFixed(2)}%</span></div>`;
      $('#share').dataset.share = `월세 ${won(m)}`;
    } else {
      const M = num(rent), add = M * 12 / r;
      $('#k').textContent = '월세를 없애려면 올릴 보증금';
      $('#big').textContent = kor(add);
      $('#sub').textContent = `전세로 바꾸면 보증금 ${kor(D + add)}`;
      $('#lines').innerHTML = `<div class="line"><span>현재 월세</span><span>${won(M)}</span></div><div class="line"><span>적용 전환율</span><span>연 ${(r * 100).toFixed(2)}%</span></div>`;
      $('#share').dataset.share = `전세 환산 보증금 ${kor(D + add)}`;
    }
    saveState({o: mode.get(), d: D, d2: num(dep2) || '', m: num(rent) || '', r: rate.value !== rate.dataset.def ? rate.value : ''});
  }
  run();
  T.opts(() => `전환율 ${rate.value || '-'}%` + (rate.value === rate.dataset.def ? ' (법정 상한)' : ''));
})();
