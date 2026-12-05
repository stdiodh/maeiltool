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
    // 한 칸에 쓰는 시간: 마지막 칸은 길게 끌어 긴장감을 주고, 앞 칸들은 짧게 (움직임 줄이기 설정이면 절반)
    const scale = calm ? .5 : 1, LAST = (k === 1 ? 5200 : 3600) * scale, REST = Math.max(350, Math.min(900, 3000 / Math.max(1, k - 1))) * scale;
    const each = i => i === k - 1 ? LAST : REST;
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
      if ($('#share-box')) $('#share').dataset.share = L('랜덤 뽑기 결과: ', 'Random pick: ') + sorted.join(', ') + L(` (${pool.length}개 중)`, ` (out of ${pool.length})`);
      if ($('#share-box')) $('#share-box').hidden = false;
    };
    stop = finish;
    if (k > 20) { finish(); return; }
    res.addEventListener('click', finish);
    const land = (slot, i) => {
      // 처음엔 빠르게 돌다가, 후반엔 간격이 점점 벌어져 슬로모션처럼 멈춤 (마지막 칸은 끝 무렵 한 번에 0.8초 가까이 멈칫)
      const start = performance.now(), dur = each(i), last = i === k - 1;
      // 도는 동안 이미 나온 것은 다시 보이지 않게 (헷갈리지 않도록)
      const taken = new Set(picked.slice(0, i)), spinPool = pool.length <= 5000 && taken.size ? pool.filter(x => !taken.has(x)) : pool;
      const tick = () => {
        if (ended) return;
        const el = performance.now() - start;
        if (el >= dur) {
          slot.classList.remove('slow');
          slot.textContent = picked[i]; slot.classList.remove('spin'); slot.classList.add('hit');
          try { navigator.vibrate && navigator.userActivation?.hasBeenActive && navigator.vibrate(15); } catch (e) {}
          if (i + 1 < k) land(slots[i + 1], i + 1); else timers.push(setTimeout(finish, 650));
          return;
        }
        slot.textContent = spinPool.length > 1 ? spinPool[rnd(spinPool.length)] : spinPool[0];
        const p = el / dur, q = Math.max(0, (p - (last ? .4 : .5)) / (last ? .6 : .5));
        if (last && q > 0) slot.classList.add('slow');   // 마지막 칸이 느려지기 시작하면 두근거리듯 커졌다 작아짐
        timers.push(setTimeout(tick, 45 + (last ? 950 : 380) * q * q));   // 마지막 멈칫은 다 기다린 뒤에 결과
      };
      tick();
    };
    land(slots[0], 0);
  }
  document.querySelectorAll('[data-preset]').forEach(b => b.addEventListener('click', () => {
    const [m, a, z, c] = b.dataset.preset.split(','); mode.set(m); sync(); lo.value = a; hi.value = z; cnt.set(+c); go.click();
  }));
})();
