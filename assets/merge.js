// 숫자 합치기: 4×4 판을 밀어 같은 숫자끼리 합침. 시간 제한 없음, 진행은 기기에 저장
(function(){
  const {$, L, toast} = T;
  const N = 4, GOAL = 2048, en = document.documentElement.lang === 'en';
  const KEY = 'maeiltool.merge' + (en ? '.en' : ''), BEST = KEY + '.best';
  const board = $('#mg'), layer = $('#mg-tiles'), live = $('#mg-live');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, SPEED = calm ? 0 : 110;
  let tiles = [], score = 0, best = 0, undos = 3, prev = null, won = false, over = false, busy = false, nextId = 1;
  const rnd = n => { const u = new Uint32Array(1); crypto.getRandomValues(u); return u[0] % n; };

  function save() {
    try { localStorage.setItem(KEY, JSON.stringify({t: tiles.map(x => [x.r, x.c, x.v]), score, undos, won, over})); } catch (e) {}
  }
  function spawn() {
    const free = [];
    for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if (!tiles.some(x => x.r === r && x.c === c)) free.push([r, c]);
    if (!free.length) return;
    const [r, c] = free[rnd(free.length)];
    tiles.push({id: nextId++, r, c, v: rnd(10) ? 2 : 4, fresh: true});
  }
  function newGame() {
    tiles = []; score = 0; undos = 3; prev = null; won = false; over = false;
    spawn(); spawn(); $('#mg-out').hidden = true; draw(); save();
    live.textContent = L('새 판을 시작합니다', 'New game');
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
    $('#mg-score').textContent = score; $('#mg-best').textContent = Math.max(best, score);
    const u = $('#mg-undo'); u.textContent = L(`되돌리기 ${undos}`, `Undo ${undos}`); u.disabled = !undos || !prev;   // 끝난 뒤에도 되돌려 이어 갈 수 있게
    T.rec([[L('최고 점수', 'Best score'), L(`${Math.max(best, score)}점`, `${Math.max(best, score)}`)], [L('지금 점수', 'Score now'), L(`${score}점`, `${score}`)], [L('가장 큰 수', 'Biggest tile'), String(tiles.length ? Math.max(...tiles.map(t => t.v)) : 0)]]);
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
    if (busy || over) return;
    const dr = {up: -1, down: 1}[dir] || 0, dc = {left: -1, right: 1}[dir] || 0;
    const snap = {t: tiles.map(x => ({...x})), score};
    const at = (r, c) => tiles.find(x => x.r === r && x.c === c && !x.dead);
    const order = [...Array(N).keys()]; if (dr > 0 || dc > 0) order.reverse();
    let moved = false, gained = 0;
    const done = new Set();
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
      if (t.dead) { const o = t.dead; o.v *= 2; o.merged = true; done.add(o.id); gained += o.v; t.dead = true; t.into = o; }
    }
    if (!moved) { if (!calm) { board.classList.remove('no'); void board.offsetWidth; board.classList.add('no'); } return; }
    prev = snap; busy = true; score += gained;
    // 합쳐질 타일은 상대 자리까지 미끄러진 뒤 사라짐
    tiles.forEach(t => { if (t.dead === true) { const el = els.get(t.id); if (el) { el.style.setProperty('--r', t.r); el.style.setProperty('--c', t.c); el.style.zIndex = 0; } } });
    tiles.filter(t => t.dead !== true).forEach(t => { const el = els.get(t.id); if (el) { el.style.setProperty('--r', t.r); el.style.setProperty('--c', t.c); } });
    // 합쳐진 값은 미끄러짐이 끝난 뒤에 보여 줌
    tiles.filter(t => t.merged).forEach(t => { const el = els.get(t.id); if (el) el.textContent = t.v / 2; });
    setTimeout(() => {
      tiles = tiles.filter(t => t.dead !== true);
      spawn(); busy = false; draw();
      if (gained) { live.textContent = L(`+${gained}점, 합계 ${score}점`, `+${gained}, score ${score}`); const se = $('#mg-score'); const [x, y] = T.center(se); T.pop(x, y, `+${gained}`); T.bump(se);
        const top = Math.max(...tiles.map(z => z.v)); if (top >= 128) tiles.filter(t => t.v === top).forEach(t => { const el = els.get(t.id); if (el && el.classList.contains('pop')) { const [bx, by] = T.center(el); T.burst(bx, by, ['#3B82F6', '#F59E0B'], 10); } }); }
      if (!won && tiles.some(t => t.v >= GOAL)) { won = true; T.confetti(); toast(L(`${GOAL}을 만들었습니다! 계속 이어 갈 수 있습니다`, `You made ${GOAL}! Keep going`)); }
      if (!canMove()) end();
      save();
    }, SPEED);
    if (navigator.vibrate && gained) try { navigator.vibrate(6); } catch (e) {}
  }
  function end() {
    over = true;
    const isBest = score > best;
    if (isBest) { best = score; try { localStorage.setItem(BEST, best); } catch (e) {} }
    if (isBest && score) setTimeout(() => T.confetti(), 200);
    const top = Math.max(...tiles.map(t => t.v));
    $('#mg-k').textContent = L('더 움직일 수 없습니다', 'No moves left');
    $('#mg-big').textContent = L(`${score}점`, `${score} points`);
    $('#mg-sub').textContent = L(`가장 큰 수 ${top}`, `Biggest tile ${top}`) + (isBest ? L(' · 새 최고 기록!', ' · New best!') : '');
    $('#mg-out').hidden = false; draw();
    setTimeout(() => { $('#mg-again').focus({preventScroll: true}); $('#mg-out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}); }, 50);
  }

  // 키보드: 화살표·WASD (입력 칸에 있을 때는 무시)
  document.addEventListener('keydown', e => {
    if (e.target.closest && e.target.closest('input,textarea,select,[contenteditable]')) return;
    const d = {ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', w: 'up', s: 'down', a: 'left', d: 'right'}[e.key];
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
    undos--; tiles = prev.t.map(x => ({...x, dead: undefined, merged: false, into: undefined})); score = prev.score; prev = null; over = false; $('#mg-out').hidden = true;
    els.forEach(el => el.remove()); els.clear(); draw(); save(); live.textContent = L('한 수 되돌렸습니다', 'Undid one move');
  });
  $('#mg-new').addEventListener('click', async () => { if (score > 0 && !over && !await T.ask(L('지금 판을 버리고 새로 시작할까요? 지금 점수는 사라집니다.', 'Start a new game? Your current game will be lost.'), L('새로 시작', 'Start over'), L('계속하기', 'Keep playing'))) return; els.forEach(el => el.remove()); els.clear(); newGame(); });
  $('#mg-again').addEventListener('click', () => { els.forEach(el => el.remove()); els.clear(); newGame(); board.scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}); });
  $('#mg-share').addEventListener('click', () => T.share(L(`숫자 합치기 ${score}점! 이길 수 있나요?`, `I scored ${score} in Number Merge. Can you beat it?`)));
  ['up', 'left', 'down', 'right'].forEach(d => { const b = $('#mg-' + d); b && b.addEventListener('click', () => move(d)); });

  try {
    best = +localStorage.getItem(BEST) || 0;
    const s = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (s && Array.isArray(s.t) && s.t.length) {
      tiles = s.t.map(([r, c, v]) => ({id: nextId++, r, c, v})); score = s.score || 0; undos = s.undos ?? 3; won = !!s.won;
      draw(); if (s.over || !canMove()) end(); else live.textContent = L('지난 판을 이어서 합니다', 'Continuing your last game');
      return;
    }
  } catch (e) {}
  newGame();
})();
