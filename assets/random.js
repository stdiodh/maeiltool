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
    if (stop) return;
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
    let picked = shuffle(pool).slice(0, k);   // 결과는 먼저 정해 두고, 화면에서만 천천히 보여 줌
    const sorted = mode.get() === 'num' && $('#sort').checked ? picked.map(Number).sort((x, y) => x - y).map(String) : picked;
    reveal(pool, picked, sorted);
  });
  // 뽑기 연출: 한 칸씩 이름이 빠르게 돌다가 점점 느려지며 멈춤. 화면을 누르면 바로 결과
  let stop = null;
  function reveal(pool, picked, sorted) {
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, k = picked.length;
    const each = (k === 1 ? 2400 : Math.max(450, Math.min(1300, 4800 / k))) * (calm ? .5 : 1);   // 여러 개면 한 칸당 짧게(전체 5초 안쪽), 움직임 줄이기 설정이면 절반 길이
    go.disabled = true;
    res.setAttribute('aria-busy', 'true');
    res.innerHTML = '<div class="pick">' + picked.map(() => '<span class="spin">?</span>').join('') + '</div>'
      + (k > 20 ? '' : `<p class="hint center skip">${L('누르면 바로 결과', 'Tap to skip')}</p>`);
    const slots = [...res.querySelectorAll('.pick span')];
    const r = res.getBoundingClientRect(); if (r.bottom > innerHeight - 90) res.scrollIntoView({behavior: 'smooth', block: 'center'});   // 결과 칸이 화면 아래에 걸리면 가운데로
    let timers = [], ended = false;
    const finish = () => {
      if (ended) return; ended = true; timers.forEach(clearTimeout); stop = null; res.removeEventListener('click', finish);
      res.innerHTML = '<div class="pick">' + sorted.map(() => "<span></span>").join('') + '</div>';
      res.querySelectorAll('.pick span').forEach((el, i) => el.textContent = sorted[i]);
      res.querySelector('.pick').classList.add('fin');
      res.removeAttribute('aria-busy');
      try { navigator.vibrate && navigator.userActivation?.hasBeenActive && navigator.vibrate([30, 40, 60]); } catch (e) {}
      go.disabled = false;
      go.textContent = L('다시 뽑기', 'Draw again');
    };
    stop = finish;
    if (k > 20) { finish(); return; }
    res.addEventListener('click', finish);
    const land = (slot, i) => {
      // 간격이 점점 길어지는 회전 (처음 45ms → 끝 무렵 300ms 이상)
      const start = performance.now();
      const tick = () => {
        if (ended) return;
        const el = performance.now() - start;
        if (el >= each) {
          slot.textContent = picked[i]; slot.classList.remove('spin'); slot.classList.add('hit');
          try { navigator.vibrate && navigator.userActivation?.hasBeenActive && navigator.vibrate(15); } catch (e) {}
          if (i + 1 < k) land(slots[i + 1], i + 1); else timers.push(setTimeout(finish, 650));
          return;
        }
        slot.textContent = pool.length > 1 ? pool[rnd(pool.length)] : pool[0];
        const p = el / each; timers.push(setTimeout(tick, 45 + 300 * p * p * p));
      };
      tick();
    };
    land(slots[0], 0);
  }
  document.querySelectorAll('[data-preset]').forEach(b => b.addEventListener('click', () => {
    const [m, a, z, c] = b.dataset.preset.split(','); mode.set(m); sync(); lo.value = a; hi.value = z; cnt.set(+c); go.click();
  }));
})();
