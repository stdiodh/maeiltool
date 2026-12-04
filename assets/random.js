// 랜덤 뽑기: 항목 또는 숫자. 브라우저의 암호학적 난수(crypto) 사용
(function(){
  const {$, seg, stepper, L} = T;
  const rnd = n => { const a = new Uint32Array(1); const lim = Math.floor(2 ** 32 / n) * n; let x; do { crypto.getRandomValues(a); x = a[0]; } while (x >= lim); return x % n; };
  const shuffle = arr => { const a = [...arr]; for (let i = a.length - 1; i > 0; i--) { const j = rnd(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const mode = seg($('#mode'), sync), cnt = stepper($('#cnt'), 1, 100);
  const items = $('#items'), lo = $('#lo'), hi = $('#hi'), res = $('#res'), go = $('#go');
  const KEY = L('maeiltool.random', 'maeiltool.random.en');   // 언어별로 따로 저장 (영문 페이지에 한글 명단이 뜨지 않게)
  try { const v = localStorage.getItem(KEY); if (v) items.value = v; } catch (e) {}
  function sync() { $('#f-items').hidden = mode.get() !== 'items'; $('#f-num').hidden = mode.get() !== 'num'; }
  sync();
  const list = () => items.value.split(/[\n,]/).map(x => x.trim()).filter(Boolean);
  items.addEventListener('input', () => { $('#ic').textContent = L(`${list().length}개 항목`, `${list().length} items`); try { localStorage.setItem(KEY, items.value); } catch (e) {} });
  items.dispatchEvent(new Event('input'));
  go.addEventListener('click', () => {
    let pool;
    if (mode.get() === 'items') pool = list();
    else {
      const a = Math.ceil(+lo.value), b = Math.floor(+hi.value);
      if (!isFinite(a) || !isFinite(b) || b < a) { res.innerHTML = `<p class="center">${L('범위를 확인하세요.', 'Check the range.')}</p>`; return; }
      if (b - a > 1e5) { res.innerHTML = `<p class="center">${L('범위는 10만 개까지 넣을 수 있습니다.', 'Range up to 100,000 numbers.')}</p>`; return; }
      pool = Array.from({length: b - a + 1}, (_, i) => String(a + i));
    }
    if (!pool.length) { res.innerHTML = `<p class="center">${L('항목을 먼저 입력하세요.', 'Enter some items first.')}</p>`; return; }
    const k = Math.min(cnt.get(), pool.length);
    go.disabled = true;
    let t = 0;
    res.innerHTML = '<div class="pick"><span style="opacity:.5;animation:none"></span></div>';
    const sp = res.querySelector('span');   // 입력한 글은 글자로만 넣음 (HTML로 해석하지 않음)
    const spin = setInterval(() => { sp.textContent = pool[rnd(pool.length)]; if (++t > 10) done(); }, 70);
    function done() {
      clearInterval(spin);
      let picked = shuffle(pool).slice(0, k);
      if (mode.get() === 'num' && $('#sort').checked) picked = picked.map(Number).sort((x, y) => x - y).map(String);
      res.innerHTML = '<div class="pick">' + picked.map((x, i) => `<span style="animation-delay:${i * 60}ms"></span>`).join('') + '</div>';
      res.querySelectorAll('.pick span').forEach((el, i) => el.textContent = picked[i]);
      go.disabled = false;
      go.textContent = L('다시 뽑기', 'Draw again');
    }
  });
  document.querySelectorAll('[data-preset]').forEach(b => b.addEventListener('click', () => {
    const [m, a, z, c] = b.dataset.preset.split(','); mode.set(m); sync(); lo.value = a; hi.value = z; cnt.set(+c); go.click();
  }));
})();
