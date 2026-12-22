// 한붓그리기: 시작 칸에서 손을 떼지 않고 벽을 뺀 모든 칸을 한 번씩만 지나는 길을 그림.
// 오늘의 판은 서버(puzzles.py)가 세 판을 내려 주고 세 판 합친 시간으로 겨룸. 자유 플레이 판은 여기서 같은 방식으로 만듦
(function(){
  const {$, $$, L, toast} = T;
  const en = document.documentElement.lang === 'en';
  const KEY = 'maeiltool.stroke' + (en ? '.en' : ''), MKEY = 'maeiltool.stroke.mode', MIN_T = 15;
  // 하트: 길을 되돌리면(끌어서 지우기·지나온 칸 누르기·되돌리기) 한 번에 몇 칸을 지우든 하트 1개. 하트가 없을 때 되돌리면 처음부터 다시 (하트는 다시 참).
  // 한 번 끄는 동안 새로 그은 칸을 바로 되돌리는 것(손가락이 살짝 넘친 것)은 세지 않음. 오늘의 판은 이미 랭킹이 있던 12월 5일 판까지는 하트 없이
  const LIFE_DAY = '20261206';
  const maxLife = () => b && b.w >= 8 ? 4 : 3;
  const lives = () => !!g && (mode === 'free' || (!g.blank && g.day >= LIFE_DAY));
  const board = $('#os'), wrap = $('#os-wrap'), live = $('#os-live'), timeEl = $('#os-time');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) {}
  store.lv = Math.max(1, store.lv | 0); store.top = store.top | 0;
  let mode = 'daily', g = null, b = null, running = false, last = 0, tick = 0, kbd = false, hist = [];
  try { mode = localStorage.getItem(MKEY) === 'free' ? 'free' : 'daily'; } catch (e) {}
  if (/[?&]m=daily\b/.test(location.search)) mode = 'daily';
  const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };

  // ---- 판 만들기 (자유 플레이, puzzles.py st_make와 같은 방식) ----
  function tryPath(rng, w, h, walls, start) {
    const open = w * h - walls.size, seen = new Set(walls), path = [start]; seen.add(start);
    const nbs = i => { const r = Math.floor(i / w), c = i % w, o = []; if (r > 0) o.push(i - w); if (r < h - 1) o.push(i + w); if (c > 0) o.push(i - 1); if (c < w - 1) o.push(i + 1); return o.filter(j => !seen.has(j)); };
    while (path.length < open) {
      const nb = nbs(path[path.length - 1]); if (!nb.length) return null;
      const best = Math.min(...nb.map(j => nbs(j).length)), pick = nb.filter(j => nbs(j).length === best);
      const j = pick[Math.floor(rng() * pick.length)]; path.push(j); seen.add(j);
    }
    return path;
  }
  function make(w, h, lo, hi) {
    const rng = T.rng(crypto.getRandomValues(new Uint32Array(1))[0]);
    for (let t = 0; t < 2000; t++) {
      const k = lo + Math.floor(rng() * (hi - lo + 1)), walls = new Set();
      while (walls.size < k) walls.add(Math.floor(rng() * w * h));
      if ([...walls].some(i => (walls.has(i + 1) && (i + 1) % w) || walls.has(i + w))) continue;
      const cells = [...Array(w * h).keys()].filter(i => !walls.has(i)), start = cells[Math.floor(rng() * cells.length)];
      for (let k2 = 0; k2 < 6; k2++) if (tryPath(rng, w, h, walls, start)) return {w, h, walls: [...walls].sort((a, z) => a - z), start};
    }
    return null;
  }
  // 자유 플레이 단계마다 판 크기와 벽 수
  const spec = lv => lv <= 2 ? [5, 5, 1, 2] : lv <= 5 ? [6, 6, 2, 3] : lv <= 9 ? [7, 7, 3, 5] : lv <= 14 ? [8, 8, 4, 6] : [9, 9, 5, 8];

  // ---- 판 그리기 ----
  const SVG = 'http://www.w3.org/2000/svg';
  let cells = [], line = null, head = null, halo = null, startDot = null;
  function build() {
    const {w, h} = b;
    board.style.setProperty('--w', w); board.style.setProperty('--h', h);
    board.classList.toggle('win', !!(g && g.done));
    cells = [];
    const kids = [];
    for (let i = 0; i < w * h; i++) { const c = document.createElement('i'); if (b.walls.includes(i)) c.className = 'wall'; cells.push(c); kids.push(c); }
    const svg = document.createElementNS(SVG, 'svg');
    svg.setAttribute('viewBox', `0 0 ${w} ${h}`); svg.setAttribute('aria-hidden', 'true'); svg.setAttribute('class', 'os-svg');
    startDot = document.createElementNS(SVG, 'circle'); startDot.setAttribute('r', .2); startDot.setAttribute('class', 'os-start');
    line = document.createElementNS(SVG, 'polyline'); line.setAttribute('class', 'os-line');
    head = document.createElementNS(SVG, 'circle'); head.setAttribute('r', .3); head.setAttribute('class', 'os-head');
    halo = document.createElementNS(SVG, 'circle'); halo.setAttribute('r', .42); halo.setAttribute('class', 'os-halo');   // 길 끝이 어디인지 잔잔하게 퍼지는 원
    svg.append(line, startDot, halo, head);
    board.replaceChildren(...kids, svg);
    render();
  }
  const xy = i => [i % b.w + .5, Math.floor(i / b.w) + .5];
  const near = (a, c) => Math.abs(a - c) === b.w || (Math.abs(a - c) === 1 && Math.floor(a / b.w) === Math.floor(c / b.w));
  const openCount = () => b.w * b.h - b.walls.length;
  // 막힌 칸: 아직 안 지난 칸 중 갈 수 있는 이웃이 하나도 없는 칸 (끝 칸이 될 수 있는 이웃 하나뿐인 칸이 둘 이상이어도 막힘)
  function dead() {
    const on = new Set(g.path), tip = g.path[g.path.length - 1], out = [], ones = [];
    for (let i = 0; i < b.w * b.h; i++) {
      if (on.has(i) || b.walls.includes(i)) continue;
      const r = Math.floor(i / b.w), c = i % b.w, nb = [r > 0 && i - b.w, r < b.h - 1 && i + b.w, c > 0 && i - 1, c < b.w - 1 && i + 1].filter(j => j !== false && !b.walls.includes(j) && (!on.has(j) || j === tip));
      if (!nb.length) out.push(i); else if (nb.length === 1 && nb[0] !== tip) ones.push(i);
    }
    return ones.length > 1 ? out.concat(ones) : out;
  }
  function render() {
    if (!b || !g) return;
    const on = new Set(g.path), tip = g.path[g.path.length - 1], bad = new Set(g.done ? [] : dead());
    cells.forEach((c, i) => {
      c.classList.toggle('on', on.has(i)); c.classList.toggle('tip', i === tip && !g.done); c.classList.toggle('dead', bad.has(i));
      c.classList.toggle('cur', kbd && i === tip && document.activeElement === board);
    });
    line.setAttribute('points', g.path.map(i => xy(i).join(',')).join(' '));
    const [sx, sy] = xy(b.start), [hx, hy] = xy(tip);
    startDot.setAttribute('cx', sx); startDot.setAttribute('cy', sy);
    head.setAttribute('cx', hx); head.setAttribute('cy', hy); head.style.display = g.done ? 'none' : '';
    halo.setAttribute('cx', hx); halo.setAttribute('cy', hy); halo.style.display = g.done ? 'none' : '';
    const left = openCount() - g.path.length;
    $('#os-left').textContent = left;
    $('#os-kind').textContent = mode === 'daily' ? L(`오늘의 판 ${(g.stage || 0) + 1} / 3`, `Daily ${(g.stage || 0) + 1} / 3`) : L(`${store.lv}단계`, `Level ${store.lv}`);
    timeEl.textContent = fmt(g.t);
    $('#os-undo').disabled = !hist.length || g.done || !running;
    $('#os-reset').disabled = g.path.length < 2 || g.done || !running;
    $('#os-warn').hidden = !bad.size || !running;
    const lf = $('#os-life'); lf.hidden = !lives();
    if (lives()) { if (g.life == null) g.life = maxLife(); lf.replaceChildren(...Array.from({length: maxLife()}, (_, k) => Object.assign(document.createElement('i'), {className: k < g.life ? 'on' : ''}))); lf.setAttribute('aria-label', L(`남은 하트 ${g.life}개`, `${g.life} lives left`)); }
    T.rec([[L('오늘의 판 내 기록', "Today's board"), store.daily && store.daily.day === T.kday() && store.daily.done ? fmt(store.daily.t) : '-'],
           [L('자유 플레이 단계', 'Free play level'), store.lv > 1 ? L(`${store.lv}단계 (최고 ${Math.max(store.top, store.lv - 1)}단계 깸)`, `Level ${store.lv} (cleared ${Math.max(store.top, store.lv - 1)})`) : '1'],
           [L('연속 참여', 'Streak'), (k => k.n ? L(`${k.n}일 (최고 ${k.best}일)`, `${k.n} day${k.n > 1 ? 's' : ''} (best ${k.best})`) : '-')(T.streakOf('stroke'))]]);
  }
  function cover() {
    const wait = !running && !(g && g.done);
    $('#os-cover').hidden = !wait; wrap.classList.toggle('wait', wait);
    $('#os-start').textContent = g && g.t > 0 ? L('이어서 하기', 'Continue') : mode === 'daily' ? L('오늘의 판 시작', "Start today's boards") : L('시작하기', 'Start');
    $('#os-cover-p').textContent = g && g.t > 0 ? L(`지금까지 ${fmt(g.t)} 걸렸습니다`, `${fmt(g.t)} so far`)
      : mode === 'daily' ? ((g && g.day || T.kday()) >= LIFE_DAY ? L('세 판을 이어서 풀고 합친 시간으로 겨룹니다. 길을 되돌리면 하트가 하나 줄어듭니다', 'Solve three boards in a row; total time is ranked. Backing up costs a heart')
        : L('세 판을 이어서 풀고 합친 시간으로 겨룹니다. 하트는 내일 판부터 적용됩니다', 'Solve three boards in a row; total time is ranked. Hearts start with tomorrow\'s boards'))
      : L('누르면 시간이 흐르기 시작합니다', 'The timer starts when you press Start');
  }

  // ---- 판 고르기 ----
  function show() {
    running = false; hist = []; $('#os-out').hidden = true; $('#os-new').hidden = mode !== 'free';
    if (mode === 'daily') {
      const d = store.daily;
      g = d && d.day === T.kday() && d.boards ? d : {day: T.kday(), blank: true, stage: 0, path: [], t: 0};
      b = g.blank ? {w: 7, h: 7, walls: [], start: 24} : g.boards[g.stage];
      if (g.blank) g.path = [24];
      else if (!g.done && g.paths && g.paths[g.stage]) nextStage();   // 다 그린 뒤 다음 판으로 넘어가기 전에 나갔던 판
    } else {
      if (!store.free || store.free.lv !== store.lv) { const s = spec(store.lv); store.free = {lv: store.lv, b: make(...s), path: [], t: 0}; store.free.path = [store.free.b.start]; persist(); }
      g = store.free; b = g.b;
    }
    build(); cover();
    if (g.done) showDone();
  }
  async function begin() {
    if (mode === 'daily' && (g.blank || !g.tok)) {
      $('#os-start').disabled = true;
      try {
        const r = await fetch('/api/pz', {method: 'POST', body: JSON.stringify({g: 'stroke'})});
        const d = r.ok ? await r.json() : null;
        if (!d || !d.boards) throw 0;
        if (g.blank || d.day !== g.day) { g = store.daily = {day: d.day, tok: d.tok, boards: d.boards, stage: 0, paths: [], path: [d.boards[0].start], t: 0}; b = g.boards[0]; build(); }
        else { g.tok = d.tok; store.daily = g; }
        persist();
      } catch (e) { toast(L('오늘의 판을 받지 못했습니다. 잠시 뒤 다시 눌러 주세요', "Couldn't load today's boards. Please try again")); return; }
      finally { $('#os-start').disabled = false; }
    }
    running = true; last = performance.now(); cover(); render();
    board.focus({preventScroll: true}); T.fitGame();
  }
  $('#os-start').addEventListener('click', begin);

  // ---- 그리기: 끝 칸에서 끌어 이어 가고, 지나온 칸으로 되돌아가면 지움. 지나온 칸을 누르면 거기까지 되돌림 ----
  const cellAt = (x, y, loose) => {
    const a = cells[0].getBoundingClientRect(), z = cells[cells.length - 1].getBoundingClientRect();
    const cw = (z.right - a.left) / b.w, ch = (z.bottom - a.top) / b.h, c = Math.floor((x - a.left) / cw), r = Math.floor((y - a.top) / ch);
    if (c < 0 || c >= b.w || r < 0 || r >= b.h) return -1;
    // 칸 가장자리(안쪽 18%)는 무시해 대각선으로 스칠 때 엉뚱한 칸이 잡히지 않게
    const fx = (x - a.left) / cw - c, fy = (y - a.top) / ch - r;
    return !loose && (fx < .18 || fx > .82 || fy < .18 || fy > .82) ? -2 : r * b.w + c;
  };
  function step(i) {   // 끝 칸에서 i로 한 칸 (또는 같은 줄로 곧게 여러 칸). 바뀌면 true
    const p = g.path, tip = p[p.length - 1];
    if (i === tip || i < 0) return false;
    if (p.length > 1 && i === p[p.length - 2]) { p.pop(); return true; }
    const free = j => !b.walls.includes(j) && !p.includes(j);
    if (near(tip, i) && free(i)) { p.push(i); return true; }
    const sameRow = Math.floor(i / b.w) === Math.floor(tip / b.w), sameCol = i % b.w === tip % b.w;
    if (sameRow || sameCol) {   // 손가락이 빨라 칸을 건너뛰면 곧은 줄은 이어 줌 (되돌아가는 쪽도)
      const d = sameRow ? Math.sign(i - tip) : Math.sign(i - tip) * b.w, run = [];
      for (let j = tip + d; ; j += d) { run.push(j); if (j === i) break; }
      if (run.every(free)) { p.push(...run); return true; }
      const back = p.slice(-run.length - 1, -1).reverse();
      if (back.length === run.length && back.every((j, k) => j === run[k])) { p.length -= run.length; return true; }
    }
    return false;
  }
  let drag = null, kbBack = false;
  board.addEventListener('pointerdown', e => {
    if (!running || g.done || e.button > 0) return;
    const i = cellAt(e.clientX, e.clientY, true); if (i < 0) return;
    e.preventDefault(); kbd = false;
    const p = g.path, at = p.indexOf(i), before = p.slice();
    if (at >= 0) { if (at < p.length - 1) { p.length = at + 1; changed(); } }
    else if (!step(i)) { nudge(); return; }
    else changed();
    drag = {id: e.pointerId, before};
    try { board.setPointerCapture(e.pointerId); } catch (er) {}
  });
  board.addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    if (e.pointerType === 'mouse' && !e.buttons) { drag = null; return; }
    const i = cellAt(e.clientX, e.clientY);
    if (i >= 0 && step(i)) changed();
  });
  const save = before => { if (before.length !== g.path.length || before.some((x, k) => x !== g.path[k])) { hist.push(before); if (hist.length > 100) hist.shift(); render(); } };
  const retreated = before => before.some((x, k) => g.path[k] !== x);
  function charge() {   // 되돌린 값: 하트 1개, 하트가 없으면 처음부터
    if (!lives() || g.done) return;
    if (g.life > 0) {
      g.life--; render();
      live.textContent = L(`되돌렸습니다. 남은 하트 ${g.life}개`, `Backed up. ${g.life} lives left`);
      const h = $('#os-life').children[g.life];
      if (h && !calm && T.fxOn()) h.animate([{transform: 'scale(1.6)', opacity: 1}, {transform: 'scale(1)', opacity: 1}], {duration: 380, easing: 'ease-out'});
      if (g.life === 0) toast(L('하트를 다 썼습니다. 한 번 더 되돌리면 처음부터 다시 그립니다', 'No hearts left. Backing up again restarts the board'));
      return;
    }
    g.path = [b.start]; g.life = maxLife(); hist = []; lastLen = 1;
    toast(mode === 'daily' ? L('하트가 없어 이 판을 처음부터 다시 그립니다. 시간은 이어서 흐릅니다', 'Out of hearts: this board restarts. The clock keeps running')
      : L('하트가 없어 처음부터 다시 그립니다', 'Out of hearts: the board restarts'));
    if (!calm && T.fxOn()) board.animate([{transform: 'translateX(0)'}, {transform: 'translateX(-6px)'}, {transform: 'translateX(6px)'}, {transform: 'translateX(0)'}], {duration: 280});
    if (navigator.vibrate) try { navigator.vibrate([30, 40, 30]); } catch (e) {}
    render(); persist();
  }
  const endDrag = e => { if (drag && (!e || e.pointerId === drag.id)) { const d = drag; drag = null; if (!g.done) { save(d.before); if (retreated(d.before)) charge(); persist(); } } };
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(t => board.addEventListener(t, endDrag));
  addEventListener('blur', () => endDrag());
  board.addEventListener('contextmenu', e => e.preventDefault());
  function nudge() {   // 이어 갈 수 없는 칸: 끝 칸을 살짝 흔들어 어디서 이어 가는지 알려 줌
    const tip = cells[g.path[g.path.length - 1]];
    if (!calm) tip.animate([{transform: 'scale(1)'}, {transform: 'scale(1.15)'}, {transform: 'scale(1)'}], {duration: 260});
    live.textContent = L('끝 칸 옆의 빈칸으로만 이어 갈 수 있습니다', 'You can only continue from the end of the line');
  }
  let lastLen = 0;
  function changed() {
    const n = g.path.length;
    if (n > lastLen && navigator.vibrate && !calm) try { navigator.vibrate(4); } catch (e) {}
    lastLen = n; render(); tick++;
    if (n === openCount()) solved();
    else if (tick % 4 === 0) persist();
  }
  $('#os-undo').addEventListener('click', () => { if (running && !g.done && hist.length) { const before = g.path.slice(); g.path = hist.pop(); changed(); if (retreated(before)) charge(); persist(); } });
  $('#os-reset').addEventListener('click', () => {
    if (!running || g.done) return;
    if (g.path.length < 2) return toast(L('아직 그린 길이 없습니다', 'Nothing drawn yet'));
    hist.push(g.path.slice()); g.path = [b.start]; if (lives()) { g.life = maxLife(); hist = []; } changed(); persist();
  });

  // 키보드: 화살표로 이어 가고(지나온 칸 쪽이면 되돌림), Backspace로 한 칸 지우기
  board.addEventListener('keydown', e => {
    if (!running || g.done) return;
    const tip = g.path[g.path.length - 1], r = Math.floor(tip / b.w), c = tip % b.w;
    const to = {ArrowUp: r > 0 && tip - b.w, ArrowDown: r < b.h - 1 && tip + b.w, ArrowLeft: c > 0 && tip - 1, ArrowRight: c < b.w - 1 && tip + 1}[e.key];
    if (to !== undefined) { e.preventDefault(); kbd = true; const before = g.path.slice();
      if (to !== false && step(to)) { hist.push(before); changed(); const back = retreated(before); if (back && !kbBack) charge(); kbBack = back; } else render(); say(); return; }
    if (e.key === 'Backspace' || ((e.ctrlKey || e.metaKey) && e.key === 'z')) { e.preventDefault(); $('#os-undo').click(); }
  });
  board.addEventListener('focus', () => { if (board.matches(':focus-visible')) kbd = true; render(); });
  board.addEventListener('blur', () => render());
  function say() {
    const tip = g.path[g.path.length - 1];
    live.textContent = L(`${Math.floor(tip / b.w) + 1}행 ${tip % b.w + 1}열. 남은 칸 ${openCount() - g.path.length}`, `Row ${Math.floor(tip / b.w) + 1}, column ${tip % b.w + 1}. ${openCount() - g.path.length} left`);
  }

  // ---- 한 판 완성 ----
  function nextStage() { g.stage++; b = g.boards[g.stage]; g.path = [b.start]; g.life = maxLife(); lastLen = 1; hist = []; persist(); }
  function wave(then) {
    board.classList.add('win');
    if (calm || !T.fxOn()) return setTimeout(then, 250);
    g.path.forEach((i, k) => cells[i].animate([{transform: 'scale(1)'}, {transform: 'scale(1.12)', offset: .5}, {transform: 'scale(1)'}], {duration: 300, delay: k * 14, easing: 'ease-out'}));
    setTimeout(then, Math.min(900, g.path.length * 14 + 300));
  }
  function solved() {
    drag = null; const was = g;   // 효과가 도는 사이 모드를 바꾸면 화면은 그대로 두고, 돌아왔을 때 show()가 이어 줌
    if (mode === 'daily') {
      g.paths = g.paths || []; g.paths[g.stage] = g.path.slice();
      if (g.stage < g.boards.length - 1) {   // 다음 판으로 (시간은 이어서 흐름)
        running = false; persist();
        live.textContent = L(`${g.stage + 1}번째 판 완성! 다음 판으로 넘어갑니다`, `Board ${g.stage + 1} done! Next board`);
        wave(() => { if (g !== was) return; nextStage(); board.classList.remove('win'); build(); running = true; last = performance.now(); board.focus({preventScroll: true}); });
        return;
      }
      g.done = true; running = false; T.streak('stroke', g.day); persist();
      submit(); if (g.t >= MIN_T) ch.sign(Math.floor(g.t));
      wave(() => { if (g !== was) return; render(); if (!calm && T.fxOn()) T.confetti(); showDone(); });
    } else {
      g.done = true; running = false; store.top = Math.max(store.top, store.lv); persist();
      wave(() => { if (g !== was) return; render(); if (!calm && T.fxOn()) T.confetti(40); showDone(); });
    }
  }
  function showDone() {
    const daily = mode === 'daily';
    $('#os-k').textContent = daily ? L('오늘의 판 세 판 완성!', "All 3 daily boards solved!") : L(`${g.lv}단계 완성!`, `Level ${g.lv} cleared!`);
    $('#os-big').textContent = fmt(g.t);
    const k = T.streakOf('stroke');
    $('#os-sub').textContent = daily ? (k.n >= 2 ? T.streakText(k.n) : L('밤 12시(자정)에 새 판이 나옵니다', 'New boards at midnight (KST)')) : L('다음 단계는 판이 조금 더 커질 수 있습니다', 'Boards grow as you level up');
    $('#os-again').textContent = daily ? L('자유 플레이 하기', 'Play free mode') : L('다음 단계', 'Next level');
    $('#os-out').hidden = false; render();
    if (daily && T.dcNext) T.dcNext();   // 세 판이 끝나는 효과 뒤에 결과가 나오므로 '오늘의 도전' 다음 게임 줄을 여기서 붙임
    setTimeout(() => $('#os-out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}), 60);
  }
  $('#os-again').addEventListener('click', () => {
    if (mode === 'daily') { setMode('free'); if (!g.done) return begin(); }
    store.lv++; store.free = null; persist(); show(); begin();
  });
  $('#os-new').addEventListener('click', async () => {
    if (g && !g.done && g.path.length > 1 && !await T.ask(L('이 판을 그만두고 같은 단계의 다른 판을 할까요?', 'Skip to another board at this level?'), L('다른 판', 'Other board'), L('계속 하기', 'Keep going'))) return;
    store.free = null; persist(); show();
  });
  function setMode(m) {
    if (m === mode) return;
    mode = m; modeSeg.set(m);
    try { localStorage.setItem(MKEY, m); } catch (e) {}
    show();
  }
  const modeSeg = T.seg($('#os-mode'), v => setMode(v));
  modeSeg.set(mode);

  // 시간: 화면을 보고 있을 때만 흐름
  setInterval(() => {
    const now = performance.now(), dt = (now - last) / 1000; last = now;
    if (!g || g.done || !running || document.hidden || dt > 5) return;
    g.t += dt; timeEl.textContent = fmt(g.t);
    if (++tick % 10 === 0) persist();
  }, 1000);
  last = performance.now();
  addEventListener('pagehide', () => persist());

  // ---- 오늘의 판 랭킹 ----
  const rank = T.rankBoard('os', {
    g: () => 'stroke', fmt, streak: 'stroke',
    title: d => L(`오늘의 판 랭킹${d ? ` (${d})` : ''}`, `Today's ranking${d ? ` (${d})` : ''}`),
    empty: () => L('아직 아무도 없습니다. 오늘의 판 세 판을 풀면 1위로 올라갑니다', "No times yet. Solve today's boards to take #1"),
    onName: () => { const d = store.daily; if (d && d.done && d.pend) submit(); else rank.load(); }});
  async function submit() {
    const d = store.daily;
    if (!d || !d.done || !d.tok || d.ranked || d.day !== T.kday()) return;
    if (d.t < MIN_T) { toast(L('너무 빨리 끝나 랭킹에 넣지 않았습니다', 'Too fast to be ranked')); return; }
    const name = T.nick();
    if (!name) { d.pend = true; persist(); rank.openNick(); toast(L('닉네임을 정하면 오늘의 랭킹에 올라갑니다', "Set a name to join today's ranking")); return; }
    d.pend = false;
    try {
      const r = await fetch('/api/pz', {method: 'POST', body: JSON.stringify({g: 'stroke', tok: d.tok, ans: d.paths, t: Math.floor(d.t), name, d: T.dev()})});
      const res = await r.json().catch(() => ({}));
      if (r.ok && res.top) { d.ranked = true; persist(); rank.show(res); if (res.me) toast(L(`오늘의 랭킹 ${res.me.rank}위입니다`, `You're #${res.me.rank} today`)); }
      else if (res.old) toast(L('자정이 지나 어제 판은 랭킹에 넣지 않았습니다', "Past midnight, so yesterday's boards were not ranked"));
      else if (r.status === 400 && res.e === 'name') { d.pend = true; persist(); rank.openNick(T.nameErr(res.why)); }
      else if (r.status === 400) toast(L('기록을 확인하지 못해 랭킹에 올리지 못했습니다', "We couldn't verify this, so it was not ranked"));
      else throw 0;
    } catch (e) { d.pend = true; persist(); }
  }
  const ch = T.challenge({kind: () => 'stroke', fmt, low: true, box: $('#os-vs'),
    banner: v => L(`친구가 오늘의 한붓그리기 세 판을 ${fmt(v)}에 끝냈습니다. 이겨 보세요!`, `Your friend finished today's one-stroke boards in ${fmt(v)}. Can you beat it?`),
    onRival: () => { if (mode !== 'daily' && !(g && g.t > 0 && !g.done)) setMode('daily'); }});
  rank.load();
  show();
  if (store.daily && store.daily.done && store.daily.pend && T.nick()) submit();
  $('#os-share').addEventListener('click', () => {
    const daily = mode === 'daily';
    ch.share(daily ? L(`오늘의 한붓그리기 세 판을 ${fmt(g.t)}에 끝냈어요!`, `I finished today's one-stroke boards in ${fmt(g.t)}!`) : L(`한붓그리기 ${g.lv}단계를 깼어요!`, `I cleared one-stroke level ${g.lv}!`), daily ? Math.floor(g.t) : -1);
  });
  $('#os-card').addEventListener('click', () => {
    const daily = mode === 'daily', d = rank.get(), me = daily && d && d.me, st = daily ? T.streakText(T.streakOf('stroke').n) : '';
    T.card({icon: 'onestroke', color: '#047857', file: 'one-stroke', title: daily ? L('오늘의 한붓그리기', "Today's one stroke") : L(`한붓그리기 ${g.lv}단계`, `One stroke level ${g.lv}`),
      when: (k => L(`${+k.slice(4, 6)}월 ${+k.slice(6)}일`, `${k.slice(0, 4)}-${k.slice(4, 6)}-${k.slice(6)}`))(T.kday()), big: fmt(g.t),
      sub: [me ? L(`오늘의 랭킹 ${me.rank}위`, `#${me.rank} today`) : '', st].filter(Boolean).join(' · '),
      line: daily ? L('세 판 합친 시간', 'Total time, 3 boards') : L(`${b.w}×${b.h} 판`, `${b.w}×${b.h} board`), text: L(`한붓그리기를 ${fmt(g.t)}에 끝냈어요!`, `I finished a one-stroke puzzle in ${fmt(g.t)}!`)});
  });
})();
