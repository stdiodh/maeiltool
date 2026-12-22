// 네모 로직: 줄마다 적힌 숫자만큼 칸을 칠해 숨은 그림을 찾는 퍼즐.
// 오늘의 판은 서버(puzzles.py)에서 받아 모두 같은 판으로 시간을 겨루고, 자유 플레이 판은 여기서 만듦 (줄 추론만으로 답이 하나로 풀리는 판만)
(function(){
  const {$, $$, L, toast} = T;
  const en = document.documentElement.lang === 'en';
  const KEY = 'maeiltool.nono' + (en ? '.en' : ''), MKEY = 'maeiltool.nono.mode';
  const SIZES = [5, 8, 12], MIN_T = 20, LIVES = 3, PEN = 20;
  // 하트 판(g.sol이 있음): 틀린 칸을 칠하면 하트가 줄고 그 칸은 빨간 ✕(3)로 잠김. 칸 값 0 빈칸, 1 칠함, 2 ✕, 3 틀린 칸
  const life = () => !!(g && g.sol);
  const pen = () => g.pen || PEN;
  const total = () => g.t + (life() ? g.miss * pen() : 0);   // 기록 = 걸린 시간 + 실수 벌점
  const board = $('#nn'), wrap = $('#nn-wrap'), live = $('#nn-live'), timeEl = $('#nn-time');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) {}
  store.best = store.best || {};
  let mode = 'daily', g = null, tool = 1, kbd = false, running = false, last = 0, tick = 0, hist = [], cur = 0;
  try { const m = localStorage.getItem(MKEY); mode = m === 'free' ? 'free' : 'daily'; } catch (e) {}
  if (/[?&]m=daily\b/.test(location.search)) mode = 'daily';
  const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };

  // ---- 판 만들기 (자유 플레이) ----
  const clueOf = line => { const o = []; let run = 0; for (const v of line) { if (v === 1) run++; else if (run) { o.push(run); run = 0; } } if (run) o.push(run); return o.length ? o : [0]; };
  // 한 줄에서 정해진 칸과 어긋나지 않게 묶음을 놓는 모든 방법을 따져, 칸마다 칠할 수 있는지(can1)·비울 수 있는지(can0)
  function lineOptions(clue, cur) {
    const n = cur.length, cl = clue.filter(x => x), K = cl.length, can1 = new Array(n).fill(false), can0 = new Array(n).fill(false);
    const tail = new Array(K + 1).fill(0);
    for (let j = K - 1; j >= 0; j--) tail[j] = cl[j] + tail[j + 1] + (j + 1 < K ? 1 : 0);
    const memo = new Map();
    const fits = (s, e) => { for (let k = s; k < e; k++) if (cur[k] === 0) return false; return !(e < n && cur[e] === 1); };
    const ok = (i, j) => {
      const key = i * 64 + j; if (memo.has(key)) return memo.get(key);
      let res = false;
      if (j === K) { res = true; for (let k = i; k < n; k++) if (cur[k] === 1) { res = false; break; } }
      else for (let s = i; s <= n - tail[j]; s++) {
        if (s > i && cur[s - 1] === 1) break;
        if (fits(s, s + cl[j]) && ok(Math.min(n, s + cl[j] + 1), j + 1)) { res = true; break; }
      }
      memo.set(key, res); return res;
    };
    const walk = (i, j) => {
      if (j === K) { for (let k = i; k < n; k++) can0[k] = true; return; }
      for (let s = i; s <= n - tail[j]; s++) {
        if (s > i && cur[s - 1] === 1) break;
        const e = s + cl[j];
        if (!fits(s, e) || !ok(Math.min(n, e + 1), j + 1)) continue;
        for (let k = i; k < s; k++) can0[k] = true;
        for (let k = s; k < e; k++) can1[k] = true;
        if (e < n) can0[e] = true;
        walk(Math.min(n, e + 1), j + 1);
      }
    };
    if (!ok(0, 0)) return null;
    walk(0, 0); return [can1, can0];
  }
  function logicSolve(rows, cols) {
    const R = rows.length, C = cols.length, a = new Array(R * C).fill(-1);
    for (let changed = true; changed;) {
      changed = false;
      for (let r = 0; r < R; r++) {
        const line = a.slice(r * C, r * C + C); if (!line.includes(-1)) continue;
        const o = lineOptions(rows[r], line); if (!o) return null;
        for (let c = 0; c < C; c++) if (line[c] === -1 && o[0][c] !== o[1][c]) { a[r * C + c] = o[0][c] ? 1 : 0; changed = true; }
      }
      for (let c = 0; c < C; c++) {
        const line = Array.from({length: R}, (_, r) => a[r * C + c]); if (!line.includes(-1)) continue;
        const o = lineOptions(cols[c], line); if (!o) return null;
        for (let r = 0; r < R; r++) if (line[r] === -1 && o[0][r] !== o[1][r]) { a[r * C + c] = o[0][r] ? 1 : 0; changed = true; }
      }
    }
    return a.includes(-1) ? null : a;
  }
  function make(n) {
    const rng = T.rng(crypto.getRandomValues(new Uint32Array(1))[0]);
    for (let tries = 0; tries < 400; tries++) {
      const sym = Math.floor(rng() * 3), gr = Array.from({length: n}, () => Array.from({length: n}, () => rng() < 0.56 ? 1 : 0));
      if (sym === 0) for (const row of gr) for (let c = 0; c < n >> 1; c++) row[n - 1 - c] = row[c];
      if (sym === 1) for (let r = 0; r < n >> 1; r++) gr[n - 1 - r] = gr[r].slice();
      const sm = gr.map((row, r) => row.map((v, c) => {
        let k = 0, area = 0;
        for (let rr = Math.max(0, r - 1); rr < Math.min(n, r + 2); rr++) for (let cc = Math.max(0, c - 1); cc < Math.min(n, c + 2); cc++) { k += gr[rr][cc]; area++; }
        return k * 3 >= area * 2 ? 1 : k * 3 <= area ? 0 : v;
      }));
      const flat = sm.flat(), fill = flat.reduce((a, b) => a + b, 0) / flat.length;
      if (fill < 0.42 || fill > 0.72) continue;
      if (sm.some(row => !row.includes(1)) || sm[0].some((_, c) => sm.every(row => !row[c]))) continue;
      const rows = sm.map(clueOf), cols = sm[0].map((_, c) => clueOf(sm.map(row => row[c])));
      const sol = logicSolve(rows, cols);
      if (sol && sol.every((v, i) => v === flat[i])) return {n, rows, cols, sol: flat.join('')};
    }
    return null;
  }

  // ---- 판 그리기 ----
  let cells = [], rowEls = [], colEls = [];
  let runsR = [], runsC = [];
  const runsOf = get => { const o = []; let s0 = -1; for (let k = 0; k <= g.n; k++) { const on = k < g.n && get(k) === '1'; if (on && s0 < 0) s0 = k; if (!on && s0 >= 0) { o.push([s0, k - s0]); s0 = -1; } } return o; };
  function build() {
    const n = g.n;
    runsR = life() ? Array.from({length: n}, (_, r) => runsOf(k => g.sol[r * n + k])) : [];
    runsC = life() ? Array.from({length: n}, (_, c) => runsOf(k => g.sol[k * n + c])) : [];
    board.style.setProperty('--n', n);
    board.className = 'nn' + (n >= 10 ? ' big' : '') + (g.done ? ' win' : '');
    const kids = [document.createElement('div')]; kids[0].className = 'nn-corner';
    colEls = g.cols.map((cl, c) => { const d = document.createElement('div'); d.className = 'nn-cc' + (c % 5 === 4 && c < n - 1 ? ' b5' : ''); d.replaceChildren(...cl.map(x => Object.assign(document.createElement('span'), {textContent: x}))); return d; });
    kids.push(...colEls);
    cells = []; rowEls = [];
    g.rows.forEach((cl, r) => {
      const d = document.createElement('div'); d.className = 'nn-rc' + (r % 5 === 4 && r < n - 1 ? ' b5' : ''); d.replaceChildren(...cl.map(x => Object.assign(document.createElement('span'), {textContent: x})));
      rowEls.push(d); kids.push(d);
      for (let c = 0; c < n; c++) {
        const b = document.createElement('i'); b.dataset.i = r * n + c;
        b.className = [c % 5 === 4 || c === n - 1 ? 'br' : '', r % 5 === 4 || r === n - 1 ? 'bb' : '', r === 0 ? 'bt' : ''].join(' ').trim();
        cells.push(b); kids.push(b);
      }
    });
    board.replaceChildren(...kids);
    render();
  }
  const lineDone = (cl, vals) => { const a = clueOf(vals); return a.length === cl.length && a.every((x, k) => x === cl[k]); };
  const rowVals = r => g.v.slice(r * g.n, r * g.n + g.n);
  const colVals = c => Array.from({length: g.n}, (_, r) => g.v[r * g.n + c]);
  function render() {
    if (!g) return;
    const n = g.n;
    cells.forEach((b, i) => {
      const v = g.v[i];
      b.classList.toggle('on', v === 1); b.classList.toggle('x', v === 2 || v === 3); b.classList.toggle('bad', v === 3);
      b.classList.toggle('cur', i === cur && kbd && document.activeElement === board);
    });
    g.rows.forEach((cl, r) => rowEls[r].classList.toggle('done', lineDone(cl, rowVals(r))));
    g.cols.forEach((cl, c) => colEls[c].classList.toggle('done', lineDone(cl, colVals(c))));
    if (life()) {   // 다 칠한 묶음의 숫자는 하나씩 흐리게
      runsR.forEach((rs, r) => rs.forEach(([a, l], k) => { const sp = rowEls[r].children[k]; if (sp) sp.classList.toggle('ok', g.v.slice(r * n + a, r * n + a + l).every(x => x === 1)); }));
      runsC.forEach((rs, c) => rs.forEach(([a, l], k) => { const sp = colEls[c].children[k]; let ok = true; for (let j = a; j < a + l; j++) if (g.v[j * n + c] !== 1) ok = false; if (sp) sp.classList.toggle('ok', ok); }));
    }
    const lf = $('#nn-life'); lf.hidden = !life();
    if (life()) { lf.replaceChildren(...Array.from({length: LIVES}, (_, k) => Object.assign(document.createElement('i'), {className: k < g.life ? 'on' : ''}))); lf.setAttribute('aria-label', L(`남은 하트 ${g.life}개`, `${g.life} lives left`)); }
    $('#nn-reset').hidden = life();
    timeEl.textContent = fmt(g.t);
    $('#nn-fill').textContent = `${g.v.filter(x => x === 1).length} / ${g.total}`;
    $('#nn-undo').disabled = !hist.length || g.done || !running;
    $('#nn-miss').hidden = !life() || !g.miss; if (life()) $('#nn-miss').textContent = L(`실수 ${g.miss} · +${g.miss * pen()}초`, `${g.miss} miss · +${g.miss * pen()}s`);
    $$('#nn-tool button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.v === tool));
    const D = s => store.best[s] ? fmt(store.best[s]) : '-';
    T.rec([[L('오늘의 판 내 기록', "Today's board"), store.daily && store.daily.day === T.kday() && store.daily.done ? fmt(store.daily.t + (store.daily.sol ? store.daily.miss * (store.daily.pen || PEN) : 0)) : '-'],
           ...SIZES.map(s => [L(`${s}×${s} 최고 기록`, `${s}×${s} best`), D(s)]),
           [L('연속 참여', 'Streak'), (k => k.n ? L(`${k.n}일 (최고 ${k.best}일)`, `${k.n} day${k.n > 1 ? "s" : ""} (best ${k.best})`) : '-')(T.streakOf('nono'))]]);
  }
  function cover() {
    const wait = !running && !(g && g.done);
    wrap.classList.toggle('over', !!(g && g.over));
    $('#nn-cover').hidden = !wait; wrap.classList.toggle('wait', wait);
    if (g && g.over) {
      $('#nn-start').textContent = L('다시 도전', 'Try again');
      $('#nn-cover-p').textContent = mode === 'daily' ? L(`하트를 모두 잃었습니다. 처음부터 다시 풀고, 시간과 실수 벌점은 이어집니다`, 'Out of lives. Start the board again; the clock and penalties carry on')
        : L('하트를 모두 잃었습니다. 판을 처음부터 다시 풉니다', 'Out of lives. Start the board again');
      return;
    }
    $('#nn-start').textContent = g && g.t > 0 ? L('이어서 풀기', 'Continue') : mode === 'daily' ? L('오늘의 판 시작', "Start today's board") : L('시작하기', 'Start');
    $('#nn-cover-p').textContent = g && g.t > 0 ? L(`지금까지 ${fmt(g.t)} 풀었습니다`, `${fmt(g.t)} so far`)
      : mode === 'daily' ? (g && !g.blank && !g.sol ? L('오늘의 판은 하트 없이 겨룹니다. 내일 판부터 하트 3개가 있습니다', "Today's board has no lives. Lives start with tomorrow's board")
        : L('모두 같은 판으로 시간을 겨룹니다. 틀린 칸을 칠하면 하트가 줄고 실수마다 20초가 더해집니다', 'Everyone gets the same board. A wrong cell costs a life and adds 20 seconds'))
      : L('누르면 시간이 흐르기 시작합니다', 'The timer starts when you press Start');
  }

  // ---- 판 고르기 ----
  function fresh(p, extra) { return Object.assign({n: p.n, rows: p.rows, cols: p.cols, v: new Array(p.n * p.n).fill(0), t: 0, done: false, total: p.rows.flat().reduce((a, b) => a + b, 0)},
    p.sol ? {sol: p.sol, pen: p.pen || PEN, life: LIVES, miss: 0, log: '', over: false} : {}, extra); }
  function show() {
    running = false; hist = []; cur = 0;
    $('#nn-out').hidden = true; $('#nn-size-field').hidden = mode !== 'free'; $('#nn-new').hidden = mode !== 'free';
    if (mode === 'daily') {
      const d = store.daily;
      g = d && d.day === T.kday() ? d : null;
      if (!g) { g = fresh({n: 10, rows: Array(10).fill([]), cols: Array(10).fill([])}, {day: T.kday(), blank: true}); }
    } else {
      const f = store.free;
      g = f && f.n === store.size ? f : null;
      if (g && !g.sol) {   // 하트가 생기기 전에 풀던 판: 답을 풀어 두고 하트 규칙으로 이어서 (틀리게 칠한 칸은 비움)
        const a = logicSolve(g.rows, g.cols);
        if (a) { g.sol = a.join(''); Object.assign(g, {pen: PEN, life: LIVES, miss: 0, log: '', over: false}); g.v = g.v.map((x, i) => x === 1 && a[i] !== 1 ? 0 : x); persist(); }
      }
      if (!g) { const p = make(store.size || 8); g = store.free = fresh(p, {}); persist(); }
    }
    build(); cover();
    if (g.done) showDone(false);
  }
  async function begin() {
    if (g.over) {   // 판을 비우고 하트를 채움. 시간과 실수는 이어짐
      g.v = g.v.map(() => 0); g.life = LIVES; g.over = false; hist = [];
      if (mode === 'daily') g.log += 'R';
      persist(); render();
    }
    if (mode === 'daily' && (g.blank || !g.tok)) {
      $('#nn-start').disabled = true;
      try {
        const r = await fetch('/api/pz', {method: 'POST', body: JSON.stringify({g: 'nono'})});
        const d = r.ok ? await r.json() : null;
        if (!d || !d.rows) throw 0;
        if (g.blank || d.day !== g.day) { g = store.daily = fresh(d, {day: d.day, tok: d.tok}); build(); }
        else { g.tok = d.tok; store.daily = g; }
        persist();
      } catch (e) { toast(L('오늘의 판을 받지 못했습니다. 잠시 뒤 다시 눌러 주세요', "Couldn't load today's board. Please try again")); return; }
      finally { $('#nn-start').disabled = false; }
    }
    running = true; last = performance.now(); cover(); render();
    board.focus({preventScroll: true}); T.fitGame();
  }
  $('#nn-start').addEventListener('click', begin);

  // ---- 칠하기: 누른 칸에서 시작해 가로나 세로 한 줄로 끌면 같은 동작을 이어서 함 ----
  let stroke = null;
  const cellAt = (x, y) => {
    const a = cells[0].getBoundingClientRect(), z = cells[cells.length - 1].getBoundingClientRect(), n = g.n;
    const cw = (z.right - a.left) / n, ch = (z.bottom - a.top) / n;
    const c = Math.floor((x - a.left) / cw), r = Math.floor((y - a.top) / ch);
    return {r: Math.max(0, Math.min(n - 1, r)), c: Math.max(0, Math.min(n - 1, c)), inside: c >= 0 && c < n && r >= 0 && r < n};
  };
  // 동작: 칠하기 도구면 빈칸→칠함, 칠한 칸에서 시작하면 지우기. ✕ 도구면 빈칸→✕, ✕에서 시작하면 지우기
  function applyTo(i, act) {
    const v = stroke.before[i];
    if (act === 'fill') return v === 0 ? (life() ? (g.sol[i] === '1' ? 1 : 3) : 1) : v;
    if (act === 'x') return v === 0 ? 2 : v;
    if (act === 'unfill') return v === 1 ? 0 : v;
    return v === 2 ? 0 : v;
  }
  function paint(to) {
    const n = g.n, {r0, c0} = stroke;
    if (!stroke.axis && (to.r !== r0 || to.c !== c0)) stroke.axis = Math.abs(to.c - c0) >= Math.abs(to.r - r0) ? 'h' : 'v';
    const list = [r0 * n + c0];
    if (stroke.axis === 'h') { const d = Math.sign(to.c - c0); for (let c = c0 + d; d && c !== to.c + d; c += d) list.push(r0 * n + c); }
    if (stroke.axis === 'v') { const d = Math.sign(to.r - r0); for (let r = r0 + d; d && r !== to.r + d; r += d) list.push(r * n + c0); }
    g.v = stroke.before.slice();
    const done = [];
    for (const i of list) {
      g.v[i] = applyTo(i, stroke.act); done.push(i);
      if (g.v[i] === 3) break;   // 틀린 칸에서 멈추고 바로 확정
    }
    stroke.list = done; stroke.count = done.length;
    render();
    if (life() && done.some(i => g.v[i] === 3)) endStroke(null);
  }
  board.addEventListener('pointerdown', e => {
    if (!running || g.done || e.button > 2 || e.button === 1) return;
    const p = cellAt(e.clientX, e.clientY); if (!p.inside) return;
    e.preventDefault(); kbd = false;
    const i = p.r * g.n + p.c, useX = tool === 2 || e.button === 2, v = g.v[i];
    if (life() && v === 3) return;
    const act = useX ? (v === 2 ? 'unx' : 'x') : (v === 1 && !life() ? 'unfill' : 'fill');
    stroke = {id: e.pointerId, r0: p.r, c0: p.c, axis: null, act, before: g.v.slice(), count: 1};
    cur = i;
    try { board.setPointerCapture(e.pointerId); } catch (er) {}
    paint(p);
    if (navigator.vibrate && e.pointerType === 'touch') try { navigator.vibrate(5); } catch (er) {}
  });
  board.addEventListener('pointermove', e => {
    if (!stroke || e.pointerId !== stroke.id) return;
    if (e.pointerType === 'mouse' && !e.buttons) return endStroke(e);
    paint(cellAt(e.clientX, e.clientY));
  });
  function endStroke(e) {
    if (!stroke || (e && e.pointerId !== stroke.id)) return;
    const s = stroke; stroke = null;
    if (!g.v.some((x, i) => x !== s.before[i])) return;
    if (!life()) { hist.push(s.before); if (hist.length > 200) hist.shift(); render(); afterChange(s); return; }
    // 하트 판: 칠한 칸은 맞으면 고정되고(되돌리지 않음), ✕ 표시만 되돌릴 수 있음
    const ch = (s.list || []).filter(i => g.v[i] !== s.before[i]);
    if (s.act === 'x' || s.act === 'unx') { hist.push(ch.map(i => [i, s.before[i], g.v[i]])); if (hist.length > 200) hist.shift(); }
    else {
      if (mode === 'daily') g.log += ch.map(i => String(i).padStart(2, '0')).join('');
      const bad = ch.filter(i => g.v[i] === 3).length;
      if (bad) { g.miss += bad; g.life -= bad; ouch(ch.find(i => g.v[i] === 3)); }
    }
    render(); afterChange(s);
    if (g.life <= 0 && !g.done) { g.over = true; running = false; persist(); setTimeout(() => { cover(); render(); }, calm ? 0 : 450); }
  }
  function ouch(i) {
    live.textContent = L(`틀린 칸입니다. 남은 하트 ${Math.max(0, g.life)}개`, `Wrong cell. ${Math.max(0, g.life)} lives left`);
    if (navigator.vibrate) try { navigator.vibrate([30, 40, 30]); } catch (er) {}
    if (calm || !T.fxOn()) return;
    cells[i].animate([{background: 'var(--bad)'}, {background: 'var(--bad-weak)'}], {duration: 500, easing: 'ease-out'});
    board.animate([{transform: 'translateX(0)'}, {transform: 'translateX(-5px)'}, {transform: 'translateX(5px)'}, {transform: 'translateX(-3px)'}, {transform: 'translateX(0)'}], {duration: 280});
    const h = $('#nn-life').children[Math.max(0, g.life)]; if (h) h.animate([{transform: 'scale(1.5)'}, {transform: 'scale(1)'}], {duration: 350, easing: 'ease-out'});
  }
  board.addEventListener('pointerup', endStroke);
  board.addEventListener('pointercancel', e => { if (stroke && e.pointerId === stroke.id) { if (life()) endStroke(null); else { g.v = stroke.before; stroke = null; render(); } } });
  board.addEventListener('lostpointercapture', endStroke);
  board.addEventListener('contextmenu', e => e.preventDefault());

  // 줄이 맞으면 그 줄이 살짝 반짝이고, 모든 줄이 맞으면 완성
  function afterChange(s) {
    const n = g.n, touched = new Set();
    for (let i = 0; i < g.v.length; i++) if (g.v[i] !== s.before[i]) { touched.add('r' + Math.floor(i / n)); touched.add('c' + i % n); }
    const fx = !calm && T.fxOn();
    touched.forEach(k => {
      const isR = k[0] === 'r', x = +k.slice(1), vals = isR ? rowVals(x) : colVals(x), cl = isR ? g.rows[x] : g.cols[x];
      const was = clueOf(Array.from({length: n}, (_, j) => s.before[isR ? x * n + j : j * n + x])), wasDone = was.length === cl.length && was.every((y, k2) => y === cl[k2]);
      if (fx && !wasDone && lineDone(cl, vals) && vals.includes(1))
        for (let j = 0; j < n; j++) { const el = cells[isR ? x * n + j : j * n + x]; el.animate([{transform: 'scale(1)'}, {transform: 'scale(1.18)', offset: .4}, {transform: 'scale(1)'}], {duration: 380, delay: j * 25, easing: 'ease-out'}); }
    });
    if (life()) {
      for (let r = 0; r < n; r++) if (runsR[r].every(([a, l]) => g.v.slice(r * n + a, r * n + a + l).every(x => x === 1))) for (let c = 0; c < n; c++) if (g.v[r * n + c] === 0) g.v[r * n + c] = 2;
      for (let c = 0; c < n; c++) { let full = true; for (let r = 0; r < n; r++) if (g.sol[r * n + c] === '1' && g.v[r * n + c] !== 1) full = false; if (full) for (let r = 0; r < n; r++) if (g.v[r * n + c] === 0) g.v[r * n + c] = 2; }
      render();
    }
    const ok = life() ? [...g.sol].every((x, i) => x !== '1' || g.v[i] === 1)
      : g.rows.every((cl, r) => lineDone(cl, rowVals(r))) && g.cols.every((cl, c) => lineDone(cl, colVals(c)));
    persist();
    if (ok) win();
  }
  function undo() {
    if (!running || g.done) return; const b = hist.pop(); if (!b) return;
    if (life()) b.forEach(([i, was, now]) => { if (g.v[i] === now) g.v[i] = was; }); else g.v = b;
    render(); persist();
  }
  $('#nn-undo').addEventListener('click', undo);
  const toolSeg = T.seg($('#nn-tool'), v => { tool = +v; render(); live.textContent = tool === 1 ? L('칠하기', 'Fill') : L('빈칸 표시', 'Mark empty'); });
  toolSeg.set('1');

  // 키보드: 화살표로 옮기고 스페이스·Enter로 칠하기, X로 ✕ 표시, Ctrl+Z 되돌리기
  board.addEventListener('keydown', e => {
    if (!running || g.done) return;
    kbd = true;
    const n = g.n, d = {ArrowUp: -n, ArrowDown: n, ArrowLeft: -1, ArrowRight: 1}[e.key];
    if (d) { e.preventDefault(); const c = cur % n; if ((d === -1 && c === 0) || (d === 1 && c === n - 1) || cur + d < 0 || cur + d >= n * n) return; cur += d; render(); say(); return; }
    if (e.key === ' ' || e.key === 'Enter' || e.key === 'x' || e.key === 'X') {
      e.preventDefault();
      const v = g.v[cur], useX = e.key === 'x' || e.key === 'X' || tool === 2;
      if (life() && (v === 3 || (!useX && v === 1))) return;
      stroke = {id: -1, r0: Math.floor(cur / n), c0: cur % n, axis: null, act: useX ? (v === 2 ? 'unx' : 'x') : (v === 1 ? 'unfill' : 'fill'), before: g.v.slice()};
      paint({r: stroke.r0, c: stroke.c0}); endStroke(null); say(); return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key === 'z') { e.preventDefault(); undo(); }
  });
  board.addEventListener('focus', () => { if (board.matches(':focus-visible')) kbd = true; render(); });
  board.addEventListener('blur', () => render());
  function say() {
    const n = g.n, r = Math.floor(cur / n), c = cur % n, v = g.v[cur];
    live.textContent = L(`${r + 1}행 ${c + 1}열, ${v === 1 ? '칠함' : v === 3 ? '틀린 칸' : v === 2 ? '✕' : '빈칸'}. 가로 ${g.rows[r].join(' ')}, 세로 ${g.cols[c].join(' ')}`,
                         `Row ${r + 1}, column ${c + 1}, ${v === 1 ? 'filled' : v === 2 ? 'marked' : 'empty'}. Row clue ${g.rows[r].join(' ')}, column clue ${g.cols[c].join(' ')}`);
  }

  // ---- 완성 ----
  function win() {
    g.done = true; running = false;
    g.v = g.v.map(x => x === 1 ? 1 : 0);
    const key = mode === 'daily' ? 'daily' : g.n, b = store.best[key], isBest = mode === 'free' && (!b || total() < b);
    if (isBest) store.best[key] = Math.max(1, Math.round(total()));
    if (mode === 'daily') T.streak('nono', g.day);
    persist();
    board.classList.add('win'); render();
    if (!calm && T.fxOn()) setTimeout(() => T.confetti(), 200);
    if (mode === 'daily') { submit(); if (g.t >= MIN_T) ch.sign(Math.floor(total())); }
    showDone(isBest);
    setTimeout(() => $('#nn-out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}), 80);
  }
  function showDone(isBest) {
    $('#nn-k').textContent = mode === 'daily' ? L('오늘의 판 완성!', "Today's board solved!") : L(`${g.n}×${g.n} 완성!`, `${g.n}×${g.n} solved!`);
    $('#nn-big').textContent = fmt(total());
    const k = T.streakOf('nono');
    const pe = life() && g.miss ? L(`풀이 ${fmt(g.t)} + 실수 ${g.miss}번 ${g.miss * pen()}초`, `${fmt(g.t)} + ${g.miss} miss${g.miss > 1 ? 'es' : ''} (${g.miss * pen()}s)`) + ' · ' : '';
    $('#nn-sub').textContent = pe + (mode === 'daily' ? (k.n >= 2 ? T.streakText(k.n) : L('밤 12시(자정)에 새 판이 나옵니다', 'A new board comes at midnight (KST)'))
      : isBest ? L('이 크기 최고 기록!', 'Best time for this size!') : store.best[g.n] ? L(`최고 ${fmt(store.best[g.n])}`, `Best ${fmt(store.best[g.n])}`) : '');
    $('#nn-again').textContent = mode === 'daily' ? L('자유 플레이 하기', 'Play free mode') : L('새 판', 'New board');
    $('#nn-out').hidden = false;
  }
  $('#nn-again').addEventListener('click', async () => { if (mode === 'daily') setMode('free'); if (g.done) await newFree(); if (!running && !g.done) begin(); });   // 시작 단추를 또 누르지 않게 바로 시작
  async function newFree() {
    if (g && !g.done && g.v.some(x => x) && !await T.ask(L('지금 판을 버리고 새 판을 시작할까요?', 'Start a new board? This one will be lost.'), L('새 판', 'New board'), L('계속 풀기', 'Keep solving'))) return;
    const p = make(store.size || 8); g = store.free = fresh(p, {}); persist();
    running = false; hist = []; build(); cover(); $('#nn-out').hidden = true;
  }
  $('#nn-new').addEventListener('click', newFree);
  $('#nn-reset').addEventListener('click', async () => {
    if (!g || g.done || !g.v.some(x => x)) return toast(L('아직 칠한 칸이 없습니다', 'Nothing to clear yet'));
    if (!await T.ask(L('칠한 칸을 모두 지울까요? 시간은 이어서 흐릅니다.', 'Clear the board? The timer keeps running.'), L('모두 지우기', 'Clear'), L('취소', 'Cancel'))) return;
    hist.push(g.v.slice()); g.v = g.v.map(() => 0); render(); persist();
  });
  function setMode(m) {
    if (m === mode) return;
    mode = m; modeSeg.set(m);
    try { localStorage.setItem(MKEY, m); } catch (e) {}
    show();
  }
  const modeSeg = T.seg($('#nn-mode'), v => setMode(v));
  modeSeg.set(mode);
  store.size = SIZES.includes(store.size) ? store.size : 8;
  const sizeSeg = T.seg($('#nn-size'), async v => {
    const n = +v; if (n === store.size) return;
    if (g && !g.done && g.v.some(x => x) && !await T.ask(L(`${n}×${n} 판으로 바꿀까요? 지금 판은 사라집니다.`, `Switch to ${n}×${n}? This board will be lost.`), L('바꾸기', 'Switch'), L('계속 풀기', 'Keep solving'))) { sizeSeg.set(String(store.size)); return; }
    store.size = n; store.free = null; persist(); show();
  });
  sizeSeg.set(String(store.size));

  // 시간: 화면을 보고 있을 때만 흐름
  setInterval(() => {
    const now = performance.now(), dt = (now - last) / 1000; last = now;
    if (!g || g.done || !running || document.hidden || dt > 5) return;
    g.t += dt; timeEl.textContent = fmt(g.t);
    if ((tick = (tick + 1) % 10) === 0) persist();
  }, 1000);
  last = performance.now();
  addEventListener('pagehide', () => { if (stroke) endStroke(null); persist(); });

  // ---- 오늘의 판 랭킹 ----
  const rank = T.rankBoard('nn', {
    g: () => 'nono', fmt, streak: 'nono',
    title: d => L(`오늘의 판 랭킹${d ? ` (${d})` : ''}`, `Today's ranking${d ? ` (${d})` : ''}`),
    empty: () => L('아직 아무도 없습니다. 오늘의 판을 풀면 1위로 올라갑니다', "No times yet. Solve today's board to take #1"),
    onName: () => { const d = store.daily; if (d && d.done && d.pend) submit(); else rank.load(); }});
  async function submit() {
    const d = store.daily;
    if (!d || !d.done || !d.tok || d.ranked || d.day !== T.kday()) return;
    if (d.t < MIN_T) { toast(L('너무 빨리 끝나 랭킹에 넣지 않았습니다', 'Too fast to be ranked')); return; }
    const name = T.nick();
    if (!name) { d.pend = true; persist(); rank.openNick(); toast(L('닉네임을 정하면 오늘의 랭킹에 올라갑니다', "Set a name to join today's ranking")); return; }
    d.pend = false;
    try {
      const r = await fetch('/api/pz', {method: 'POST', body: JSON.stringify({g: 'nono', tok: d.tok, ans: d.v.map(x => x === 1 ? 1 : 0).join(''), t: Math.floor(d.t), log: d.sol ? d.log : undefined, name, d: T.dev()})});
      const res = await r.json().catch(() => ({}));
      if (r.ok && res.top) { d.ranked = true; persist(); rank.show(res); if (res.me) toast(L(`오늘의 랭킹 ${res.me.rank}위입니다`, `You're #${res.me.rank} today`)); }
      else if (res.old) toast(L('자정이 지나 어제 판은 랭킹에 넣지 않았습니다', "Past midnight, so yesterday's board was not ranked"));
      else if (r.status === 400 && res.e === 'name') { d.pend = true; persist(); rank.openNick(T.nameErr(res.why)); }
      else if (r.status === 400) toast(L('풀이 시간을 확인하지 못해 랭킹에 올리지 못했습니다', "We couldn't verify the time, so this was not ranked"));
      else throw 0;
    } catch (e) { d.pend = true; persist(); }
  }
  rank.load();
  show();
  if (store.daily && store.daily.done && store.daily.pend && T.nick()) submit();
  // 친구 도전장(오늘의 판만 서명) + 결과 이미지
  const ch = T.challenge({kind: () => 'nono', fmt, low: true, box: $('#nn-vs'),
    banner: v => L(`친구가 오늘의 네모 로직을 ${fmt(v)}에 풀었습니다. 이겨 보세요!`, `Your friend solved today's nonogram in ${fmt(v)}. Can you beat it?`),
    onRival: () => { if (mode !== 'daily' && !(g && g.t > 0 && !g.done)) setMode('daily'); }});
  $('#nn-share').addEventListener('click', () => {
    const daily = mode === 'daily';
    ch.share(daily ? L(`오늘의 네모 로직을 ${fmt(total())}에 풀었어요!`, `I solved today's nonogram in ${fmt(total())}!`) : L(`네모 로직 ${g.n}×${g.n}을 ${fmt(total())}에 풀었어요!`, `I solved a ${g.n}×${g.n} nonogram in ${fmt(total())}!`), daily ? Math.floor(total()) : -1);
  });
  $('#nn-card').addEventListener('click', () => {
    const daily = mode === 'daily', d = rank.get(), me = daily && d && d.me, st = daily ? T.streakText(T.streakOf('nono').n) : '';
    T.card({icon: 'nono', color: '#6D28D9', file: 'nonogram', title: daily ? L('오늘의 네모 로직', "Today's nonogram") : L(`네모 로직 ${g.n}×${g.n}`, `Nonogram ${g.n}×${g.n}`),
      when: (k => L(`${+k.slice(4, 6)}월 ${+k.slice(6)}일`, `${k.slice(0, 4)}-${k.slice(4, 6)}-${k.slice(6)}`))(T.kday()), big: fmt(total()),
      sub: [me ? L(`오늘의 랭킹 ${me.rank}위`, `#${me.rank} today`) : '', st].filter(Boolean).join(' · '),
      line: L(`${g.n}×${g.n} 판 완성`, `${g.n}×${g.n} solved`), text: L(`네모 로직을 ${fmt(total())}에 풀었어요!`, `I solved a nonogram in ${fmt(total())}!`)});
  });
})();
