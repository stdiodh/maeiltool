// 랜덤 뽑기: 항목 또는 숫자, 팀 나누기. 브라우저의 암호학적 난수(crypto) 사용
(function(){
  const {$, seg, stepper, L} = T;
  const rnd = n => { const a = new Uint32Array(1); const lim = Math.floor(2 ** 32 / n) * n; let x; do { crypto.getRandomValues(a); x = a[0]; } while (x >= lim); return x % n; };
  const shuffle = arr => { const a = [...arr]; for (let i = a.length - 1; i > 0; i--) { const j = rnd(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const mode = seg($('#mode'), sync), cnt = stepper($('#cnt'), 1, 100), teams = stepper($('#teams'), 2, 20, saveTeams);
  const TKEY = 'maeiltool.teams';
  function saveTeams() { try { localStorage.setItem(TKEY, teams.get()); } catch (e) {} }
  try { const t = +localStorage.getItem(TKEY); if (t >= 2) teams.set(t); } catch (e) {}
  let stop = null;   // 연출 중이면 바로 끝내는 함수
  const items = $('#items'), lo = $('#lo'), hi = $('#hi'), res = $('#res'), go = $('#go');
  const KEY = L('maeiltool.random', 'maeiltool.random.en');   // 언어별로 따로 저장 (영문 페이지에 한글 명단이 뜨지 않게)
  try { const v = localStorage.getItem(KEY); if (v) items.value = v; } catch (e) {}
  function sync() {
    const m = mode.get(), team = m === 'team';
    $('#f-items').hidden = m === 'num'; $('#f-num').hidden = m !== 'num';
    $('#f-cnt').hidden = team; $('#f-team').hidden = !team;
    if (!stop) go.textContent = team ? L('팀 나누기', 'Make teams') : L('뽑기', 'Draw');
    count();
  }
  const list = () => items.value.split(/[\n,]/).map(x => x.trim()).filter(Boolean);
  function count() { const n = list().length, team = mode.get() === 'team'; $('#ic').textContent = L(team ? `${n}명` : `${n}개 항목`, team ? `${n} players` : `${n} items`); }
  items.addEventListener('input', () => { count(); try { localStorage.setItem(KEY, items.value); } catch (e) {} });
  sync();
  go.addEventListener('click', () => {
    if (stop) return;
    if (mode.get() === 'team') return makeTeams();
    let pool;
    if (mode.get() === 'items') pool = list();
    else {
      const a = Math.ceil(+lo.value), b = Math.floor(+hi.value);
      if (!isFinite(a) || !isFinite(b) || b < a) { res.innerHTML = `<p class="center">${L('끝 숫자를 시작 숫자와 같거나 크게 넣어 주세요.', 'The last number must be the same as or larger than the first.')}</p>`; return; }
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
  // 팀 나누기: 모두 섞은 뒤 차례로 한 명씩 팀에 넣음 (인원 차이는 많아야 1명, 한 명 더 많은 팀도 무작위)
  function makeTeams() {
    const names = list(), t = teams.get();
    if (names.length < 2) { res.innerHTML = `<p class="center">${L('이름을 두 명 이상 입력하세요.', 'Enter at least two names.')}</p>`; return; }
    if (t > names.length) { res.innerHTML = `<p class="center">${L(`${names.length}명은 ${t}팀으로 나눌 수 없습니다. 팀 수를 줄여 주세요.`, `${names.length} people can't make ${t} teams. Use fewer teams.`)}</p>`; return; }
    const order = shuffle([...Array(t).keys()]), out = Array.from({length: t}, () => []);
    shuffle(names).forEach((n, i) => out[order[i % t]].push(n));
    const label = i => L(`${i + 1}팀`, `Team ${i + 1}`);
    res.innerHTML = '<div class="teams">' + out.map((m, i) => `<section class="team"><h3>${label(i)} <small>${L(m.length + '명', m.length + (m.length === 1 ? ' player' : ' players'))}</small></h3><ol></ol></section>`).join('') + '</div>';
    const lists = [...res.querySelectorAll('.team ol')], calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const deal = [];   // 카드 돌리듯 한 명씩 차례로 (1팀 1번째, 2팀 1번째, ...)
    for (let r = 0; r < Math.max(...out.map(m => m.length)); r++) out.forEach((m, i) => { if (m[r] !== undefined) deal.push([i, m[r]]); });
    const put = ([i, n]) => { const li = document.createElement('li'); li.textContent = n; lists[i].append(li); };
    const done = () => {
      stop = null; res.removeEventListener('click', skip); go.disabled = false; go.textContent = L('다시 나누기', 'Shuffle again');
      if ($('#share-box')) { $('#share').dataset.share = L('팀 나누기 결과', 'Teams') + '\n' + out.map((m, i) => `${label(i)}: ${m.join(', ')}`).join('\n'); $('#share-box').hidden = false; }
    };
    let timer = null, k = 0;
    const skip = () => { clearTimeout(timer); while (k < deal.length) put(deal[k++]); done(); };
    const r = res.getBoundingClientRect(); if (r.bottom > innerHeight - 90) res.scrollIntoView({behavior: 'smooth', block: 'center'});
    if (calm || deal.length > 60) { skip(); return; }
    go.disabled = true; stop = skip; res.addEventListener('click', skip);
    const gap = Math.max(60, Math.min(220, 2600 / deal.length));   // 모두 돌리는 데 3초를 넘지 않게
    const step = () => { put(deal[k++]); if (k < deal.length) timer = setTimeout(step, gap); else done(); };
    step();
  }
  document.querySelectorAll('[data-preset]').forEach(b => b.addEventListener('click', () => {
    const [m, a, z, c] = b.dataset.preset.split(','); mode.set(m); sync(); lo.value = a; hi.value = z; cnt.set(+c); go.click();
  }));
})();
