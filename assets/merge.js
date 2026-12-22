// 숫자 합치기: 4×4 판을 밀어 같은 숫자끼리 합침. 시간 제한 없음, 진행은 기기에 저장
// 오늘의 판: 모두에게 같은 자리에 같은 숫자가 나옴 (씨앗 난수). 끝나면 낸 수를 서버가 다시 두어 점수를 확인 (daily_games.mg_replay)
(function(){
  const {$, L, toast} = T;
  const N = 4, GOAL = 2048, en = document.documentElement.lang === 'en';
  const KEY = 'maeiltool.merge' + (en ? '.en' : ''), BEST = KEY + '.best', DKEY = KEY + '.day', MKEY = 'maeiltool.merge.mode';
  const board = $('#mg'), layer = $('#mg-tiles'), live = $('#mg-live');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, SPEED = calm ? 0 : 110;
  let tiles = [], score = 0, best = 0, undos = 3, prev = null, won = false, over = false, busy = false, nextId = 1, combo = 0, queued = null;
  let mode = 'daily', day = null, R = null;   // day: 오늘의 판 {day, seed, tok, moves, sent}, R: 씨앗 난수
  const cryptoR = () => { const u = new Uint32Array(1); crypto.getRandomValues(u); return u[0] / 4294967296; };
  const rnd = n => Math.floor((mode === 'daily' && R ? R : cryptoR)() * n);
  const daily = () => mode === 'daily' && day;
  const dbest = () => (daily() && day.best) || 0;

  function save() {
    if (!tiles.length) return;   // 아직 판을 불러오기 전: 빈 판으로 저장된 판을 덮어쓰지 않음
    const s = {t: tiles.map(x => [x.r, x.c, x.v]), score, undos, won, over};
    try {
      if (daily()) localStorage.setItem(DKEY, JSON.stringify({...day, ...s, rs: R.s, prev: prev && {t: prev.t.map(x => [x.r, x.c, x.v]), score: prev.score, rs: prev.rs}}));
      else if (mode === 'free') localStorage.setItem(KEY, JSON.stringify(s));
    } catch (e) {}
  }
  function spawn() {
    const free = [];
    for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if (!tiles.some(x => x.r === r && x.c === c)) free.push([r, c]);
    if (!free.length) return;
    const [r, c] = free[rnd(free.length)];
    tiles.push({id: nextId++, r, c, v: rnd(10) ? 2 : 4, fresh: true});
  }
  function clear() { els.forEach(el => el.remove()); els.clear(); }
  function reset() { tiles = []; score = 0; undos = 3; prev = null; won = false; over = false; combo = 0; queued = null; $('#mg-out').hidden = true; clear(); }
  function newGame() {
    reset(); spawn(); spawn(); draw(); save();
    live.textContent = L('새 판을 시작합니다', 'New game');
  }
  // 오늘의 판을 처음부터: 서버에서 오늘의 씨앗과 시작 표를 받음 (같은 날 다시 하면 같은 판, 기록은 가장 좋은 것만 남음)
  async function newDaily() {
    busy = true;
    try {
      const d = await play.start();
      const keepBest = day && day.day === d.day ? day.best : 0;
      day = {day: d.day, seed: d.seed, tok: d.tok, moves: '', best: keepBest || 0};
      R = T.rng(d.seed); busy = false; newGame();
      live.textContent = L('오늘의 판을 시작합니다. 모두에게 같은 숫자가 나옵니다', "Today's board. Everyone gets the same tiles");
    } catch (e) {
      busy = false; toast(L('오늘의 판을 받지 못했습니다. 자유 플레이로 합니다', "Couldn't load today's board. Switching to free play"));
      setMode('free');
    }
  }
  const els = new Map();
  function draw() {
    const seen = new Set();
    tiles.forEach(t => {
      let el = els.get(t.id);
      if (!el) { el = document.createElement('div'); el.className = 'mg-tile'; layer.append(el); els.set(t.id, el); }
      el.style.setProperty('--r', t.r); el.style.setProperty('--c', t.c);
      el.textContent = t.v; el.dataset.v = t.v > 4096 ? 'big' : t.v;
      el.style.fontSize = t.v >= 1024 ? 'var(--fs3)' : t.v >= 128 ? 'var(--fs2)' : '';
      el.classList.toggle('new', !!t.fresh && !calm); el.classList.toggle('pop', !!t.merged && !calm);
      t.fresh = t.merged = false;
      seen.add(t.id);
    });
    els.forEach((el, id) => { if (!seen.has(id)) { el.remove(); els.delete(id); } });
    const b = daily() ? dbest() : best;
    $('#mg-score').textContent = score; $('#mg-best').textContent = Math.max(b, score);
    const u = $('#mg-undo'); u.textContent = L(`되돌리기 ${undos}`, `Undo ${undos}`); u.disabled = !undos || !prev;   // 끝난 뒤에도 되돌려 이어 갈 수 있게
    const top = tiles.length ? Math.max(...tiles.map(t => t.v)) : 0;
    T.rec([[L('자유 플레이 최고', 'Free play best'), L(`${best}점`, `${best}`)], [L('오늘의 판 내 최고', "Today's board best"), day && day.day === T.kday() && day.best ? L(`${day.best}점`, `${day.best}`) : '-'],
           [L('지금 점수', 'Score now'), L(`${score}점`, `${score}`)], [L('가장 큰 수', 'Biggest tile'), String(top)]]);
    board.setAttribute('aria-label', L('숫자판: ', 'Board: ') + [...Array(N).keys()].map(r => [...Array(N).keys()].map(c => { const t = tiles.find(x => x.r === r && x.c === c); return t ? t.v : L('빈칸', 'empty'); }).join(' ')).join(', '));
  }

  function canMove() {
    if (tiles.length < N * N) return true;
    const at = (r, c) => tiles.find(x => x.r === r && x.c === c);
    for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) {
      const v = at(r, c).v;
      if ((c + 1 < N && at(r, c + 1).v === v) || (r + 1 < N && at(r + 1, c).v === v)) return true;
    }
    return false;
  }
  function move(dir) {
    if (busy) { queued = dir; return; }   // 타일이 미끄러지는 동안 민 방향 하나는 기억했다가 이어서
    if (over) return;
    const dr = {up: -1, down: 1}[dir] || 0, dc = {left: -1, right: 1}[dir] || 0;
    const snap = {t: tiles.map(x => ({...x})), score, rs: R ? R.s : 0};
    const at = (r, c) => tiles.find(x => x.r === r && x.c === c && !x.dead);
    const order = [...Array(N).keys()]; if (dr > 0 || dc > 0) order.reverse();
    let moved = false, gained = 0, merges = 0;
    const done = new Set();
    const before = Math.max(...tiles.map(t => t.v));
    for (const r of (dr ? order : [...Array(N).keys()])) for (const c of (dc ? order : [...Array(N).keys()])) {
      const t = at(r, c); if (!t) continue;
      let nr = r, nc = c;
      while (true) {
        const rr = nr + dr, cc = nc + dc;
        if (rr < 0 || cc < 0 || rr >= N || cc >= N) break;
        const o = at(rr, cc);
        if (!o) { nr = rr; nc = cc; continue; }
        if (o.v === t.v && !done.has(o.id)) { t.dead = o; nr = rr; nc = cc; }
        break;
      }
      if (nr !== r || nc !== c) moved = true;
      t.r = nr; t.c = nc;
      if (t.dead) { const o = t.dead; o.v *= 2; o.merged = true; done.add(o.id); gained += o.v; merges++; t.dead = true; t.into = o; }
    }
    if (!moved) { if (!calm) { board.classList.remove('no'); void board.offsetWidth; board.classList.add('no'); } return; }
    prev = snap; busy = true; score += gained;
    if (daily()) day.moves += {up: 'U', down: 'D', left: 'L', right: 'R'}[dir];
    // 합쳐질 타일은 상대 자리까지 미끄러진 뒤 사라짐
    tiles.forEach(t => { if (t.dead === true) { const el = els.get(t.id); if (el) { el.style.setProperty('--r', t.r); el.style.setProperty('--c', t.c); el.style.zIndex = 0; } } });
    tiles.filter(t => t.dead !== true).forEach(t => { const el = els.get(t.id); if (el) { el.style.setProperty('--r', t.r); el.style.setProperty('--c', t.c); } });
    // 합쳐진 값은 미끄러짐이 끝난 뒤에 보여 줌
    tiles.filter(t => t.merged).forEach(t => { const el = els.get(t.id); if (el) el.textContent = t.v / 2; });
    // 연달아 합치면 이어지는 수 (합치지 못한 밀기에서 끊김)
    combo = gained ? combo + 1 : 0;
    setTimeout(() => {
      tiles = tiles.filter(t => t.dead !== true);
      spawn(); busy = false; draw();
      if (gained) {
        live.textContent = L(`+${gained}점, 합계 ${score}점`, `+${gained}, score ${score}`);
        const se = $('#mg-score'); const [x, y] = T.center(se); T.pop(x, y, `+${gained}`, merges > 1); T.bump(se);
        const top = Math.max(...tiles.map(z => z.v));
        // 처음 만든 큰 수(128 이상)는 그 칸에서 터지고, 한 번에 여러 쌍을 합치면 작게 터짐
        tiles.filter(t => t.v === top || merges > 1).forEach(t => { const el = els.get(t.id); if (el && el.classList.contains('pop') && (top > before && t.v === top && top >= 128 || merges > 1)) { const [bx, by] = T.center(el); T.burst(bx, by, tileColor(t.v), top > before && t.v === top ? 12 : 5); } });
        if (top > before && top >= 256) toast(L(`${top} 처음 만들었습니다!`, `First ${top}!`));
        if (combo >= 5 && combo % 5 === 0) toast(L(`${combo}번 연달아 합쳤습니다!`, `${combo} merges in a row!`));
      }
      if (!won && tiles.some(t => t.v >= GOAL)) { won = true; T.confetti(); toast(L(`${GOAL}을 만들었습니다! 계속 이어 갈 수 있습니다`, `You made ${GOAL}! Keep going`)); }
      if (!canMove()) end();
      save();
      const q = queued; queued = null; if (q) move(q);
    }, SPEED);
    if (navigator.vibrate && gained) try { navigator.vibrate(merges > 1 ? [6, 30, 8] : 6); } catch (e) {}
  }
  // 타일 색(파스텔) 중 효과에 쓸 색
  const tileColor = v => ({2: '#BFDBFE', 4: '#A7F3D0', 8: '#FDE68A', 16: '#FDBA74', 32: '#FDA4AF', 64: '#F0ABFC', 128: '#C4B5FD', 256: '#93C5FD', 512: '#5EEAD4', 1024: '#FCD34D', 2048: '#F59E0B'})[v] || '#FBBF24';
  function end() {
    over = true;
    const top = Math.max(...tiles.map(t => t.v));
    let isBest;
    if (daily()) { isBest = score > (day.best || 0); if (isBest) day.best = score; }
    else { isBest = score > best; if (isBest) { best = score; try { localStorage.setItem(BEST, best); } catch (e) {} } }
    if (isBest && score) setTimeout(() => T.confetti(), 200);
    $('#mg-k').textContent = daily() ? L('오늘의 판 끝', "Today's board is over") : L('더 움직일 수 없습니다', 'No moves left');
    $('#mg-big').textContent = L(`${score}점`, `${score} points`);
    $('#mg-sub').textContent = L(`가장 큰 수 ${top}`, `Biggest tile ${top}`) + (isBest ? L(' · 새 최고 기록!', ' · New best!') : '');
    $('#mg-out').hidden = false; draw(); save();
    if (daily() && day.moves && day.sent !== day.moves) { day.sent = day.moves; save(); play.send({tok: day.tok, moves: day.moves}); }
    setTimeout(() => { $('#mg-again').focus({preventScroll: true}); $('#mg-out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}); }, 50);
  }

  // 키보드: 화살표·WASD (입력 칸에 있을 때는 무시)
  document.addEventListener('keydown', e => {
    if (e.target.closest && e.target.closest('input,textarea,select,[contenteditable]')) return;
    const d = {ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', w: 'up', s: 'down', a: 'left', d: 'right'}[e.key];
    if (document.querySelector('dialog[open]')) return;
    if (!d || e.metaKey || e.ctrlKey || e.altKey) return;
    const r = board.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) return;   // 판이 화면에 없으면 평소처럼 스크롤
    e.preventDefault(); move(d);
  });
  // 손가락으로 밀기
  let sx = 0, sy = 0, sid = null;
  board.addEventListener('pointerdown', e => { sid = e.pointerId; sx = e.clientX; sy = e.clientY; try { board.setPointerCapture(e.pointerId); } catch (er) {} });
  board.addEventListener('pointerup', e => {
    if (e.pointerId !== sid) return; sid = null;
    const dx = e.clientX - sx, dy = e.clientY - sy;
    if (Math.max(Math.abs(dx), Math.abs(dy)) < 24) return;
    move(Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'right' : 'left') : (dy > 0 ? 'down' : 'up'));
  });
  board.addEventListener('pointercancel', () => { sid = null; });

  $('#mg-undo').addEventListener('click', () => {
    if (!prev || !undos || busy) return;
    undos--; tiles = prev.t.map(x => ({...x, dead: undefined, merged: false, into: undefined})); score = prev.score;
    if (daily()) { R.s = prev.rs; day.moves += 'Z'; }
    prev = null; over = false; combo = 0; $('#mg-out').hidden = true;
    clear(); draw(); save(); live.textContent = L('한 수 되돌렸습니다', 'Undid one move');
  });
  const restart = () => daily() ? newDaily() : (clear(), newGame());
  $('#mg-new').addEventListener('click', async () => {
    const q = daily() ? L('오늘의 판을 처음부터 다시 할까요? 지금 점수는 사라지고, 오늘 랭킹에는 가장 좋은 기록이 남습니다.', "Restart today's board? This game is lost; your best today stays on the ranking.")
                      : L('지금 판을 버리고 새로 시작할까요? 지금 점수는 사라집니다.', 'Start a new game? Your current game will be lost.');
    if (score > 0 && !over && !await T.ask(q, L('새로 시작', 'Start over'), L('계속하기', 'Keep playing'))) return;
    restart();
  });
  $('#mg-again').addEventListener('click', () => { restart(); board.scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}); });
  $('#mg-share').addEventListener('click', () => T.share(daily() ? L(`오늘의 숫자 합치기 ${score}점! 같은 판으로 이겨 보세요`, `I scored ${score} on today's Number Merge board. Same board for you!`)
                                                               : L(`숫자 합치기 ${score}점! 이길 수 있나요?`, `I scored ${score} in Number Merge. Can you beat it?`)));
  ['up', 'left', 'down', 'right'].forEach(d => { const b = $('#mg-' + d); b && b.addEventListener('click', () => move(d)); });

  // ---- 오늘의 판 랭킹 ----
  const play = T.playDaily('mg', 'merge', {
    fmt: v => L(`${v}점`, `${v}`),
    title: d => L(`오늘의 판 랭킹${d ? ` (${d})` : ''}`, `Today's board ranking${d ? ` (${d})` : ''}`),
    empty: () => L('아직 아무도 없습니다. 오늘의 판을 끝내면 1위로 올라갑니다', "No scores yet. Finish today's board to take #1")});

  function load(s) {
    reset();
    tiles = s.t.map(([r, c, v]) => ({id: nextId++, r, c, v})); score = s.score || 0; undos = s.undos ?? 3; won = !!s.won;
    if (s.prev) prev = {t: s.prev.t.map(([r, c, v]) => ({id: nextId++, r, c, v})), score: s.prev.score, rs: s.prev.rs};
    draw(); if (s.over || !canMove()) end(); else live.textContent = L('지난 판을 이어서 합니다', 'Continuing your last game');
  }
  function setMode(m) {
    if (busy) return modeSeg.set(mode);
    save(); mode = m; modeSeg.set(m);
    try { localStorage.setItem(MKEY, m); } catch (e) {}
    if (m === 'daily') {
      let s = null; try { s = JSON.parse(localStorage.getItem(DKEY) || 'null'); } catch (e) {}
      if (s && s.day === T.kday() && Array.isArray(s.t) && s.t.length && Number.isInteger(s.seed)) {
        day = {day: s.day, seed: s.seed, tok: s.tok, moves: s.moves || '', best: s.best || 0, sent: s.sent};
        R = T.rng(s.seed); R.s = s.rs >>> 0; load(s);
      } else newDaily();
    } else {
      R = null;
      let s = null; try { s = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
      if (s && Array.isArray(s.t) && s.t.length) load(s); else { clear(); newGame(); }
    }
  }
  const modeSeg = T.seg($('#mg-mode'), v => { if (v !== mode) setMode(v); else modeSeg.set(mode); });
  try { best = +localStorage.getItem(BEST) || 0; const m = localStorage.getItem(MKEY); mode = m ? (m === 'free' ? 'free' : 'daily') : (localStorage.getItem(KEY) ? 'free' : 'daily'); } catch (e) {}   // 이미 하던 판이 있으면 처음엔 자유 플레이로
  if (/[?&]m=daily\b/.test(location.search)) mode = 'daily';   // '오늘의 도전'에서 들어오면 오늘의 판으로
  mode = mode === 'free' ? 'free' : 'daily';
  setMode(mode);
})();
