// 블록 채우기: 조각 3개를 판에 놓아 가로·세로 한 줄을 채우면 지워짐. 놓을 곳이 없으면 끝. 시간 제한 없음, 진행은 기기에 저장
(function(){
  const {$, L, toast} = T;
  const N = 8, en = document.documentElement.lang === 'en';
  const KEY = 'maeiltool.blocks' + (en ? '.en' : ''), BEST = KEY + '.best', DKEY = KEY + '.day', MKEY = 'maeiltool.blocks.mode';
  // 비슷한 밝기의 파스텔 여덟 가지. 모양과 상관없이 조각마다 무작위 (한 번에 나오는 세 조각은 서로 다른 색)
  const COLORS = ['#F7A8C4', '#FDB89A', '#FCD38D', '#EFE38A', '#9EDDB8', '#93D6E0', '#A8C8F8', '#C7B5F5'];
  // 조각 모양 [행, 열] 과 나오는 비율
  const rot = p => p.map(([r, c]) => [c, -r]);
  const norm = p => { const r0 = Math.min(...p.map(x => x[0])), c0 = Math.min(...p.map(x => x[1])); return p.map(([r, c]) => [r - r0, c - c0]); };
  const rots = (p, n) => { const out = [norm(p)]; let q = p; for (let i = 1; i < n; i++) { q = rot(q); out.push(norm(q)); } return out; };
  const line = n => Array.from({length: n}, (_, i) => [0, i]);
  const SHAPES = [];
  const add = (list, w) => list.forEach(p => SHAPES.push({p, w}));
  add([[[0, 0]]], 2);
  add(rots(line(2), 2), 3); add(rots(line(3), 2), 3); add(rots(line(4), 2), 2); add(rots(line(5), 2), 1);
  add([[[0, 0], [0, 1], [1, 0], [1, 1]]], 3);
  add([[[0, 0], [0, 1], [0, 2], [1, 0], [1, 1], [1, 2], [2, 0], [2, 1], [2, 2]]], 1);
  add(rots([[0, 0], [1, 0], [1, 1]], 4), 2);
  add(rots([[0, 0], [1, 0], [2, 0], [2, 1]], 4), 1);
  add(rots([[0, 0], [0, 1], [0, 2], [1, 1]], 4), 1);
  add(rots([[0, 0], [0, 1], [0, 2], [1, 0], [1, 1], [1, 2]], 2), 1);
  const TOTAL = SHAPES.reduce((s, x) => s + x.w, 0);
  const cryptoR = () => { const u = new Uint32Array(1); crypto.getRandomValues(u); return u[0] / 4294967296; };
  // 오늘의 판은 모양을 씨앗 난수로 뽑아 모두에게 같은 순서로 나옴 (서버 daily_games.bl_deal과 같은 순서로 씀). 색은 판마다 무작위
  let R = null;
  const rnd = () => (R || cryptoR)();
  const pickShape = () => { let x = rnd() * TOTAL; for (let i = 0; i < SHAPES.length; i++) { x -= SHAPES[i].w; if (x < 0) return i; } return 0; };
  // 같은 묶음에 이미 나온 모양·색은 피함
  function pick(have) {
    have = have.filter(Boolean);
    let s = pickShape(); for (let k = 0; k < 8 && have.some(t => t.s === s); k++) s = pickShape();
    const free = COLORS.map((_, i) => i).filter(i => !have.some(t => t.c === i));
    return {s, c: free[Math.floor(cryptoR() * free.length)]};
  }
  // 새 조각 묶음(want: 채울 칸). 판에 자리가 있으면 적어도 한 조각은 놓을 수 있게 다시 뽑음
  function deal(want = [true, true, true]) {
    let out;
    for (let k = 0; k < 30; k++) {
      out = [null, null, null];
      want.forEach((w, i) => { if (w) out[i] = pick(out); });
      if (out.some(t => t && anyFit(t))) break;
    }
    return out;
  }

  const boardEl = $('#bl'), cellsEl = $('#bl-cells'), trayEl = $('#bl-tray'), live = $('#bl-live');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let st = null, best = 0, sel = -1, cur = {r: 0, c: 0}, preview = null, busy = false, mode = 'daily';
  const daily = () => mode === 'daily' && st && st.d;
  try { best = +localStorage.getItem(BEST) || 0; const m = localStorage.getItem(MKEY); mode = m ? (m === 'free' ? 'free' : 'daily') : (localStorage.getItem(KEY) ? 'free' : 'daily'); } catch (e) {}   // 이미 하던 판이 있으면 처음엔 자유 플레이로
  if (/[?&]m=daily\b/.test(location.search)) mode = 'daily';   // '오늘의 도전'에서 들어오면 오늘의 판으로

  const cells = Array.from({length: N * N}, () => document.createElement('span'));
  cellsEl.replaceChildren(...cells);
  const shapeOf = t => SHAPES[t.s].p;
  const size = p => [Math.max(...p.map(x => x[0])) + 1, Math.max(...p.map(x => x[1])) + 1];
  const fits = (p, r, c) => p.every(([dr, dc]) => { const rr = r + dr, cc = c + dc; return rr >= 0 && cc >= 0 && rr < N && cc < N && !st.g[rr * N + cc]; });
  const anyFit = t => { const p = shapeOf(t); for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if (fits(p, r, c)) return true; return false; };

  function newGame(d) {
    R = d ? T.rng(d.seed) : null;
    st = {g: new Array(N * N).fill(0), tray: [], score: 0, swaps: 2, over: false, streak: 0, d: d || undefined}; st.tray = deal();
    sel = -1; preview = null; $('#bl-out').hidden = true; save(); render();
    live.textContent = d ? L('오늘의 판을 시작합니다. 모두에게 같은 조각이 나옵니다', "Today's board. Everyone gets the same pieces") : L('새 판을 시작합니다', 'New game');
  }
  // 오늘의 판을 처음부터: 서버에서 오늘의 씨앗과 시작 표를 받음 (같은 날 다시 하면 같은 조각 순서, 랭킹에는 가장 좋은 기록)
  async function newDaily() {
    busy = true;
    try {
      const d = await play.start(), keep = st && st.d && st.d.day === d.day ? st.d.best : 0;
      busy = false; newGame({day: d.day, seed: d.seed, tok: d.tok, moves: '', best: keep || 0});
    } catch (e) { busy = false; toast(L('오늘의 판을 받지 못했습니다. 자유 플레이로 합니다', "Couldn't load today's board. Switching to free play")); setMode('free'); }
  }
  function save() {
    if (!st) return;
    try { if (st.d) { st.rs = R ? R.s : 0; localStorage.setItem(DKEY, JSON.stringify(st)); } else localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {}
  }
  const myBest = () => st && st.d ? st.d.best || 0 : best;

  function render(boardOnly) {
    if (!boardOnly) T.rec([[L('자유 플레이 최고', 'Free play best'), L(`${best}점`, `${best}`)], [L('오늘의 판 내 최고', "Today's board best"), st.d && st.d.best ? L(`${st.d.best}점`, `${st.d.best}`) : '-'], [L('지금 점수', 'Score now'), L(`${st.score}점`, `${st.score}`)], [L('남은 조각 바꾸기', 'Piece swaps left'), L(`${st.swaps}번`, `${st.swaps}`)]]);
    const pv = preview && preview.ok ? new Set(shapeOf(st.tray[preview.i]).map(([dr, dc]) => (preview.r + dr) * N + preview.c + dc)) : null;
    const pvColor = preview && preview.ok ? COLORS[st.tray[preview.i].c] : '';
    // 미리 놓아 보면 지워질 줄을 표시
    let willClear = new Set();
    if (pv) {
      const g = st.g.slice(); pv.forEach(i => g[i] = 1);
      for (let r = 0; r < N; r++) if ([...Array(N).keys()].every(c => g[r * N + c])) for (let c = 0; c < N; c++) willClear.add(r * N + c);
      for (let c = 0; c < N; c++) if ([...Array(N).keys()].every(r => g[r * N + c])) for (let r = 0; r < N; r++) willClear.add(r * N + c);
    }
    cells.forEach((el, i) => {
      const v = st.g[i];
      el.className = (v ? 'on' : '') + (pv && pv.has(i) ? ' pv' : '') + (willClear.has(i) ? ' wc' : '') + (sel >= 0 && !preview && i === cur.r * N + cur.c && boardEl.matches(':focus-visible') ? ' cur' : '');
      el.style.background = v ? COLORS[v - 1] : pv && pv.has(i) ? pvColor : '';
    });
    if (boardOnly) return;   // 끄는 중에는 조각 줄을 다시 그리지 않음 (손가락을 놓친 것으로 처리되지 않게)
    trayEl.replaceChildren(...st.tray.map((t, i) => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'bl-slot' + (sel === i ? ' sel' : ''); b.dataset.i = i;
      if (!t) { b.disabled = true; b.setAttribute('aria-label', L('빈 자리', 'Empty')); return b; }
      const p = shapeOf(t), [h, w] = size(p), ok = anyFit(t);
      if (!ok) b.classList.add('nofit');
      b.setAttribute('aria-label', L(`조각 ${i + 1}: ${p.length}칸, 가로 ${w} 세로 ${h}`, `Piece ${i + 1}: ${p.length} blocks, ${w} wide ${h} tall`) + (ok ? '' : L(' (놓을 곳 없음)', ' (no room)')));
      b.append(pieceEl(t, 'bl-mini'));
      return b;
    }));
    $('#bl-score').textContent = st.score; $('#bl-best').textContent = Math.max(myBest(), st.score);
    const sw = $('#bl-swap'); sw.textContent = L(`조각 바꾸기 ${st.swaps}`, `New pieces ${st.swaps}`); sw.disabled = !st.swaps || st.over;
  }
  function pieceEl(t, cls) {
    const p = shapeOf(t), [h, w] = size(p), d = document.createElement('div');
    d.className = cls; d.style.gridTemplateColumns = `repeat(${w},1fr)`; d.style.gridTemplateRows = `repeat(${h},1fr)`; d.style.aspectRatio = `${w}/${h}`; d.style.setProperty('--w', w);
    p.forEach(([r, c]) => { const s = document.createElement('i'); s.style.gridArea = `${r + 1}/${c + 1}`; s.style.background = COLORS[t.c]; d.append(s); });
    return d;
  }

  function place(i, r, c) {
    const t = st.tray[i]; if (!t || busy) return false;
    const p = shapeOf(t); if (!fits(p, r, c)) return false;
    p.forEach(([dr, dc]) => st.g[(r + dr) * N + c + dc] = t.c + 1);
    st.score += p.length; st.tray[i] = null; sel = -1; preview = null;
    if (st.d) st.d.moves += `${i}${r}${c}`;
    // 꽉 찬 줄 찾기
    const rows = [], cols = [];
    for (let k = 0; k < N; k++) {
      if ([...Array(N).keys()].every(x => st.g[k * N + x])) rows.push(k);
      if ([...Array(N).keys()].every(x => st.g[x * N + k])) cols.push(k);
    }
    const lines = rows.length + cols.length;
    if (navigator.vibrate) try { navigator.vibrate(lines ? [10, 40, 18] : 8); } catch (e) {}
    const finish = () => {
      if (lines) {
        rows.forEach(k => { for (let x = 0; x < N; x++) st.g[k * N + x] = 0; });
        cols.forEach(k => { for (let x = 0; x < N; x++) st.g[x * N + k] = 0; });
        // 한꺼번에 지운 줄 수의 제곱 × 10, 연달아 지우면 연속 횟수마다 20점 더 (서버 daily_games.bl_bonus와 같음)
        st.streak = (st.streak || 0) + 1;
        const bonus = 10 * lines * lines + 20 * (st.streak - 1); st.score += bonus;
        live.textContent = L(`${lines}줄 지움, ${bonus}점 추가`, `Cleared ${lines} line${lines > 1 ? 's' : ''}, +${bonus}`) + (st.streak > 1 ? L(` (${st.streak}번 연속)`, ` (${st.streak} in a row)`) : '');
        if (lines > 1 || st.streak > 1) toast((lines > 1 ? L(`${lines}줄 한꺼번에! `, `${lines} lines at once! `) : '') + (st.streak > 1 ? L(`${st.streak}번 연속! `, `${st.streak} in a row! `) : '') + `+${bonus}`);
        if (lines >= 3 || st.streak >= 4) T.confetti(30);
      } else { st.streak = 0; live.textContent = L(`놓았습니다. ${st.score}점`, `Placed. Score ${st.score}`); }
      if (st.tray.every(x => !x)) st.tray = deal();
      if (stuck()) return;
      save(); render();
    };
    if (lines && !calm) {
      busy = true; render();
      const hit = new Set(); rows.forEach(k => { for (let x = 0; x < N; x++) hit.add(k * N + x); }); cols.forEach(k => { for (let x = 0; x < N; x++) hit.add(x * N + k); });
      let sx = 0, sy = 0;
      hit.forEach(i => { const [x, y] = T.center(cells[i]); sx += x; sy += y; if (i % 2 === 0 || hit.size < 12) T.burst(x, y, COLORS[(st.g[i] || 1) - 1], 4); cells[i].classList.add('clr'); });
      T.pop(sx / hit.size, sy / hit.size, `+${10 * lines * lines + 20 * (st.streak || 0)}`, lines > 1 || st.streak > 0);
      setTimeout(() => { busy = false; finish(); }, 260);
    } else finish();
    return true;
  }
  // 놓을 곳이 없을 때: 조각 바꾸기가 남았으면 그걸 권하고, 없으면 끝
  function stuck() {
    if (st.tray.some(x => x && anyFit(x))) { $('#bl-swap').classList.remove('pulse'); return false; }
    if (st.swaps > 0) {
      save(); render(); $('#bl-swap').classList.add('pulse');
      const m = L('놓을 곳이 없습니다. 조각 바꾸기를 눌러 보세요', 'No room for these pieces. Try New pieces');
      live.textContent = m; toast(m); return true;
    }
    over(); return true;
  }
  function over() {
    st.over = true;
    const isBest = st.score > myBest();
    if (isBest) { if (st.d) st.d.best = st.score; else { best = st.score; try { localStorage.setItem(BEST, best); } catch (e) {} } }
    if (isBest && st.score) setTimeout(() => T.confetti(), 200);
    save(); render();
    $('#bl-k').textContent = L('놓을 곳이 없습니다', 'No room left');
    $('#bl-big').textContent = L(`${st.score}점`, `${st.score} points`);
    $('#bl-k').textContent = st.d ? L('오늘의 판 끝 · 놓을 곳이 없습니다', "Today's board is over") : L('놓을 곳이 없습니다', 'No room left');
    $('#bl-sub').textContent = isBest ? L('새 최고 기록입니다!', 'New best score!') : L(`최고 기록 ${myBest()}점`, `Best: ${myBest()}`);
    $('#bl-out').hidden = false;
    if (st.d && st.d.moves && st.d.sent !== st.d.moves) { st.d.sent = st.d.moves; save(); play.send({tok: st.d.tok, moves: st.d.moves}); }
    setTimeout(() => { $('#bl-again').focus({preventScroll: true}); $('#bl-out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}); }, 50);
  }

  // ---- 끌어서 놓기 (손가락·마우스) ----
  let drag = null;
  function cellAt(x, y) {
    const r = cellsEl.getBoundingClientRect(), cs = r.width / N;
    return {r: Math.round((y - r.top) / cs), c: Math.round((x - r.left) / cs), cs};
  }
  trayEl.addEventListener('pointerdown', e => {
    const b = e.target.closest('.bl-slot'); if (!b || b.disabled || st.over || busy || e.button > 0) return;
    const i = +b.dataset.i, t = st.tray[i]; if (!t) return;
    e.preventDefault();
    if (drag) dropDrag();   // 앞의 끌기가 끝나지 않은 채 남아 있으면 먼저 치움
    const cs = cellsEl.getBoundingClientRect().width / N, [h, w] = size(shapeOf(t));
    const ghost = pieceEl(t, 'bl-ghost'); ghost.style.width = w * cs + 'px'; document.body.append(ghost);
    // 손가락이면 조각을 손가락 위로 띄워 가리지 않게
    const lift = e.pointerType === 'touch' ? h * cs + 28 : h * cs / 2;
    drag = {i, b, ghost, w, h, cs, lift, x0: e.clientX, y0: e.clientY, moved: false, id: e.pointerId};
    try { trayEl.setPointerCapture(e.pointerId); } catch (er) {} b.classList.add('lifted');
    moveGhost(e.clientX, e.clientY);
  });
  function moveGhost(x, y) {
    const d = drag, left = x - d.w * d.cs / 2, topY = y - d.lift;
    d.ghost.style.transform = `translate(${left}px,${topY}px)`;
    const a = cellAt(left, topY);
    const ok = fits(shapeOf(st.tray[d.i]), a.r, a.c);
    preview = ok ? {i: d.i, r: a.r, c: a.c, ok} : null;
    d.ghost.classList.toggle('bad', !ok);
    render(true);
  }
  trayEl.addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    if (e.pointerType === 'mouse' && !e.buttons) { endDrag(e, false); return; }   // 버튼을 뗀 신호를 놓쳤으면 지금 놓음
    if (Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) > 8) drag.moved = true;
    moveGhost(e.clientX, e.clientY);
  });
  // 끌던 조각 그림자를 모두 치움 (놓기·취소·창 전환·포인터를 잃었을 때 공통)
  function clearGhosts() { document.querySelectorAll('.bl-ghost').forEach(g => g.remove()); }
  function dropDrag() { if (!drag) return; drag = null; clearGhosts(); preview = null; render(); }
  const endDrag = (e, cancel) => {
    if (!drag || e.pointerId !== drag.id) return;
    const d = drag; drag = null; clearGhosts();
    if (!cancel && d.moved && preview && preview.ok) { place(d.i, preview.r, preview.c); return; }
    preview = null;
    if (!cancel && !d.moved) { sel = sel === d.i ? -1 : d.i; render(); if (sel >= 0) live.textContent = L('놓을 칸을 누르세요', 'Tap where to place it'); return; }
    render();
  };
  trayEl.addEventListener('pointerup', e => endDrag(e, false));
  trayEl.addEventListener('pointercancel', e => endDrag(e, true));
  trayEl.addEventListener('lostpointercapture', e => endDrag(e, true));   // 놓은 뒤에는 drag가 이미 비어 있어 아무 일 없음
  trayEl.addEventListener('contextmenu', e => { if (drag) e.preventDefault(); });
  addEventListener('blur', dropDrag);
  document.addEventListener('visibilitychange', () => { if (document.hidden) dropDrag(); });
  trayEl.addEventListener('click', e => { if (e.detail === 0) { const b = e.target.closest('.bl-slot'); if (b && !b.disabled) { sel = +b.dataset.i; preview = null; render(); boardEl.focus(); kbPreview(); } } });   // 키보드 Enter

  // 조각을 고른 뒤 판을 누르면 누른 곳을 가운데로 놓음 (마우스는 올려 두면 미리 보임)
  const tapAnchor = e => { const t = st.tray[sel]; const [h, w] = size(shapeOf(t)); const a = cellAt(e.clientX, e.clientY), cs = a.cs, r = cellsEl.getBoundingClientRect();
    return {r: Math.floor((e.clientY - r.top) / cs) - Math.floor((h - 1) / 2), c: Math.floor((e.clientX - r.left) / cs) - Math.floor((w - 1) / 2)}; };
  cellsEl.addEventListener('pointermove', e => {
    if (sel < 0 || drag || e.pointerType === 'touch') return;
    const a = tapAnchor(e), ok = fits(shapeOf(st.tray[sel]), a.r, a.c);
    preview = ok ? {i: sel, r: a.r, c: a.c, ok} : null; render();
  });
  cellsEl.addEventListener('pointerleave', () => { if (sel >= 0 && !drag) { preview = null; render(); } });
  cellsEl.addEventListener('click', e => {
    if (sel < 0 || st.over) return;
    const a = tapAnchor(e);
    if (!place(sel, a.r, a.c)) { live.textContent = L('여기에는 놓을 수 없습니다', "Doesn't fit there"); if (!calm) { boardEl.classList.remove('no'); void boardEl.offsetWidth; boardEl.classList.add('no'); } }
  });

  // 키보드: 조각 버튼에서 Enter → 판에서 화살표로 옮기고 Enter로 놓기, Esc 취소
  function kbPreview() { if (sel < 0) return; const ok = fits(shapeOf(st.tray[sel]), cur.r, cur.c); preview = {i: sel, r: cur.r, c: cur.c, ok}; render(); live.textContent = (ok ? '' : L('놓을 수 없는 자리. ', "Doesn't fit. ")) + L(`${cur.r + 1}줄 ${cur.c + 1}칸`, `Row ${cur.r + 1}, column ${cur.c + 1}`); }
  boardEl.addEventListener('keydown', e => {
    if (sel < 0) return;
    const d = {ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1]}[e.key];
    if (d) { e.preventDefault(); cur = {r: Math.max(0, Math.min(N - 1, cur.r + d[0])), c: Math.max(0, Math.min(N - 1, cur.c + d[1]))}; kbPreview(); }
    else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); const i = sel; if (place(i, cur.r, cur.c)) { const nb = trayEl.querySelector('.bl-slot:not([disabled])'); nb && nb.focus(); } else kbPreview(); }
    else if (e.key === 'Escape') { e.preventDefault(); const i = sel; sel = -1; preview = null; render(); const b = trayEl.children[i]; b && b.focus(); }
  });
  boardEl.addEventListener('blur', () => { if (preview && !drag) { preview = null; render(); } });

  $('#bl-swap').addEventListener('click', () => {
    if (!st || !st.swaps || st.over || busy) return;   // 줄이 지워지는 중에는 기다림 (판이 바뀌기 전에 새 조각을 뽑지 않게)
    st.swaps--; if (st.d) st.d.moves += 's';
    st.tray = st.tray.some(Boolean) ? deal(st.tray.map(Boolean)) : deal();
    sel = -1; preview = null; save(); render(); live.textContent = L('조각을 새로 받았습니다', 'Got new pieces');
    stuck();
  });
  const restart = () => mode === 'daily' ? newDaily() : newGame();
  $('#bl-new').addEventListener('click', async () => {
    if (!st || busy) return;   // 판을 받는 중이거나 줄이 지워지는 중
    const q = st.d ? L('오늘의 판을 처음부터 다시 할까요? 지금 점수는 사라지고, 오늘 랭킹에는 가장 좋은 기록이 남습니다.', "Restart today's board? This game is lost; your best today stays on the ranking.")
                   : L('지금 판을 버리고 새로 시작할까요? 지금 점수는 사라집니다.', 'Start a new game? Your current game will be lost.');
    if (st.score > 0 && !st.over && !await T.ask(q, L('새로 시작', 'Start over'), L('계속하기', 'Keep playing'))) return; restart(); });
  $('#bl-again').addEventListener('click', () => { restart(); boardEl.scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}); });
  $('#bl-share').addEventListener('click', () => T.share(st.d ? L(`오늘의 블록 채우기 ${st.score}점! 같은 조각으로 이겨 보세요`, `I scored ${st.score} on today's Block Fill board. Same pieces for you!`)
                                                               : L(`블록 채우기 ${st.score}점! 이길 수 있나요?`, `I scored ${st.score} in Block Fill. Can you beat it?`)));

  // ---- 오늘의 판 랭킹 ----
  const play = T.playDaily('bl', 'blocks', {
    fmt: v => L(`${v}점`, `${v}`),
    title: d => L(`오늘의 판 랭킹${d ? ` (${d})` : ''}`, `Today's board ranking${d ? ` (${d})` : ''}`),
    empty: () => L('아직 아무도 없습니다. 오늘의 판을 끝내면 1위로 올라갑니다', "No scores yet. Finish today's board to take #1")});
  function resume() { render(); if (st.over) over(); else if (stuck()) {} else if (st.score) live.textContent = L('지난 판을 이어서 합니다', 'Continuing your last game'); }
  function setMode(m) {
    if (busy || drag) return modeSeg.set(mode);
    save(); mode = m; modeSeg.set(m); sel = -1; preview = null; $('#bl-out').hidden = true;
    try { localStorage.setItem(MKEY, m); } catch (e) {}
    let s = null; try { s = JSON.parse(localStorage.getItem(m === 'daily' ? DKEY : KEY) || 'null'); } catch (e) {}
    const ok = s && Array.isArray(s.g) && s.g.length === N * N && Array.isArray(s.tray);
    if (m === 'daily') {
      if (ok && s.d && s.d.day === T.kday() && Number.isInteger(s.d.seed)) { st = s; R = T.rng(s.d.seed); R.s = s.rs >>> 0; resume(); }
      else { st = ok && s.d ? s : null; newDaily(); }
    } else { R = null; if (ok && !s.d) { st = s; resume(); } else newGame(); }
  }
  const modeSeg = T.seg($('#bl-mode'), v => { if (v !== mode) setMode(v); else modeSeg.set(mode); });
  setMode(mode);
})();
