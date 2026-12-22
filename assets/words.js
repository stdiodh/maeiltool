// 단어 찾기: 글자판에 숨은 주제 낱말을 끌어서 찾음 (가로·세로·대각선, 거꾸로 끌어도 됨).
// 오늘의 판은 서버(puzzles.py)가 주제와 판을 내려 주고 모두 같은 판으로 시간을 겨룸. 자유 플레이는 여기서 같은 방식으로 만듦
(function(){
  const {$, $$, L, toast} = T;
  const en = document.documentElement.lang === 'en', lang = en ? 'en' : 'ko', G = 'words-' + lang;
  const KEY = 'maeiltool.words.' + lang, MKEY = 'maeiltool.words.mode', MIN_T = 20;
  const SIZES = en ? {8: 6, 10: 8, 12: 12} : {6: 5, 8: 8, 10: 12};   // 판 크기: 낱말 수
  const THEMES = JSON.parse($('#ws-data').textContent);
  const boardEl = $('#ws'), wrap = $('#ws-wrap'), live = $('#ws-live'), timeEl = $('#ws-time');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const COLORS = ['#FDE047', '#93C5FD', '#86EFAC', '#F9A8D4', '#FDBA74', '#C4B5FD', '#67E8F9', '#FCA5A5', '#BEF264', '#FDA4AF', '#A5B4FC', '#5EEAD4'];
  let store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) {}
  store.best = store.best || {};
  let mode = 'daily', g = null, running = false, last = 0, tick = 0, anchor = -1;
  try { mode = localStorage.getItem(MKEY) === 'free' ? 'free' : 'daily'; } catch (e) {}
  if (/[?&]m=daily\b/.test(location.search)) mode = 'daily';
  const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };

  // ---- 판 만들기 (자유 플레이, puzzles.py ws_make와 같은 방식) ----
  const DIRS = [[0, 1], [1, 0], [1, 1], [-1, 1]], ALL = DIRS.concat(DIRS.map(([a, b]) => [-a, -b]));
  const chars = w => [...w];
  function findAll(grid, w) {
    const n = grid.length, s = chars(w), out = new Set();
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) for (const [dr, dc] of ALL) {
      const cells = s.map((_, k) => [r + dr * k, c + dc * k]);
      if (cells.every(([a, b]) => a >= 0 && a < n && b >= 0 && b < n) && cells.every(([a, b], k) => grid[a][b] === s[k])) out.add(cells.map(([a, b]) => a * n + b).sort((x, y) => x - y).join(','));
    }
    return out.size;
  }
  function make(n, k) {
    const names = Object.keys(THEMES), fill = Object.values(THEMES).flat().flatMap(chars);
    const rng = T.rng(crypto.getRandomValues(new Uint32Array(1))[0]);
    for (let t = 0; t < 300; t++) {
      const name = names[Math.floor(rng() * names.length)], pool = THEMES[name].slice();
      for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
      const words = [];
      for (const w of pool) { if (chars(w).length <= n && !words.some(x => x.includes(w) || w.includes(x))) words.push(w); if (words.length === k) break; }
      if (words.length < k) continue;
      const grid = Array.from({length: n}, () => Array(n).fill(''));
      let ok = true;
      for (const w of words.slice().sort((a, b) => chars(b).length - chars(a).length)) {
        const s = chars(w); let placed = false;
        for (let q = 0; q < 300 && !placed; q++) {
          const [dr, dc] = DIRS[Math.floor(rng() * 4)], r = Math.floor(rng() * n), c = Math.floor(rng() * n);
          const cells = s.map((_, i) => [r + dr * i, c + dc * i]);
          if (cells.every(([a, b], i) => a >= 0 && a < n && b >= 0 && b < n && (grid[a][b] === '' || grid[a][b] === s[i]))) { cells.forEach(([a, b], i) => grid[a][b] = s[i]); placed = true; }
        }
        if (!placed) { ok = false; break; }
      }
      if (!ok) continue;
      grid.forEach(row => row.forEach((x, b) => { if (!x) row[b] = fill[Math.floor(rng() * fill.length)]; }));
      if (words.every(w => findAll(grid, w) === 1)) return {theme: name, n, grid, words};
    }
    return null;
  }

  // ---- 판 그리기 ----
  const SVG = 'http://www.w3.org/2000/svg';
  let cells = [], svg = null, selLine = null, chips = [];
  function build() {
    const n = g.n;
    boardEl.style.setProperty('--n', n);
    boardEl.className = 'ws' + (en ? ' en' : '') + (n >= 10 ? ' big' : '');
    cells = [];
    g.grid.forEach((row, r) => chars(Array.isArray(row) ? row.join('') : row).forEach((ch, c) => { const s = document.createElement('span'); s.textContent = ch; s.dataset.i = r * n + c; cells.push(s); }));
    svg = document.createElementNS(SVG, 'svg'); svg.setAttribute('viewBox', `0 0 ${n} ${n}`); svg.setAttribute('class', 'ws-svg'); svg.setAttribute('aria-hidden', 'true');
    selLine = document.createElementNS(SVG, 'line'); selLine.setAttribute('class', 'ws-sel');
    svg.append(selLine);
    boardEl.replaceChildren(svg, ...cells);
    $('#ws-theme').textContent = g.blank ? L('오늘의 주제는 시작하면 나옵니다', "Today's theme appears when you start") : (mode === 'daily' ? L(`오늘의 주제: ${g.theme}`, `Today's theme: ${g.theme}`) : L(`주제: ${g.theme}`, `Theme: ${g.theme}`));
    chips = g.words.map(w => { const b = document.createElement('li'); b.textContent = w; return b; });
    $('#ws-words').replaceChildren(...chips);
    $('#ws-words').hidden = !!g.blank;
    render();
  }
  const ch = (r, c) => { const row = g.grid[r]; return Array.isArray(row) ? row[c] : chars(row)[c]; };
  function lineCells(a) { const [r1, c1, r2, c2] = a, L2 = Math.max(Math.abs(r2 - r1), Math.abs(c2 - c1)) + 1, sr = Math.sign(r2 - r1), sc = Math.sign(c2 - c1); return Array.from({length: L2}, (_, k) => [r1 + sr * k, c1 + sc * k]); }
  function capsule(a, color, cls) {
    const ln = document.createElementNS(SVG, 'line');
    ln.setAttribute('x1', a[1] + .5); ln.setAttribute('y1', a[0] + .5); ln.setAttribute('x2', a[3] + .5); ln.setAttribute('y2', a[2] + .5);
    ln.setAttribute('class', cls || 'ws-got'); ln.style.stroke = color;
    return ln;
  }
  function render() {
    if (!g) return;
    $$('.ws-got', svg).forEach(x => x.remove());
    const got = g.found || {};
    g.words.forEach((w, k) => { if (got[k]) svg.insertBefore(capsule(got[k], COLORS[k % COLORS.length]), selLine); });
    chips.forEach((b, k) => { b.classList.toggle('got', !!got[k]); b.style.setProperty('--wc', COLORS[k % COLORS.length]); });
    const nGot = Object.keys(got).length;
    $('#ws-count').textContent = `${nGot} / ${g.words.length}`;
    timeEl.textContent = fmt(g.t);
    cells.forEach((s, i) => s.classList.toggle('anc', i === anchor));
    const B = n => store.best[n] ? fmt(store.best[n]) : '-';
    T.rec([[L('오늘의 판 내 기록', "Today's board"), store.daily && store.daily.day === T.kday() && store.daily.done ? fmt(store.daily.t) : '-'],
           ...Object.keys(SIZES).map(n => [L(`${n}×${n} 최고 기록`, `${n}×${n} best`), B(n)]),
           [L('연속 참여', 'Streak'), (k => k.n ? L(`${k.n}일 (최고 ${k.best}일)`, `${k.n} day${k.n > 1 ? 's' : ''} (best ${k.best})`) : '-')(T.streakOf(G))]]);
  }
  function cover() {
    const wait = !running && !(g && g.done);
    $('#ws-cover').hidden = !wait; wrap.classList.toggle('wait', wait);
    $('#ws-start').textContent = g && g.t > 0 ? L('이어서 찾기', 'Continue') : mode === 'daily' ? L('오늘의 판 시작', "Start today's board") : L('시작하기', 'Start');
    $('#ws-cover-p').textContent = g && g.t > 0 ? L(`지금까지 ${fmt(g.t)} 걸렸습니다`, `${fmt(g.t)} so far`)
      : mode === 'daily' ? L('모두 같은 판으로 시간을 겨룹니다. 누르면 주제와 판이 나옵니다', 'Everyone gets the same board. The theme and board appear when you press it')
      : L('누르면 시간이 흐르기 시작합니다', 'The timer starts when you press Start');
  }
  function fresh(p, extra) { return Object.assign({n: p.n, grid: p.grid, words: p.words, theme: p.theme, found: {}, t: 0, done: false}, extra); }
  function show() {
    running = false; anchor = -1;
    $('#ws-out').hidden = true; $('#ws-size-field').hidden = mode !== 'free'; $('#ws-new').hidden = mode !== 'free'; $('#ws-type').hidden = mode !== 'free';
    if (mode === 'daily') {
      const d = store.daily;
      g = d && d.day === T.kday() ? d : null;
      if (!g) { const n = en ? 10 : 8, blank = Array.from({length: n}, () => Array(n).fill(' ')); g = fresh({n, grid: blank, words: [], theme: ''}, {day: T.kday(), blank: true}); }
    } else {
      if (!store.free || store.free.n !== store.size) { store.free = fresh(make(store.size, SIZES[store.size]), {}); persist(); }
      g = store.free;
    }
    build(); cover();
    if (g.done) showDone(false);
  }
  async function begin() {
    if (mode === 'daily' && (g.blank || !g.tok)) {
      $('#ws-start').disabled = true;
      try {
        const r = await fetch('/api/pz', {method: 'POST', body: JSON.stringify({g: G})});
        const d = r.ok ? await r.json() : null;
        if (!d || !d.grid) throw 0;
        if (g.blank || d.day !== g.day) { g = store.daily = fresh(d, {day: d.day, tok: d.tok}); build(); }
        else { g.tok = d.tok; store.daily = g; }
        persist();
      } catch (e) { toast(L('오늘의 판을 받지 못했습니다. 잠시 뒤 다시 눌러 주세요', "Couldn't load today's board. Please try again")); return; }
      finally { $('#ws-start').disabled = false; }
    }
    running = true; last = performance.now(); cover(); render();
    T.fitGame();
  }
  $('#ws-start').addEventListener('click', begin);

  // ---- 고르기: 누른 칸에서 끌면 가장 가까운 여덟 방향으로 곧게 이어짐. 두 칸을 차례로 눌러도 됨 ----
  const at = (x, y) => {
    const a = cells[0].getBoundingClientRect(), z = cells[cells.length - 1].getBoundingClientRect(), n = g.n;
    const cw = (z.right - a.left) / n, chh = (z.bottom - a.top) / n;
    return [Math.max(0, Math.min(n - 1, Math.floor((y - a.top) / chh))), Math.max(0, Math.min(n - 1, Math.floor((x - a.left) / cw)))];
  };
  function snap(r1, c1, r2, c2) {
    const n = g.n, dr = r2 - r1, dc = c2 - c1;
    if (!dr && !dc) return [r1, c1, r1, c1];
    const ang = Math.round(Math.atan2(dr, dc) / (Math.PI / 4)), sr = Math.round(Math.sin(ang * Math.PI / 4)), sc = Math.round(Math.cos(ang * Math.PI / 4));
    let k = sr && sc ? Math.round((Math.abs(dr) + Math.abs(dc)) / 2) : Math.abs(sr ? dr : dc);
    while (k > 0 && (r1 + sr * k < 0 || r1 + sr * k >= n || c1 + sc * k < 0 || c1 + sc * k >= n)) k--;
    return [r1, c1, r1 + sr * k, c1 + sc * k];
  }
  let drag = null;
  function showSel(a) {
    if (!a) { selLine.style.display = 'none'; cells.forEach(s => s.classList.remove('sel')); return; }
    selLine.style.display = ''; selLine.setAttribute('x1', a[1] + .5); selLine.setAttribute('y1', a[0] + .5); selLine.setAttribute('x2', a[3] + .5); selLine.setAttribute('y2', a[2] + .5);
    const on = new Set(lineCells(a).map(([r, c]) => r * g.n + c));
    cells.forEach((s, i) => s.classList.toggle('sel', on.has(i)));
  }
  boardEl.addEventListener('pointerdown', e => {
    if (!running || g.done || e.button > 0) return;
    e.preventDefault();
    const [r, c] = at(e.clientX, e.clientY);
    drag = {id: e.pointerId, r, c, a: [r, c, r, c], moved: false};
    try { boardEl.setPointerCapture(e.pointerId); } catch (er) {}
    showSel(drag.a);
  });
  boardEl.addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    if (e.pointerType === 'mouse' && !e.buttons) return finish(e);
    const [r, c] = at(e.clientX, e.clientY);
    drag.a = snap(drag.r, drag.c, r, c);
    if (drag.a[2] !== drag.r || drag.a[3] !== drag.c) drag.moved = true;
    showSel(drag.a);
  });
  function finish(e) {
    if (!drag || (e && e.pointerId !== drag.id)) return;
    const d = drag; drag = null;
    if (!d.moved) {   // 그냥 누름: 첫 칸을 기억해 두고, 다음에 누른 칸까지 곧은 줄이면 그 줄로 확인
      const i = d.r * g.n + d.c;
      if (anchor < 0 || anchor === i) { anchor = anchor === i ? -1 : i; showSel(null); render(); return; }
      const ar = Math.floor(anchor / g.n), ac = anchor % g.n, dr = d.r - ar, dc = d.c - ac;
      if (dr && dc && Math.abs(dr) !== Math.abs(dc)) { anchor = i; showSel(null); render(); return; }
      d.a = [ar, ac, d.r, d.c];
    }
    anchor = -1;
    check(d.a);
  }
  boardEl.addEventListener('pointerup', finish);
  boardEl.addEventListener('pointercancel', e => { if (drag && e.pointerId === drag.id) { drag = null; showSel(null); } });
  boardEl.addEventListener('lostpointercapture', finish);
  boardEl.addEventListener('contextmenu', e => e.preventDefault());
  addEventListener('blur', () => { drag = null; showSel(null); });

  function check(a) {
    const word = lineCells(a).map(([r, c]) => ch(r, c)).join(''), rev = [...word].reverse().join('');
    const k = g.words.findIndex((w, j) => !g.found[j] && (w === word || w === rev));
    if (k < 0) {
      if (word.length > 1 && !calm) { const ln = capsule(a, '', 'ws-miss'); svg.insertBefore(ln, selLine); setTimeout(() => ln.remove(), 350); }
      showSel(null); render(); return;
    }
    g.found[k] = a; showSel(null); render(); persist();
    live.textContent = L(`${g.words[k]}을(를) 찾았습니다. ${Object.keys(g.found).length} / ${g.words.length}`, `Found ${g.words[k]}. ${Object.keys(g.found).length} / ${g.words.length}`);
    if (!calm && T.fxOn()) lineCells(a).forEach(([r, c], j) => cells[r * g.n + c].animate([{transform: 'scale(1)'}, {transform: 'scale(1.25)', offset: .45}, {transform: 'scale(1)'}], {duration: 360, delay: j * 40, easing: 'ease-out'}));
    if (navigator.vibrate && !calm) try { navigator.vibrate(8); } catch (e) {}
    if (Object.keys(g.found).length === g.words.length) win();
  }
  // 자유 플레이 키보드 도움: 낱말을 적으면 판에서 그 자리를 표시 (화면을 끌기 어려운 분을 위해. 오늘의 판은 랭킹이 있어 끌어서만 찾음)
  $('#ws-type').addEventListener('submit', e => {
    e.preventDefault();
    const inp = $('#ws-type-in'), w = inp.value.trim().toUpperCase().replace(/\s+/g, '');
    if (!running || g.done || !w || mode !== 'free') return;
    const k = g.words.findIndex((x, j) => !g.found[j] && x.toUpperCase() === w);
    if (k < 0) { live.textContent = L('목록에 없거나 이미 찾은 낱말입니다', 'Not in the list or already found'); inp.select(); return; }
    // 판에서 그 낱말 자리를 찾아 표시 (끌어서 찾은 것과 같음)
    const n = g.n, s = chars(g.words[k]);
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) for (const [dr, dc] of ALL) {
      const cs = s.map((_, q) => [r + dr * q, c + dc * q]);
      if (cs.every(([x, y]) => x >= 0 && x < n && y >= 0 && y < n) && cs.every(([x, y], q) => ch(x, y) === s[q])) { inp.value = ''; return check([r, c, r + dr * (s.length - 1), c + dc * (s.length - 1)]); }
    }
  });

  // ---- 완성 ----
  function win() {
    g.done = true; running = false;
    let isBest = false;
    if (mode === 'free') { const b = store.best[g.n], t = Math.max(1, Math.round(g.t)); isBest = !b || t < b; if (isBest) store.best[g.n] = t; }
    else T.streak(G, g.day);
    persist(); render();
    if (!calm && T.fxOn()) setTimeout(() => T.confetti(), 250);
    showDone(isBest);
    if (mode === 'daily') { submit(); if (g.t >= MIN_T) chl.sign(Math.floor(g.t)); }
  }
  function showDone(isBest) {
    const daily = mode === 'daily';
    $('#ws-k').textContent = daily ? L('오늘의 낱말을 다 찾았습니다!', "You found all of today's words!") : L(`${g.n}×${g.n} 완성!`, `${g.n}×${g.n} done!`);
    $('#ws-big').textContent = fmt(g.t);
    const k = T.streakOf(G);
    $('#ws-sub').textContent = daily ? (k.n >= 2 ? T.streakText(k.n) : L('밤 12시(자정)에 새 주제가 나옵니다', 'A new theme comes at midnight (KST)'))
      : isBest ? L('이 크기 최고 기록!', 'Best for this size!') : store.best[g.n] ? L(`최고 ${fmt(store.best[g.n])}`, `Best ${fmt(store.best[g.n])}`) : '';
    $('#ws-again').textContent = daily ? L('자유 플레이 하기', 'Play free mode') : L('새 판', 'New board');
    $('#ws-out').hidden = false;
    setTimeout(() => $('#ws-out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}), 60);
  }
  async function newFree() {
    if (g && !g.done && Object.keys(g.found).length && !await T.ask(L('지금 판을 그만두고 새 판을 할까요?', 'Start a new board? This one will be lost.'), L('새 판', 'New board'), L('계속 찾기', 'Keep going'))) return;
    store.free = fresh(make(store.size, SIZES[store.size]), {}); persist(); show();
  }
  $('#ws-again').addEventListener('click', async () => { if (mode === 'daily') setMode('free'); if (g.done) await newFree(); if (!running && !g.done) begin(); });   // 시작 단추를 또 누르지 않게 바로 시작
  $('#ws-new').addEventListener('click', newFree);
  function setMode(m) {
    if (m === mode) return;
    mode = m; modeSeg.set(m);
    try { localStorage.setItem(MKEY, m); } catch (e) {}
    show();
  }
  const modeSeg = T.seg($('#ws-mode'), v => setMode(v));
  modeSeg.set(mode);
  store.size = SIZES[store.size] ? +store.size : +Object.keys(SIZES)[1];
  const sizeSeg = T.seg($('#ws-size'), async v => {
    const n = +v; if (n === store.size) return;
    if (g && !g.done && Object.keys(g.found).length && !await T.ask(L(`${n}×${n} 판으로 바꿀까요? 지금 판은 사라집니다.`, `Switch to ${n}×${n}? This board will be lost.`), L('바꾸기', 'Switch'), L('계속 찾기', 'Keep going'))) { sizeSeg.set(String(store.size)); return; }
    store.size = n; store.free = null; persist(); show();
  });
  sizeSeg.set(String(store.size));

  setInterval(() => {
    const now = performance.now(), dt = (now - last) / 1000; last = now;
    if (!g || g.done || !running || document.hidden || dt > 5) return;
    g.t += dt; timeEl.textContent = fmt(g.t);
    if (++tick % 10 === 0) persist();
  }, 1000);
  last = performance.now();
  addEventListener('pagehide', () => persist());

  // ---- 오늘의 판 랭킹 ----
  const rank = T.rankBoard('ws', {
    g: () => G, fmt, streak: G,
    title: d => L(`오늘의 판 랭킹${d ? ` (${d})` : ''}`, `Today's ranking${d ? ` (${d})` : ''}`),
    empty: () => L('아직 아무도 없습니다. 오늘의 낱말을 다 찾으면 1위로 올라갑니다', "No times yet. Find all of today's words to take #1"),
    onName: () => { const d = store.daily; if (d && d.done && d.pend) submit(); else rank.load(); }});
  async function submit() {
    const d = store.daily;
    if (!d || !d.done || !d.tok || d.ranked || d.day !== T.kday()) return;
    if (d.t < MIN_T) { toast(L('너무 빨리 끝나 랭킹에 넣지 않았습니다', 'Too fast to be ranked')); return; }
    const name = T.nick();
    if (!name) { d.pend = true; persist(); rank.openNick(); toast(L('닉네임을 정하면 오늘의 랭킹에 올라갑니다', "Set a name to join today's ranking")); return; }
    d.pend = false;
    try {
      const r = await fetch('/api/pz', {method: 'POST', body: JSON.stringify({g: G, tok: d.tok, ans: d.words.map((_, k) => d.found[k]), t: Math.floor(d.t), name, d: T.dev()})});
      const res = await r.json().catch(() => ({}));
      if (r.ok && res.top) { d.ranked = true; persist(); rank.show(res); if (res.me) toast(L(`오늘의 랭킹 ${res.me.rank}위입니다`, `You're #${res.me.rank} today`)); }
      else if (res.old) toast(L('자정이 지나 어제 판은 랭킹에 넣지 않았습니다', "Past midnight, so yesterday's board was not ranked"));
      else if (r.status === 400 && res.e === 'name') { d.pend = true; persist(); rank.openNick(T.nameErr(res.why)); }
      else if (r.status === 400) toast(L('기록을 확인하지 못해 랭킹에 올리지 못했습니다', "We couldn't verify this, so it was not ranked"));
      else throw 0;
    } catch (e) { d.pend = true; persist(); }
  }
  const chl = T.challenge({kind: () => G, fmt, low: true, box: $('#ws-vs'),
    banner: v => L(`친구가 오늘의 단어 찾기를 ${fmt(v)}에 끝냈습니다. 이겨 보세요!`, `Your friend finished today's word search in ${fmt(v)}. Can you beat it?`),
    onRival: () => { if (mode !== 'daily' && !(g && g.t > 0 && !g.done)) setMode('daily'); }});
  rank.load();
  show();
  if (store.daily && store.daily.done && store.daily.pend && T.nick()) submit();
  $('#ws-share').addEventListener('click', () => {
    const daily = mode === 'daily';
    chl.share(daily ? L(`오늘의 단어 찾기(${g.theme})를 ${fmt(g.t)}에 끝냈어요!`, `I finished today's word search (${g.theme}) in ${fmt(g.t)}!`) : L(`단어 찾기 ${g.n}×${g.n}을 ${fmt(g.t)}에 끝냈어요!`, `I finished a ${g.n}×${g.n} word search in ${fmt(g.t)}!`), daily ? Math.floor(g.t) : -1);
  });
  $('#ws-card').addEventListener('click', () => {
    const daily = mode === 'daily', d = rank.get(), me = daily && d && d.me, st = daily ? T.streakText(T.streakOf(G).n) : '';
    T.card({icon: 'words', color: '#0369A1', file: 'word-search', title: (daily ? L('오늘의 단어 찾기', "Today's word search") : L('단어 찾기', 'Word search')) + ' · ' + g.theme,
      when: (k => L(`${+k.slice(4, 6)}월 ${+k.slice(6)}일`, `${k.slice(0, 4)}-${k.slice(4, 6)}-${k.slice(6)}`))(T.kday()), big: fmt(g.t),
      sub: [me ? L(`오늘의 랭킹 ${me.rank}위`, `#${me.rank} today`) : '', st].filter(Boolean).join(' · '),
      line: L(`낱말 ${g.words.length}개 찾음`, `${g.words.length} words found`), text: L(`단어 찾기를 ${fmt(g.t)}에 끝냈어요!`, `I finished a word search in ${fmt(g.t)}!`)});
  });
})();
