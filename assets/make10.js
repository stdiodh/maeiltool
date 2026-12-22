// 10 만들기: 숫자 칸을 네모로 묶어 합이 10이면 사라짐. 2분 동안 많이 지울수록 높은 점수
(function(){
  const {$, L, toast} = T;
  const COLS = 8, ROWS = 12, TIME = 120, HINTS = 3;
  const KEY = 'maeiltool.make10' + (document.documentElement.lang === 'en' ? '.en' : '');
  const board = $('#mk'), cellsBox = $('#mk-cells'), box = $('#mk-sel'), sumEl = $('#mk-sum');
  const scoreEl = $('#mk-score'), timeEl = $('#mk-time'), bar = $('#mk-bar'), cover = $('#mk-cover'), live = $('#mk-live');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let loading = false, hold = false, played = 'daily', runId = 0, hintT = 0;   // hold: 섞거나 끝내기 직전 잠깐
  let shuf = 0, shufSeed = '', bonus = 0;
  const V2_FROM = '20261206';
  let g = [], cells = [], score = 0, left = TIME, running = false, last = 0, raf = 0, hints = HINTS, best = 0;
  let a = null, b = null, dragging = false, cur = {r: 0, c: 0}, anchor = null;
  // 화면 방향: 넓은 화면(PC·가로로 든 폰)은 판을 눕혀 가로로 길게. 판 자체(서버 검증)는 8×12 그대로, 보이는 것만 뒤집음
  let W = false, DR = ROWS, DC = COLS;
  const idx = (r, c) => W ? c * COLS + r : r * COLS + c;
  const toDisp = m => W ? {r0: m.c0, r1: m.c1, c0: m.r0, c1: m.r1} : m;
  function layout() {
    const w = board.parentElement.clientWidth, nw = w >= 560 || (innerWidth > innerHeight && innerWidth >= 480);
    if (nw === W && cells.length) return;
    W = nw; DR = W ? COLS : ROWS; DC = W ? ROWS : COLS;
    board.classList.toggle('wide', W);
    for (const el of [cellsBox, box.parentElement]) { el.style.gridTemplateColumns = `repeat(${DC},minmax(0,1fr))`; el.style.gridTemplateRows = `repeat(${DR},minmax(0,1fr))`; el.style.aspectRatio = `${DC}/${DR}`; }
    a = b = anchor = null; cur = {r: 0, c: 0};
    if (g.length) draw();
  }
  function draw() {
    cellsBox.replaceChildren(...(cells = Array.from({length: DR * DC}, (_, i) => { const s = document.createElement('span'), v = g[idx(Math.floor(i / DC), i % DC)]; s.textContent = v; s.dataset.v = v; s.dataset.c = v - 1; return s; })));
    paint();
  }
  addEventListener('resize', () => { if (!dragging) layout(); });
  // 오늘의 판: 모두 같은 판, 끝나면 '어디를 묶었는지'를 보내 서버가 점수를 다시 계산해 랭킹에 올림
  let mode = 'daily', tok = '', dday = '', moves = [], dev = '', myName = '';
  try {
    dev = localStorage.getItem('maeiltool.dev') || '';
    if (!/^[0-9a-f]{16}$/.test(dev)) { dev = [...crypto.getRandomValues(new Uint8Array(8))].map(x => x.toString(16).padStart(2, '0')).join(''); localStorage.setItem('maeiltool.dev', dev); }
    myName = localStorage.getItem('maeiltool.name') || '';
  } catch (e) {}
  const modeSeg = T.seg($('#mk-mode'), v => { if (loading) return modeSeg.set(mode); mode = v; if (!running) idle(); });
  try { best = +localStorage.getItem(KEY) || 0; } catch (e) {}
  const rnd = n => { const u = new Uint32Array(1); crypto.getRandomValues(u); return u[0] % n; };

  // 판 만들기: 1~9 무작위에, 칸 몇 군데는 옆 칸과 합이 10인 짝(3과 7 등)으로 심어 찾을 거리를 늘림.
  // 전체 합은 10의 배수로 맞춰 '전부 지우기'가 가능할 수도 있게 (server.py m10_pairs와 같은 방식)
  // 연습 판: 거꾸로 쌓기 (server.py m10_layered와 같은 방식). 빈 네모를 골라 그 안 몇 칸에 합 10을 넣는 일을 되풀이.
  // 나중에 넣은 묶음이 먼저 지울 묶음이라, 하나를 지우면 그 자리를 품은 바깥 묶음이 10이 되어 옆에서 다음 10이 생김
  const SHP = [[1, 2], [2, 1], [1, 3], [3, 1], [2, 2], [1, 4], [4, 1], [2, 3], [3, 2]];
  const sample = (arr, k) => { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = rnd(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a.slice(0, k); };
  const split10 = k => { for (;;) { const cuts = sample([1, 2, 3, 4, 5, 6, 7, 8, 9], k - 1).sort((x, y) => x - y), v = []; let p = 0; for (const c of cuts.concat(10)) { v.push(c - p); p = c; } if (v.every(x => x >= 1 && x <= 9)) return v; } };
  function layered() {
    const C = COLS, R = ROWS, n = C * R, b = new Array(n).fill(0), t = new Array(n).fill(-1), groups = [];
    const put = (cells, box) => { split10(cells.length).forEach((v, k) => { b[cells[k]] = v; t[cells[k]] = groups.length; }); groups.push([cells, box]); };
    for (let k = 0; k < 3000; k++) {
      const free = []; for (let i = 0; i < n; i++) if (!b[i]) free.push(i);
      if (!free.length) break;
      const f = free[rnd(free.length)], r = Math.floor(f / C), c = f % C, [h, w] = SHP[rnd(SHP.length)];
      const r0 = Math.max(0, Math.min(r, R - h)), c0 = Math.max(0, Math.min(c, C - w)), cells = [];
      for (let rr = r0; rr < r0 + h; rr++) for (let cc = c0; cc < c0 + w; cc++) cells.push(rr * C + cc);
      if (cells.some(x => b[x])) continue;
      const m = cells.length <= 3 || rnd(1000) >= 350 ? cells.length : 2 + rnd(Math.min(4, cells.length - 1) - 1);
      put(m >= cells.length ? cells : sample(cells, Math.min(m, 4)), [r0, c0, r0 + h - 1, c0 + w - 1]);
    }
    const inside = (gi, r, c) => groups.some(([, bb], gj) => gj > gi && bb[0] <= r && r <= bb[2] && bb[1] <= c && c <= bb[3]);
    for (let i = 0; i < n; i++) {
      if (b[i]) continue;
      const r = Math.floor(i / C), c = i % C; let ok = false;
      for (let gi = groups.length - 1; gi >= 0 && !ok; gi--) {
        const [cells, [r0, c0, r1, c1]] = groups[gi], bx = [Math.min(r0, r), Math.min(c0, c), Math.max(r1, r), Math.max(c1, c)], box = [];
        for (let rr = bx[0]; rr <= bx[2]; rr++) for (let cc = bx[1]; cc <= bx[3]; cc++) box.push(rr * C + cc);
        const add = box.filter(x => !b[x]);
        if (inside(gi, r, c) || cells.length + add.length > 6 || box.some(x => b[x] && t[x] < gi) || add.some(x => inside(gi, Math.floor(x / C), x % C))) continue;
        cells.push(...add); groups[gi][1] = bx;
        split10(cells.length).forEach((v, k) => { b[cells[k]] = v; t[cells[k]] = gi; });
        ok = true;
      }
      if (!ok) b[i] = 1 + rnd(9);
    }
    return b;
  }
  function deal(given) {
    g = given ? given.slice() : layered();
    draw();
  }
  const rect = (p, q) => ({r0: Math.min(p.r, q.r), r1: Math.max(p.r, q.r), c0: Math.min(p.c, q.c), c1: Math.max(p.c, q.c)});
  function sumOf(R) { let s = 0, n = 0; for (let r = R.r0; r <= R.r1; r++) for (let c = R.c0; c <= R.c1; c++) { const v = g[idx(r, c)]; if (v) { s += v; n++; } } return [s, n]; }
  // 아직 지울 수 있는 네모가 있는지 (2차원 누적합으로 모든 네모를 빠르게 봄)
  function findMove() {
    const P = Array.from({length: ROWS + 1}, () => new Array(COLS + 1).fill(0));
    for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) P[r + 1][c + 1] = g[r * COLS + c] + P[r][c + 1] + P[r + 1][c] - P[r][c];
    for (let r0 = 0; r0 < ROWS; r0++) for (let c0 = 0; c0 < COLS; c0++) {
      for (let r1 = r0; r1 < ROWS; r1++) for (let c1 = c0; c1 < COLS; c1++) {
        const s = P[r1 + 1][c1 + 1] - P[r0][c1 + 1] - P[r1 + 1][c0] + P[r0][c0];
        if (s === 10) return {r0, r1, c0, c1};
        if (s > 10) break;
      }
    }
    return null;
  }

  function paint() {
    const R = a && b ? rect(a, b) : null;
    let s = 0, n = 0;
    if (R) [s, n] = sumOf(R);
    box.hidden = !R;
    if (R) {
      box.style.cssText = `grid-area:${R.r0 + 1}/${R.c0 + 1}/${R.r1 + 2}/${R.c1 + 2}`;
      box.className = 'mk-sel' + (s === 10 ? ' ok' : s > 10 ? ' over' : '') + (R.r0 === 0 ? ' edge' : '');
      box.dataset.s = n ? s : '';   // 네모 바로 옆에 지금 합을 보여 줌 (10이면 초록)
    }
    sumEl.textContent = R && n ? L(`합 ${s}`, `Sum ${s}`) : '';
    sumEl.className = 'mk-sum' + (s === 10 ? ' ok' : s > 10 ? ' over' : '');
    cells.forEach((el, i) => {
      const r = Math.floor(i / DC), c = i % DC, v = g[idx(r, c)];
      el.className = (v ? '' : 'gone') + (R && r >= R.r0 && r <= R.r1 && c >= R.c0 && c <= R.c1 && v ? (s === 10 ? ' in ok' : ' in') : '') + (!running || dragging || anchor || r !== cur.r || c !== cur.c || !board.matches(':focus-visible') ? '' : ' cur');
    });
    return [s, n];
  }
  // 더 지울 네모가 없으면 남은 숫자를 빈칸은 그대로 둔 채 섞음. 오늘의 판은 날짜·몇 번째인지로 정해진 순서라
  // 서버(server.py m10_reshuffle)가 같은 결과로 점수를 다시 계산함. 20번 섞어도 안 되면(합으로 10이 안 나오는 숫자만 남음) 끝
  const prng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const hash = s => { let h = 2166136261; for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return h >>> 0; };
  function reshuffle() {
    shuf++;
    const r = prng(hash(`make10|${shufSeed}|${shuf}`)), left1 = [];
    g.forEach((v, i) => { if (v) left1.push(i); });
    for (let k = 0; k < 20; k++) {
      const vals = left1.map(i => g[i]);
      for (let i = vals.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [vals[i], vals[j]] = [vals[j], vals[i]]; }
      left1.forEach((i, n) => g[i] = vals[n]);
      if (findMove()) return true;
    }
    return false;
  }
  function commit() {
    const R = a && b ? rect(a, b) : null;
    a = b = anchor = null;
    if (!R || !running) return paint();
    const [s, n] = sumOf(R);
    if (s === 10) {
      for (let r = R.r0; r <= R.r1; r++) for (let c = R.c0; c <= R.c1; c++) {
        const i = idx(r, c);
        if (g[i]) g[i] = 0;
      }
      fxClear(R, n);
      score += n; scoreEl.textContent = score; T.bump(scoreEl); moves.push(W ? [R.c0, R.r0, R.c1, R.r1] : [R.r0, R.c0, R.r1, R.c1]);   // 서버에는 늘 8×12 기준 좌표로
      if (navigator.vibrate) try { navigator.vibrate(12); } catch (e) {}
      live.textContent = L(`${n}칸 지움, ${score}점`, `Cleared ${n}, score ${score}`);
      paint();
      if (!findMove()) {
        const id = runId, fin = why => { if (id === runId) end(why); }; hold = true;
        if (g.every(v => !v)) setTimeout(() => fin('clear'), calm ? 0 : 350);
        else if (reshuffle()) setTimeout(() => { if (id !== runId || !running) return; hold = false; draw(); waveIn(); toast(L('더 만들 10이 없어 남은 숫자를 섞었습니다', 'No tens left, so the numbers were shuffled')); live.textContent = L('남은 숫자를 섞었습니다', 'Numbers shuffled'); }, calm ? 0 : 350);
        else setTimeout(() => fin('stuck'), calm ? 0 : 350);
      }
    } else {
      paint();
      // 틀린 네모는 손을 뗀 뒤에도 잠깐 합을 빨갛게 남겨 왜 안 됐는지 보이게
      if (n > 1) {
        live.textContent = L(`합이 ${s}입니다. 10이 되어야 합니다`, `That adds up to ${s}, not 10`);
        sumEl.textContent = L(`합 ${s}`, `Sum ${s}`); sumEl.className = 'mk-sum ' + (s > 10 ? 'over' : 'under') + (calm ? '' : ' shake');
        clearTimeout(commit.t); commit.t = setTimeout(() => { if (!a) { sumEl.textContent = ''; sumEl.className = 'mk-sum'; } }, 900);
      }
    }
  }

  // 지울 때: 칸마다 같은 색 점이 튀고, 네모 가운데에 +점수, 이어서 지우면 콤보
  // 칸 색은 숫자마다 정해진 파스텔(1~9). 지울 때 튀는 점도 그 숫자 색 계열
  const TINT = ['#F472B6', '#FB923C', '#FACC15', '#A3E635', '#4ADE80', '#2DD4BF', '#60A5FA', '#818CF8', '#C084FC'];
  let combo = 0, lastClear = 0;
  function fxClear(R, n) {
    const now = performance.now(), D = R;   // R은 화면 좌표
    combo = now - lastClear < 3000 ? combo + 1 : 1; lastClear = now;
    let sx = 0, sy = 0, k = 0;
    for (let r = D.r0; r <= D.r1; r++) for (let c = D.c0; c <= D.c1; c++) {
      const el = cells[r * DC + c]; if (!el || el.classList.contains('gone')) continue; const v = +el.dataset.c;
      const [x, y] = T.center(el); sx += x; sy += y; k++;
      T.burst(x, y, TINT[v] || '#60A5FA', n > 6 ? 5 : 8);
    }
    if (!k) return;
    const words = n >= 8 ? L('엄청나요!', 'Amazing!') : n >= 5 ? L('멋져요!', 'Great!') : '';
    T.pop(sx / k, sy / k, `+${n}`);
    if (combo >= 2) setTimeout(() => T.pop(sx / k, sy / k - 30, L(`콤보 ×${combo}`, `Combo ×${combo}`), true), 160);
    else if (words) setTimeout(() => T.pop(sx / k, sy / k - 30, words, true), 160);
  }
  // 시작할 때 칸이 물결처럼 차례로 나타남
  function waveIn() {
    if (calm || !T.fxOn()) return;
    cells.forEach((el, i) => el.animate([{transform: 'scale(.4)', opacity: 0}, {transform: 'scale(1)', opacity: 1}], {duration: 320, delay: (Math.floor(i / DC) + i % DC) * 22, easing: 'cubic-bezier(.3,1.4,.5,1)', fill: 'backwards'}));
  }

  // 손가락·마우스: 누른 칸에서 끄는 칸까지 네모
  function at(e) {
    const r = cellsBox.getBoundingClientRect();
    const c = Math.floor((e.clientX - r.left) / r.width * DC), w = Math.floor((e.clientY - r.top) / r.height * DR);
    return {r: Math.max(0, Math.min(DR - 1, w)), c: Math.max(0, Math.min(DC - 1, c))};
  }
  cellsBox.addEventListener('pointerdown', e => {
    if (!running || hold || e.button > 0) return;
    e.preventDefault(); dragging = true; anchor = null;
    a = b = at(e); try { cellsBox.setPointerCapture(e.pointerId); } catch (er) {} paint();
  });
  cellsBox.addEventListener('pointermove', e => {
    if (!dragging) return;
    const p = at(e); if (p.r !== b.r || p.c !== b.c) { b = p; paint(); }
  });
  const up = () => { if (!dragging) return; dragging = false; commit(); };
  cellsBox.addEventListener('pointerup', up);
  const cancelDrag = () => { if (!dragging) return; dragging = false; a = b = null; paint(); };
  cellsBox.addEventListener('pointercancel', cancelDrag);
  cellsBox.addEventListener('lostpointercapture', cancelDrag);   // 뗀 신호 없이 포인터를 잃으면 선택만 지움
  addEventListener('blur', cancelDrag);

  // 키보드: 화살표로 이동, 스페이스로 시작점 → 화살표로 넓히고 → 스페이스로 확정, Esc 취소
  board.addEventListener('keydown', e => {
    if (!running || hold) return;
    const d = {ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1]}[e.key];
    if (d) {
      e.preventDefault();
      cur = {r: Math.max(0, Math.min(DR - 1, cur.r + d[0])), c: Math.max(0, Math.min(DC - 1, cur.c + d[1]))};
      if (anchor) { a = anchor; b = cur; }
      const [s] = paint();
      live.textContent = anchor ? L(`합 ${s}`, `Sum ${s}`) : (g[idx(cur.r, cur.c)] || L('빈 칸', 'empty')) + L(` (${cur.r + 1}줄 ${cur.c + 1}칸)`, ` (row ${cur.r + 1}, col ${cur.c + 1})`);
    } else if (e.key === ' ' || e.key === 'Enter') {
      e.preventDefault();
      if (!anchor) { anchor = a = b = {...cur}; const [s] = paint(); live.textContent = L(`시작점, 합 ${s}. 화살표로 넓히고 스페이스로 확정`, `Start, sum ${s}. Extend with arrows, press Space to confirm`); }
      else { b = cur; commit(); }
    } else if (e.key === 'Escape' && anchor) { e.preventDefault(); a = b = anchor = null; paint(); live.textContent = L('선택 취소', 'Cancelled'); }
  });
  board.addEventListener('focus', paint); board.addEventListener('blur', paint);

  // 시간: 다른 탭에 가 있는 동안은 멈춤
  function tick(now) {
    if (!running) return;
    if (!document.hidden) left -= (now - last) / 1000;
    last = now;
    if (left <= 0) { left = 0; showTime(); return end('time'); }
    showTime(); raf = requestAnimationFrame(tick);
  }
  function showTime() {
    const s = Math.ceil(left);
    timeEl.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
    bar.style.transform = `scaleX(${left / TIME})`;
    bar.classList.toggle('low', left <= 15); timeEl.classList.toggle('low', left <= 10 && running);
  }
  document.addEventListener('visibilitychange', () => { last = performance.now(); });

  async function start() {
    if (loading) return;
    const go = $('#mk-go'); loading = true;
    moves = []; tok = ''; dday = '';
    if (mode === 'daily') {
      go.disabled = true; go.textContent = L('판 받는 중…', 'Loading…');
      try {
        const r = await fetch('/api/daily', {method: 'POST', body: '{}'});
        const d = r.ok ? await r.json() : null;
        if (!d || !Array.isArray(d.board) || d.board.length !== ROWS * COLS) throw 0;
        deal(d.board); tok = d.tok; dday = d.day;
      } catch (e) {
        toast(L('오늘의 판을 받지 못해 연습 판으로 합니다', "Couldn't load today's board. Playing practice instead"));
        mode = 'practice'; modeSeg.set('practice'); deal();
      }
      go.disabled = false;
    } else deal();
    loading = false; hold = false; played = mode; runId++; clearTimeout(hintT);
    score = 0; left = TIME; hints = HINTS; a = b = anchor = null; cur = {r: 0, c: 0};
    shuf = 0; shufSeed = tok ? dday : String(Math.random()); bonus = 0;
    if (!tok && !findMove()) deal();
    $('#mk-mode-field').hidden = true;
    scoreEl.textContent = 0; $('#mk-hint').textContent = L(`힌트 ${hints}`, `Hint ${hints}`); $('#mk-hint').disabled = false;
    cover.hidden = true; $('#out').hidden = true; $('#mk-again').hidden = true; $('#share').hidden = true; $('#mk-ctl').hidden = false;
    running = true; last = performance.now(); combo = 0; showTime(); paint(); waveIn();
    cancelAnimationFrame(raf); raf = requestAnimationFrame(tick);
    board.focus({preventScroll: true});
    // 점수·판·버튼이 한 화면에 들어오게
    T.fitGame();
  }
  function end(why) {
    if (!running) return;
    running = false; cancelAnimationFrame(raf); a = b = anchor = null; paint();
    $('#mk-ctl').hidden = true;
    // 다 지우면 남은 초만큼 보너스 (연습 판, 12월 6일 판부터의 오늘의 판)
    bonus = why === 'clear' && (!tok || dday >= V2_FROM) ? Math.max(0, Math.floor(left)) : 0;
    if (bonus) { score += bonus; scoreEl.textContent = score; }
    const isBest = score > best;
    if (isBest) { best = score; try { localStorage.setItem(KEY, best); } catch (e) {} }
    $('#k').textContent = why === 'clear' ? L('전부 지웠습니다! 🎉', 'Board cleared! 🎉') : why === 'stuck' ? L('더 만들 10이 없습니다', 'No more tens to make') : why === 'quit' ? L('여기서 끝냈습니다', 'Stopped') : L('시간 종료', "Time's up");
    countUp($('#big'), score, v => L(`${v}점`, `${v} points`));
    if ((isBest && score) || why === 'clear') setTimeout(() => T.confetti(), 250);
    const pct = Math.round(score / (ROWS * COLS) * 100);
    // 칸 수·보너스는 아래 기록 영수증에 있으니 여기엔 새 기록·연속·도전 결과만
    $('#sub').textContent = isBest && score ? L('새 최고 기록!', 'New best!') : L(`전체의 ${pct}%를 지웠습니다`, `Cleared ${pct}% of the board`);
    if (tok && moves.length) { const st = T.streakText(T.streak('make10', dday).n); if (st) $('#sub').textContent += ' · ' + st; }
    if (score) { ch.sign(score); const vs = ch.vs(score); if (vs) $('#sub').textContent += ' · ' + vs; }
    $('#out').hidden = false; cover.hidden = false; $('#share').hidden = !score; $('#mk-mode-field').hidden = false;
    if (tok && moves.length) { if (myName) submit(myName); else askName(); }
    $('#mk-go').textContent = mode === 'daily' ? L('오늘의 판 다시 하기', "Replay today's board") : L('새 연습 판', 'New practice board');
    cover.querySelector('p').textContent = mode === 'daily' ? L('다시 해도 가장 높은 점수만 남습니다', 'Only your best score counts') : L('매번 새로 섞인 판입니다', 'A new random board each time');
    $('#mk-again').textContent = $('#mk-go').textContent; $('#mk-again').hidden = false;
    receipt(isBest);
    $('#best').textContent = '';   // 최고 기록은 영수증 안에
    $('#out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'});
  }
  // 기록 영수증: 지운 칸·보너스·최고 기록·오늘 순위를 한 줄씩
  function receipt(isBest) {
    const n = score - bonus, d = new Date(), me = played === 'daily' && rankBox._d && rankBox._d.me;
    const row = (k, v, cls) => `<div class="line${cls ? ' ' + cls : ''}"><span>${k}</span><span>${v}</span></div>`;
    $('#mk-lines').innerHTML =
      row(played === 'daily' ? L(`오늘의 판 · ${d.getMonth() + 1}월 ${d.getDate()}일`, `Daily board · ${d.toLocaleDateString('en', {month: 'short', day: 'numeric'})}`) : L('연습 판', 'Practice board'), L(`${TIME / 60}분`, `${TIME / 60} min`), 'head') +
      row(L('지운 칸', 'Tiles cleared'), L(`${n}칸 / ${ROWS * COLS}`, `${n} / ${ROWS * COLS}`)) +
      (bonus ? row(L('남은 시간 보너스', 'Time bonus'), `+${bonus}`) : '') +
      row(L('내 최고 기록', 'Personal best'), L(`${best}점`, `${best}`)) +
      `<div class="line" id="mk-rank-row"${me ? '' : ' hidden'}><span>${L('오늘 순위', 'Rank today')}</span><span>${me ? L(`${me.rank}위`, `#${me.rank}`) : ''}</span></div>` +
      row(L('점수', 'Score'), L(`${score}점`, `${score}`), 'total');
  }
  function countUp(el, to, f) {
    if (calm || !T.fxOn() || to < 2) { el.textContent = f(to); return; }
    const t0 = performance.now(), D = Math.min(900, 300 + to * 8);
    const step = now => { const p = Math.min(1, (now - t0) / D), v = Math.round(to * (1 - Math.pow(1 - p, 3))); el.textContent = f(v); if (p < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }
  function showBest() { $('#best').textContent = best ? L(`이 기기 최고 기록: ${best}점`, `Best on this device: ${best} points`) : ''; }

  // 친구 도전장: 친구 링크로 왔으면 친구 점수를 먼저 보여 줌
  const ch = T.challenge({kind: () => 'make10', fmt: v => L(`${v}점`, `${v} pts`), box: $('#vs'),
    banner: v => L(`친구가 ${v}점을 냈습니다. 이겨 보세요!`, `Your friend scored ${v}. Can you beat it?`)});
  // ---- 랭킹 ----
  const rankBox = $('#mk-rank'), nameBox = $('#mk-namebox'), nameIn = $('#mk-name');
  function idle() {
    $('#mk-go').textContent = mode === 'daily' ? L('오늘의 판 시작', "Play today's board") : L('연습 시작', 'Start practice');
    cover.querySelector('p').textContent = mode === 'daily' ? L('모두 같은 판으로 겨룹니다. 자정에 새 판이 나옵니다', 'Everyone plays the same board. A new one comes at midnight (KST)') : L('매번 새로 섞인 판입니다. 랭킹에는 올라가지 않습니다', 'A new random board each time. Not ranked');
  }
  function askName() {
    nameBox.hidden = false; nameIn.value = myName; $('#mk-name-err').textContent = '';
    // 결과와 이름 칸이 한눈에 보이게. 휴대폰은 자판이 화면을 가리지 않게 바로 포커스하지 않음
    setTimeout(() => { nameBox.scrollIntoView({block: 'center', behavior: calm ? 'auto' : 'smooth'}); if (!matchMedia('(pointer: coarse)').matches) nameIn.focus({preventScroll: true}); }, 60);
  }
  async function submit(name) {
    const err = $('#mk-name-err'), btn = $('#mk-name-go');
    btn.disabled = true; err.textContent = '';
    try {
      const r = await fetch('/api/score', {method: 'POST', body: JSON.stringify({tok, moves, name, d: dev, left: bonus})});
      const d = await r.json().catch(() => ({}));
      if (r.status === 400 && d.e === 'name') { nameBox.hidden = false; err.textContent = T.nameErr(d.why); nameIn.focus(); return; }
      if (!r.ok) throw 0;
      setNick(name);
      nameBox.hidden = true;
      if (d.old) { toast(L('자정이 지나 어제 판은 랭킹에 넣지 않았습니다', 'Past midnight, so yesterday’s board was not ranked')); return loadRank(); }
      showRank(d, true);
    } catch (e) { err.textContent = L('랭킹에 올리지 못했습니다. 잠시 뒤 다시 눌러 주세요', 'Could not submit. Please try again'); nameBox.hidden = false; }
    finally { btn.disabled = false; }
  }
  function showRank(d, fresh) {
    const list = $('#mk-rank-list'), me = d.me;
    const day = d.day ? `${+d.day.slice(4, 6)}/${+d.day.slice(6)}` : '';
    $('#mk-rank-h').textContent = L(`오늘의 랭킹 (${+d.day.slice(4, 6)}월 ${+d.day.slice(6)}일)`, `Today's ranking (${day})`);
    $('#mk-rank-n').textContent = d.total ? L(`${d.total}명 참여 · 자정에 새로 시작합니다`, `${d.total} players · resets at midnight KST`) : L('아직 아무도 없습니다. 오늘의 판을 끝내면 1위로 올라갑니다', 'No scores yet. Finish today\'s board to take #1');
    const shown = d.top.slice(0, rankBox.dataset.all ? 50 : 10);
    list.replaceChildren(...shown.map((x, i) => {
      const li = document.createElement('li');
      if (me && me.rank === i + 1 && me.name === x.n) li.className = 'me';
      li.append(Object.assign(document.createElement('i'), {textContent: i + 1}), T.rkName(x), Object.assign(document.createElement('b'), {textContent: x.s}));
      return li;
    }));
    $('#mk-rank-more').hidden = !!rankBox.dataset.all || d.top.length <= 10;
    $('#mk-rank-me').textContent = me ? L(`내 순위 ${me.rank}위 · 오늘 최고 ${me.score}점`, `You: #${me.rank} · today's best ${me.score}`) + T.rankMove('make10', d) : '';
    T.rankStrip($('#mk-rank-y'), d, v => L(`${v}점`, `${v}`), 'make10');
    T.yearBoard('mk', d, v => L(`${v}점`, `${v}`));
    rankBox._d = d;
    const rr = $('#mk-rank-row'); if (rr && me && played === 'daily') { rr.lastChild.textContent = L(`${me.rank}위`, `#${me.rank}`); rr.hidden = false; }
    if (fresh && me) { toast(L(`랭킹 ${me.rank}위에 올랐습니다`, `You're #${me.rank} today`)); }
  }
  function loadRank() { const fail = () => { if (!rankBox._d) $('#mk-rank-n').textContent = L('랭킹을 불러오지 못했습니다. 잠시 뒤 새로고침해 주세요', 'Could not load the ranking. Please refresh later'); };
    fetch('/api/rank?d=' + dev).then(r => r.ok ? r.json() : null).then(d => d ? showRank(d) : fail()).catch(fail); }
  $('#mk-rank-more').addEventListener('click', () => { rankBox.dataset.all = 1; showRank(rankBox._d); });
  $('#mk-name-form').addEventListener('submit', e => { e.preventDefault(); const v = nameIn.value.trim(); if (v.length < 2) { $('#mk-name-err').textContent = L('두 글자 이상 써 주세요', 'At least 2 characters'); return; } submit(v); });
  $('#mk-name-skip').addEventListener('click', () => { nameBox.hidden = true; });
  // 닉네임: 랭킹에 나오는 이름. 언제든 바꿀 수 있고, 오늘 기록이 있으면 랭킹의 이름도 바로 바뀜
  const nickForm = $('#mk-nick-form'), nickIn = $('#mk-nick-in'), nickErr = $('#mk-nick-err');
  function setNick(n) {
    myName = n; try { n ? localStorage.setItem('maeiltool.name', n) : localStorage.removeItem('maeiltool.name'); } catch (e) {}
    const b = $('#mk-nick'); b.textContent = n || L('아직 정하지 않았습니다', 'Not set yet'); b.classList.toggle('none', !n);
    $('#mk-rename').textContent = n ? L('바꾸기', 'Change') : L('정하기', 'Set name');
    $('#mk-rename').setAttribute('aria-label', n ? L('닉네임 바꾸기', 'Change your name') : L('닉네임 정하기', 'Set your name'));
  }
  $('#mk-rename').addEventListener('click', () => {
    nickForm.hidden = !nickForm.hidden; nickErr.textContent = '';
    if (!nickForm.hidden) { nickIn.value = myName; nickIn.focus(); nickIn.select(); }
  });
  nickForm.addEventListener('submit', async e => {
    e.preventDefault();
    const v = nickIn.value.trim().replace(/\s+/g, ' ');
    if (v.length < 2) { nickErr.textContent = L('두 글자 이상 써 주세요', 'At least 2 characters'); return; }
    const btn = nickForm.querySelector('button'); btn.disabled = true;
    try {
      const r = await fetch('/api/name', {method: 'POST', body: JSON.stringify({name: v, d: dev})});
      const d = await r.json().catch(() => ({}));
      if (r.status === 400 && d.e === 'name') { nickErr.textContent = T.nameErr(d.why); return; }
      if (!r.ok) throw 0;
      setNick(v); nickForm.hidden = true; toast(L(`닉네임을 '${v}'(으)로 정했습니다`, `Your name is now ${v}`));
      if (d.top) showRank(d);
    } catch (err) { nickErr.textContent = L('저장하지 못했습니다. 잠시 뒤 다시 눌러 주세요', 'Could not save. Please try again'); }
    finally { btn.disabled = false; }
  });
  setNick(myName); idle(); loadRank();

  $('#mk-go').addEventListener('click', start);
  $('#mk-again').addEventListener('click', start);
  $('#mk-quit').addEventListener('click', () => end('quit'));
  $('#mk-hint').addEventListener('click', () => {
    if (!running || hold || !hints) return;
    const m0 = findMove(); if (!m0) return;
    const m = toDisp(m0);
    hints--; $('#mk-hint').textContent = L(`힌트 ${hints}`, `Hint ${hints}`); $('#mk-hint').disabled = !hints;
    a = {r: m.r0, c: m.c0}; b = {r: m.r1, c: m.c1}; paint(); box.classList.add('hint');
    live.textContent = L(`${m.r0 + 1}줄 ${m.c0 + 1}칸부터 ${m.r1 + 1}줄 ${m.c1 + 1}칸까지`, `Row ${m.r0 + 1} col ${m.c0 + 1} to row ${m.r1 + 1} col ${m.c1 + 1}`);
    clearTimeout(hintT); hintT = setTimeout(() => { if (!dragging && !anchor) { a = b = null; paint(); } }, 1400);
    board.focus({preventScroll: true});
  });
  $('#share').addEventListener('click', () => ch.share(L(`10 만들기 ${score}점 나왔어요. 저를 이길 수 있나요?`, `I scored ${score} in Make 10. Can you beat me?`), score));
  layout(); deal(); showTime(); showBest();
  // 결과 이미지: 점수·오늘 순위·연속 참여
  $('#card').addEventListener('click', () => {
    const me = rankBox._d && rankBox._d.me, daily = played === 'daily', st = daily ? T.streakText(T.streakOf('make10').n) : '';
    T.card({icon: 'make10', color: '#1D4ED8', file: 'make10', title: daily ? L('10 만들기 · 오늘의 판', 'Make 10 · Daily board') : L('10 만들기 · 연습', 'Make 10 · Practice'),
      when: (d => L(`${+d.slice(4, 6)}월 ${+d.slice(6)}일`, `${d.slice(0, 4)}-${d.slice(4, 6)}-${d.slice(6)}`))(T.kday()), big: L(`${score}점`, `${score} pts`),
      sub: [daily && me ? L(`오늘의 랭킹 ${me.rank}위`, `#${me.rank} today`) : '', st].filter(Boolean).join(' · '),
      line: L(`전체 ${ROWS * COLS}칸 중 ${Math.round(score / (ROWS * COLS) * 100)}% 지움`, `Cleared ${Math.round(score / (ROWS * COLS) * 100)}% of the board`),
      text: L(`10 만들기 ${score}점 나왔어요. 저를 이길 수 있나요?`, `I scored ${score} in Make 10. Can you beat me?`)});
  });
})();
