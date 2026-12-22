// 오늘의 스도쿠: 날짜와 난이도로 같은 퍼즐 (누구나 같은 판), 연습 퍼즐도 무제한. 진행은 기기에 저장
(function(){
  const {$, $$, L, toast} = T;
  const en = document.documentElement.lang === 'en';
  const KEY = 'maeiltool.sudoku' + (en ? '.en' : '');
  const CLUES = {easy: 38, normal: 31, hard: 26};
  const gridEl = $('#sd'), padEl = $('#sd-pad'), live = $('#sd-live'), timeEl = $('#sd-time');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) {}
  store.games = store.games || {}; store.best = store.best || {};
  let ch = null, diff = store.diff || 'easy', g = null, sel = 40, memo = false, hist = [], tick = 0, last = 0, running = false;
  // 시작하기를 눌러야 시간이 흐름. 이어서 풀 판이면 '이어서 풀기'
  const coverEl = $('#sd-cover');
  function cover() {
    const show = !running && !g.done;
    coverEl.hidden = !show; gridEl.parentElement.classList.toggle('wait', show);
    $('#sd-start').textContent = g.t > 0 ? L('이어서 풀기', 'Continue') : L('시작하기', 'Start');
    $('#sd-cover-p').textContent = (g.t > 0 ? L(`지금까지 ${fmt(g.t)} 풀었습니다`, `${fmt(g.t)} so far`) : L('누르면 시간이 흐르기 시작합니다', 'The timer starts when you press Start'))
      + (strict() ? L('. 랭킹 판이라 틀린 칸 표시와 힌트 없이 풉니다', '. Ranked puzzle: no mistake marks or hints') : '');
  }
  const changed = () => g && !g.done && g.v.some((x, i) => x !== g.q[i]);
  // 2026-12-06 오늘의 퍼즐부터 랭킹 판은 틀린 칸 표시·힌트 없이 풂 (찍어서 맞히는 길을 막아 시간으로만 공정하게 겨룸). 연습 퍼즐은 그대로
  const STRICT_FROM = '20261206';
  const strict = () => g && !g.key.startsWith('p-') && g.key.slice(0, 8) >= STRICT_FROM;

  const prng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const hash = s => { let h = 2166136261; for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return h >>> 0; };
  const today = () => { const d = new Date(Date.now() + 9 * 3600e3); return d.toISOString().slice(0, 10).replace(/-/g, ''); };   // 한국 시간 기준 날짜
  const peers = (() => { const P = []; for (let i = 0; i < 81; i++) { const r = i / 9 | 0, c = i % 9, s = new Set(); for (let k = 0; k < 9; k++) { s.add(r * 9 + k); s.add(k * 9 + c); } const br = r - r % 3, bc = c - c % 3; for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) s.add((br + a) * 9 + bc + b); s.delete(i); P.push([...s]); } return P; })();
  const ok = (a, i, v) => peers[i].every(j => a[j] !== v);

  // 퍼즐 만들기: 꽉 찬 답을 만든 뒤, 답이 하나로 남는 동안 칸을 비움
  function solveCount(a, limit) {
    let n = 0;
    const rec = () => {
      let best = -1, opts = null;
      for (let i = 0; i < 81; i++) if (!a[i]) { const o = []; for (let v = 1; v <= 9; v++) if (ok(a, i, v)) o.push(v); if (!o.length) return; if (!opts || o.length < opts.length) { best = i; opts = o; if (o.length === 1) break; } }
      if (best < 0) { n++; return; }
      for (const v of opts) { a[best] = v; rec(); a[best] = 0; if (n >= limit) return; }
    };
    rec(); return n;
  }
  function generate(seed, clues) {
    const r = prng(seed), a = new Array(81).fill(0);
    const fill = i => {
      if (i === 81) return true;
      const vs = [1, 2, 3, 4, 5, 6, 7, 8, 9]; for (let k = 8; k > 0; k--) { const j = Math.floor(r() * (k + 1)); [vs[k], vs[j]] = [vs[j], vs[k]]; }
      for (const v of vs) if (ok(a, i, v)) { a[i] = v; if (fill(i + 1)) return true; a[i] = 0; }
      return false;
    };
    fill(0);
    const sol = a.slice(), order = [...Array(81).keys()];
    for (let k = 80; k > 0; k--) { const j = Math.floor(r() * (k + 1)); [order[k], order[j]] = [order[j], order[k]]; }
    let left = 81;
    for (const i of order) {
      if (left <= clues) break;
      const v = a[i]; a[i] = 0;
      if (solveCount(a.slice(), 2) !== 1) a[i] = v; else left--;
    }
    return {q: a, sol};
  }

  function load(key, seed) {
    const saved = store.games[key];
    if (saved && saved.q && saved.v) { g = saved; }
    else {
      const {q, sol} = generate(seed, CLUES[diff]);
      g = {key, diff, q, sol, v: q.slice(), n: new Array(81).fill(0), t: 0, done: false, miss: 0, hints: 3};
    }
    hist = []; sel = g.q.findIndex(x => !x); if (sel < 0) sel = 0;
    running = false; cover();
    $('#sd-out').hidden = !g.done;
    if (g.done) showDone(false);
    render(); persist();
  }
  function persist() {
    store.diff = diff; store.games[g.key] = g;
    // 오래된 판은 정리 (오늘 판 + 최근 연습 몇 개만)
    const keys = Object.keys(store.games);
    if (keys.length > 12) keys.filter(k => !k.startsWith(today())).slice(0, keys.length - 12).forEach(k => { if (k !== g.key) delete store.games[k]; });
    try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {}
  }
  const dailyKey = d => today() + '-' + d;
  function startDaily() { load(dailyKey(diff), hash(today() + diff + 'maeiltool')); rank.load(); $('#sd-kind').textContent = L(`오늘의 스도쿠 · ${({easy: '쉬움', normal: '보통', hard: '어려움'})[diff]}`, `Daily sudoku · ${diff}`); }
  function startPractice() { const s = crypto.getRandomValues(new Uint32Array(1))[0]; load('p-' + diff + '-' + s, s); $('#sd-kind').textContent = L('연습 퍼즐', 'Practice puzzle'); }

  // ---- 그리기 ----
  const cells = Array.from({length: 81}, (_, i) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.i = i; b.tabIndex = -1; return b; });
  gridEl.replaceChildren(...cells);
  const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  function render() {
    const D = {easy: L('쉬움', 'Easy'), normal: L('보통', 'Medium'), hard: L('어려움', 'Hard')};
    T.rec([...Object.keys(D).map(k => [L(`${D[k]} 최고 기록`, `${D[k]} best`), store.best[k] ? fmt(store.best[k]) : '-']), [L('연속 참여', 'Streak'), (k => k.n ? L(`${k.n}일 (최고 ${k.best}일)`, `${k.n} days (best ${k.best})`) : '-')(T.streakOf('sudoku'))], [L('오늘의 퍼즐', "Today's puzzles"), L(`${Object.keys(D).filter(k => (store.games[dailyKey(k)] || {}).done).length} / 3 완료`, `${Object.keys(D).filter(k => (store.games[dailyKey(k)] || {}).done).length} / 3 solved`)]]);
    const sv = g.v[sel], sr = sel / 9 | 0, sc = sel % 9, sb = (sr - sr % 3) * 9 + sc - sc % 3;
    cells.forEach((b, i) => {
      const r = i / 9 | 0, c = i % 9, v = g.v[i], given = !!g.q[i];
      const same = sv && v === sv, rel = r === sr || c === sc || ((r - r % 3) * 9 + c - c % 3) === sb;
      const wrong = v && !given && v !== g.sol[i] && !strict();
      b.className = (given ? 'g' : '') + (i === sel ? ' sel' : same ? ' same' : rel ? ' rel' : '') + (wrong ? ' bad' : '') + '';
      b.tabIndex = i === sel ? 0 : -1;
      if (v) { b.textContent = v; }
      else if (g.n[i]) { b.replaceChildren(...[1, 2, 3, 4, 5, 6, 7, 8, 9].map(k => { const s = document.createElement('i'); s.textContent = g.n[i] & (1 << k) ? k : ''; return s; })); b.classList.add('memo'); }
      else b.textContent = '';
      b.setAttribute('aria-label', L(`${r + 1}행 ${c + 1}열, `, `Row ${r + 1} column ${c + 1}, `) + (v ? v + (given ? L(' (처음 숫자)', ' (given)') : wrong ? L(' (틀림)', ' (wrong)') : '') : L('빈칸', 'empty')));
    });
    // 숫자 버튼에 남은 개수
    $$('button[data-n]', padEl).forEach(b => { const n = +b.dataset.n, used = g.v.filter((x, i) => x === n && (strict() || x === g.sol[i])).length; b.querySelector('small').textContent = 9 - used || ''; b.disabled = used >= 9 || g.done; });
    $('#sd-memo').setAttribute('aria-pressed', memo); $('#sd-memo').classList.toggle('on', memo);
    $('#sd-hint').textContent = strict() ? L('힌트 없음', 'No hints') : L(`힌트 ${g.hints}`, `Hint ${g.hints}`); $('#sd-hint').disabled = !g.hints || g.done || strict();
    $('#sd-undo').disabled = !hist.length || g.done; $('#sd-erase').disabled = g.done;
    $('#sd-miss').textContent = strict() ? '–' : g.miss; timeEl.textContent = fmt(g.t);
    $$('#sd-diff button').forEach(b => b.classList.toggle('done', !!(store.games[dailyKey(b.dataset.v)] || {}).done));
  }

  // ---- 입력 ----
  function put(n) {
    if (!running || g.done || g.q[sel]) return;
    if (memo && n && g.v[sel]) return;
    hist.push([sel, g.v[sel], g.n.slice()]);   // 메모는 판 전체: 숫자를 넣을 때 함께 지워진 다른 칸 메모도 되돌림
    if (memo && n) g.n[sel] ^= 1 << n;
    else {
      g.v[sel] = g.v[sel] === n ? 0 : n; g.n[sel] = 0;
      if (n && g.v[sel] === n) {
        if (strict()) { peers[sel].forEach(j => g.n[j] &= ~(1 << n)); live.textContent = L(`${n} 넣음`, `Placed ${n}`); const at = sel; setTimeout(() => wave(at)); }   // 맞는지 알려 주지 않음
        else if (n !== g.sol[sel]) { g.miss++; live.textContent = L(`${n}은 여기 맞지 않습니다`, `${n} doesn't go here`); if (navigator.vibrate) try { navigator.vibrate(30); } catch (e) {} }
        else { peers[sel].forEach(j => g.n[j] &= ~(1 << n)); live.textContent = L(`${n} 넣음`, `Placed ${n}`); const at = sel; setTimeout(() => wave(at)); }   // 맞게 넣으면 같은 줄·칸의 메모에서 그 숫자를 지움
      }
    }
    render(); persist();
    if (g.v.every((x, i) => x === g.sol[i])) win();
    else if (strict() && n && g.v.every(x => x)) toast(L('모두 채웠지만 맞지 않는 칸이 있습니다. 다시 살펴보세요', 'The grid is full but something is off. Take another look'));
  }
  // 가로줄·세로줄·3×3 상자를 맞게 다 채우면 그 칸들이 차례로 반짝임
  function wave(i) {
    if (calm || !T.fxOn()) return;
    const r = Math.floor(i / 9), c = i % 9, br = r - r % 3, bc = c - c % 3, ok = strict() ? j => !!g.v[j] : j => g.v[j] === g.sol[j];   // 랭킹 판은 다 채운 줄이면 반짝임 (맞는지는 알려 주지 않음)
    const groups = [[...Array(9).keys()].map(k => r * 9 + k), [...Array(9).keys()].map(k => k * 9 + c), [...Array(9).keys()].map(k => (br + Math.floor(k / 3)) * 9 + bc + k % 3)];
    const btns = gridEl.children;
    groups.filter(gr => gr.every(ok)).forEach(gr => gr.forEach((j, k) => btns[j] && btns[j].animate([{transform: 'scale(1)'}, {transform: 'scale(1.14)', backgroundColor: 'var(--good-weak)', offset: .4}, {transform: 'scale(1)'}], {duration: 460, delay: k * 35, easing: 'ease-out'})));
  }
  function win() {
    g.done = true; persist(); setTimeout(() => T.confetti(), 150);
    const b = store.best[g.diff], isBest = !b || g.t < b;
    if (isBest) { store.best[g.diff] = Math.floor(g.t); persist(); }
    if (!g.key.startsWith('p-')) { T.streak('sudoku', g.key.slice(0, 8)); if (ch) ch.sign(Math.floor(g.t)); }
    showDone(isBest); render(); submit();
    if (!calm) gridEl.classList.add('win');
    setTimeout(() => $('#sd-out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}), 60);
  }
  function showDone(isBest) {
    $('#sd-k').textContent = g.key.startsWith('p-') ? L('연습 퍼즐 완성!', 'Puzzle solved!') : L('오늘의 스도쿠 완성!', "Today's sudoku solved!");
    $('#sd-big').textContent = fmt(g.t);
    $('#sd-sub').textContent = (strict() ? L('틀린 칸 표시·힌트 없이 완성', 'Solved with no marks or hints') : L(`틀린 횟수 ${g.miss}번`, `${g.miss} mistakes`)) + (isBest ? L(' · 이 난이도 최고 기록!', ' · Best time for this level!') : store.best[g.diff] ? L(` · 최고 ${fmt(store.best[g.diff])}`, ` · Best ${fmt(store.best[g.diff])}`) : '')
      + (!g.key.startsWith('p-') && T.streakText(T.streakOf('sudoku').n) ? ' · ' + T.streakText(T.streakOf('sudoku').n) : '')
      + (!g.key.startsWith('p-') && ch && ch.vs(Math.floor(g.t)) ? ' · ' + ch.vs(Math.floor(g.t)) : '');
    $('#sd-out').hidden = false;
  }
  // 처음 칸을 누를 때 판과 숫자 버튼이 한 화면에 들어오게 맞춤
  let fitted = false;
  const fit = () => { if (fitted) return; fitted = true; T.fitGame(); };
  $('#sd-start').addEventListener('click', () => { getTok(); running = true; last = performance.now(); cover(); render(); cells[sel].focus({preventScroll: true}); fit(); });
  gridEl.addEventListener('click', e => { if (!running) return; const b = e.target.closest('button'); if (!b) return; sel = +b.dataset.i; render(); cells[sel].focus({preventScroll: true}); fit(); });
  gridEl.addEventListener('keydown', e => {
    const d = {ArrowUp: -9, ArrowDown: 9, ArrowLeft: -1, ArrowRight: 1}[e.key];
    if (d) { e.preventDefault(); const r = sel / 9 | 0, c = sel % 9; if ((d === -1 && c === 0) || (d === 1 && c === 8) || sel + d < 0 || sel + d > 80) return; sel += d; render(); cells[sel].focus(); return; }
    if (/^[1-9]$/.test(e.key)) { e.preventDefault(); put(+e.key); return; }
    if (e.key === 'Backspace' || e.key === 'Delete' || e.key === '0') { e.preventDefault(); erase(); return; }
    if (e.key === 'n' || e.key === 'N') { e.preventDefault(); memo = !memo; render(); live.textContent = memo ? L('메모 켬', 'Notes on') : L('메모 끔', 'Notes off'); return; }
    if ((e.ctrlKey || e.metaKey) && e.key === 'z') { e.preventDefault(); undo(); }
  });
  function erase() { if (!running || g.done || g.q[sel] || (!g.v[sel] && !g.n[sel])) return; hist.push([sel, g.v[sel], g.n.slice()]); g.v[sel] = 0; g.n[sel] = 0; render(); persist(); }
  function undo() { const h = hist.pop(); if (!h) return; sel = h[0]; g.v[sel] = h[1]; g.n = h[2]; render(); persist(); }
  padEl.addEventListener('click', e => { const b = e.target.closest('button[data-n]'); if (!b) return; put(+b.dataset.n); if (e.detail && matchMedia('(pointer: fine)').matches) cells[sel].focus({preventScroll: true}); });   // 마우스로 누른 뒤에도 자판 숫자가 이어서 들어가게
  $('#sd-again').addEventListener('click', () => { gridEl.classList.remove('win'); startPractice(); $('#sd-start').click(); });
  $('#sd-erase').addEventListener('click', erase);
  $('#sd-undo').addEventListener('click', undo);
  $('#sd-memo').addEventListener('click', () => { memo = !memo; render(); });
  $('#sd-hint').addEventListener('click', () => {
    if (!running || !g.hints || g.done || strict()) return;
    let i = !g.q[sel] && g.v[sel] !== g.sol[sel] ? sel : -1;
    if (i < 0) { const cand = [...Array(81).keys()].filter(k => g.v[k] !== g.sol[k]); i = cand.sort((a, b) => peers[b].filter(j => g.v[j]).length - peers[a].filter(j => g.v[j]).length)[0]; }
    if (i === undefined || i < 0) return;
    g.hints--; sel = i; hist.push([i, g.v[i], g.n.slice()]); g.v[i] = g.sol[i]; g.n[i] = 0; peers[i].forEach(j => g.n[j] &= ~(1 << g.sol[i]));
    live.textContent = L(`${(i / 9 | 0) + 1}행 ${i % 9 + 1}열에 ${g.sol[i]}`, `Row ${(i / 9 | 0) + 1} column ${i % 9 + 1}: ${g.sol[i]}`);
    render(); persist();
    if (g.v.every((x, k) => x === g.sol[k])) win();
  });
  const NAME = {easy: L('쉬움', 'easy'), normal: L('보통', 'medium'), hard: L('어려움', 'hard')};
  // 다른 퍼즐로 넘어가기 전에 확인. 오늘의 퍼즐은 저장돼 돌아오면 이어서 풀 수 있고, 연습 퍼즐은 사라짐
  async function leave(msg, ok) {
    if (!changed()) return true;
    const was = running; running = false;
    const keep = g.key.startsWith('p-') ? L(' 지금 풀던 연습 퍼즐은 사라집니다.', ' Your current practice puzzle will be lost.') : L(' 지금 퍼즐은 저장되어 나중에 이어서 풀 수 있습니다.', ' This puzzle is saved, so you can come back to it.');
    const yes = await T.ask(msg + keep, ok, L('계속 풀기', 'Keep solving'));
    if (!yes) { running = was; last = performance.now(); }
    return yes;
  }
  const diffSeg = T.seg($('#sd-diff'), async v => {
    if (v === diff) return;
    if (!await leave(L(`${NAME[v]} 퍼즐로 바꿀까요?`, `Switch to the ${NAME[v]} puzzle?`), L('바꾸기', 'Switch'))) { diffSeg.set(diff); return; }
    diff = v; gridEl.classList.remove('win'); startDaily();
  });
  diffSeg.set(diff);
  $('#sd-new').addEventListener('click', async () => { if (!await leave(L('새 연습 퍼즐을 시작할까요?', 'Start a new practice puzzle?'), L('새 퍼즐', 'New puzzle'))) return; gridEl.classList.remove('win'); startPractice(); toast(L('새 연습 퍼즐입니다', 'New practice puzzle')); });
  $('#sd-today').addEventListener('click', async () => { if (!g.key.startsWith('p-')) { toast(L('지금 오늘의 퍼즐을 풀고 있습니다', "You're already on today's puzzle")); return; } if (!await leave(L('오늘의 퍼즐로 돌아갈까요?', "Go back to today's puzzle?"), L('돌아가기', 'Go back'))) return; gridEl.classList.remove('win'); startDaily(); });
  $('#sd-reset').addEventListener('click', async () => {
    if (!g.done && !changed() && !g.t) return toast(L('아직 넣은 숫자가 없습니다', 'Nothing to reset yet'));
    const was = running; running = false;
    if (!await T.ask(L('이 퍼즐을 처음부터 다시 풀까요? 넣은 숫자와 메모, 시간이 모두 지워집니다.', 'Restart this puzzle? Your numbers, notes and time will be cleared.'), L('처음부터', 'Restart'), L('계속 풀기', 'Keep solving'))) { running = was; last = performance.now(); return; }
    Object.assign(g, {v: g.q.slice(), n: new Array(81).fill(0), t: 0, done: false, miss: 0, hints: 3, tok: undefined, pend: false});
    hist = []; gridEl.classList.remove('win'); $('#sd-out').hidden = true; cover(); render(); persist();
  });
  $('#sd-share').addEventListener('click', () => ch.share(L(`오늘의 스도쿠(${({easy: '쉬움', normal: '보통', hard: '어려움'})[g.diff]})를 ${fmt(g.t)}에 풀었어요!`, `I solved today's ${g.diff} sudoku in ${fmt(g.t)}!`), isDaily() ? Math.floor(g.t) : -1));

  // 시간: 화면을 보고 있을 때만 흐름
  setInterval(() => {
    const now = performance.now(), dt = (now - last) / 1000; last = now;
    if (!g || g.done || !running || document.hidden || dt > 5) return;
    g.t += dt; timeEl.textContent = fmt(g.t);
    if ((tick = (tick + 1) % 10) === 0) persist();
  }, 1000);
  last = performance.now();
  addEventListener('pagehide', () => g && persist());

  // ---- 오늘의 스도쿠 랭킹: 시작하기를 누를 때 서버에서 시작 표를 받고, 다 풀면 답과 걸린 시간을 보냄 ----
  const isDaily = () => g && !g.key.startsWith('p-');
  const rank = T.rankBoard('sd', {
    g: () => 'sudoku-' + diff, fmt: v => fmt(v), streak: 'sudoku',
    title: d => L(`오늘의 랭킹 · ${NAME[diff]}${d ? ` (${d})` : ''}`, `Today's ranking · ${NAME[diff]}${d ? ` (${d})` : ''}`),
    empty: () => L('아직 아무도 없습니다. 오늘의 퍼즐을 풀면 1위로 올라갑니다', "No times yet. Solve today's puzzle to take #1"),
    onName: () => { if (isDaily() && g.done && g.pend) submit(); else rank.load(); }});
  async function getTok() {
    if (!isDaily() || g.tok || g.done) return;
    try { const r = await fetch('/api/sd', {method: 'POST', body: JSON.stringify({diff: g.diff})}); const d = r.ok ? await r.json() : null; if (d && d.tok && !g.tok) { g.tok = d.tok; persist(); } } catch (e) {}
  }
  async function submit() {
    if (!isDaily() || !g.done || g.ranked) return;
    if (!g.tok) { toast(L('시작할 때 연결이 끊겨 랭킹에는 넣지 못했습니다', "The connection dropped at the start, so this was not ranked")); return; }
    const name = T.nick();
    if (!name) { g.pend = true; persist(); rank.openNick(); toast(L('닉네임을 정하면 오늘의 랭킹에 올라갑니다', "Set a name to join today's ranking")); return; }
    g.pend = false;
    try {
      const r = await fetch('/api/sd', {method: 'POST', body: JSON.stringify({tok: g.tok, diff: g.diff, grid: g.v, t: Math.floor(g.t), name, d: T.dev()})});
      const d = await r.json().catch(() => ({}));
      if (r.ok && d.top) { g.ranked = true; persist(); rank.show(d); if (d.me) toast(L(`오늘의 랭킹 ${d.me.rank}위입니다`, `You're #${d.me.rank} today`)); }
      else if (d.old) toast(L('자정이 지나 어제 퍼즐은 랭킹에 넣지 않았습니다', "Past midnight, so yesterday's puzzle was not ranked"));
      else if (r.status === 400 && d.e === 'name') { g.pend = true; persist(); rank.openNick(T.nameErr(d.why)); }
      else if (r.status === 400) toast(L('풀이 시간을 확인하지 못해 랭킹에 올리지 못했습니다', "We couldn't verify the time, so this was not ranked"));
      else throw 0;
    } catch (e) { g.pend = true; persist(); }
  }
  // 친구 도전장: 친구 링크로 오면 친구 시간을 먼저 보여 주고, 아직 손대지 않았으면 친구와 같은 난이도의 오늘 퍼즐로 맞춤
  ch = T.challenge({kind: () => 'sudoku-' + diff, fmt, low: true, box: $('#sd-vs'),
    banner: (v, k) => L(`친구가 오늘의 스도쿠(${NAME[k.slice(7)] || ''})를 ${fmt(v)}에 풀었습니다. 이겨 보세요!`, `Your friend solved today's ${NAME[k.slice(7)] || ''} sudoku in ${fmt(v)}. Can you beat it?`),
    onRival: (v, k) => { const d = k.slice(7); if (CLUES[d] && d !== diff && !changed() && !(g && g.t > 0)) { diff = d; diffSeg.set(d); startDaily(); } }});
  startDaily();
  if (isDaily() && g.done && g.tok && !g.ranked && T.nick()) submit();
  // 결과 이미지: 시간·오늘 순위·연속 참여
  $('#sd-card').addEventListener('click', () => {
    const daily = isDaily(), d = rank.get(), me = daily && d && d.me, st = daily ? T.streakText(T.streakOf('sudoku').n) : '';
    T.card({icon: 'sudoku', color: '#4338CA', file: 'sudoku', title: (daily ? L('오늘의 스도쿠', "Today's sudoku") : L('스도쿠 연습', 'Sudoku practice')) + ' · ' + NAME[g.diff],
      when: (d => L(`${+d.slice(4, 6)}월 ${+d.slice(6)}일`, `${d.slice(0, 4)}-${d.slice(4, 6)}-${d.slice(6)}`))(T.kday()), big: fmt(g.t),
      sub: [me ? L(`오늘의 랭킹 ${me.rank}위`, `#${me.rank} today`) : '', st].filter(Boolean).join(' · '),
      line: strict() ? L('틀린 칸 표시·힌트 없이 완성', 'No marks or hints') : L(`틀린 횟수 ${g.miss}번`, `${g.miss} mistakes`), text: L(`스도쿠를 ${fmt(g.t)}에 풀었어요!`, `I solved a sudoku in ${fmt(g.t)}!`)});
  });
})();
