// 10 만들기: 숫자 칸을 네모로 묶어 합이 10이면 사라짐. 2분 동안 많이 지울수록 높은 점수
(function(){
  const {$, L, toast} = T;
  const COLS = 8, ROWS = 12, TIME = 120, HINTS = 3;
  const KEY = 'maeiltool.make10' + (document.documentElement.lang === 'en' ? '.en' : '');
  const board = $('#mk'), cellsBox = $('#mk-cells'), box = $('#mk-sel'), sumEl = $('#mk-sum');
  const scoreEl = $('#mk-score'), timeEl = $('#mk-time'), bar = $('#mk-bar'), cover = $('#mk-cover'), live = $('#mk-live');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let g = [], cells = [], score = 0, left = TIME, running = false, last = 0, raf = 0, hints = HINTS, best = 0;
  let a = null, b = null, dragging = false, cur = {r: 0, c: 0}, anchor = null;
  try { best = +localStorage.getItem(KEY) || 0; } catch (e) {}
  const rnd = n => { const u = new Uint32Array(1); crypto.getRandomValues(u); return u[0] % n; };

  // 판 만들기: 1~9 무작위, 전체 합을 10의 배수로 맞춰 '전부 지우기'가 가능할 수도 있게
  function deal() {
    g = Array.from({length: ROWS * COLS}, () => 1 + rnd(9));
    const r = g.reduce((s, v) => s + v, 0) % 10;
    if (r) { const i = rnd(g.length); g[i] = ((g[i] - r + 9) % 9 + 9) % 9 + 1; }
    cellsBox.replaceChildren(...(cells = g.map(v => { const s = document.createElement('span'); s.textContent = v; return s; })));
  }
  const rect = (p, q) => ({r0: Math.min(p.r, q.r), r1: Math.max(p.r, q.r), c0: Math.min(p.c, q.c), c1: Math.max(p.c, q.c)});
  function sumOf(R) { let s = 0, n = 0; for (let r = R.r0; r <= R.r1; r++) for (let c = R.c0; c <= R.c1; c++) { const v = g[r * COLS + c]; if (v) { s += v; n++; } } return [s, n]; }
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
      box.className = 'mk-sel' + (s === 10 ? ' ok' : s > 10 ? ' over' : '');
    }
    sumEl.textContent = R && n ? L(`합 ${s}`, `Sum ${s}`) : '';
    sumEl.className = 'mk-sum' + (s === 10 ? ' ok' : s > 10 ? ' over' : '');
    cells.forEach((el, i) => {
      const r = Math.floor(i / COLS), c = i % COLS;
      el.className = (g[i] ? '' : 'gone') + (R && r >= R.r0 && r <= R.r1 && c >= R.c0 && c <= R.c1 && g[i] ? ' in' : '') + (!running || dragging || anchor || r !== cur.r || c !== cur.c || !board.matches(':focus-visible') ? '' : ' cur');
    });
    return [s, n];
  }
  function commit() {
    const R = a && b ? rect(a, b) : null;
    a = b = anchor = null;
    if (!R || !running) return paint();
    const [s, n] = sumOf(R);
    if (s === 10) {
      for (let r = R.r0; r <= R.r1; r++) for (let c = R.c0; c <= R.c1; c++) {
        const i = r * COLS + c;
        if (g[i]) g[i] = 0;
      }
      score += n; scoreEl.textContent = score;
      if (navigator.vibrate) try { navigator.vibrate(12); } catch (e) {}
      live.textContent = L(`${n}칸 지움, ${score}점`, `Cleared ${n}, score ${score}`);
      paint();
      if (!findMove()) setTimeout(() => end(g.every(v => !v) ? 'clear' : 'stuck'), calm ? 0 : 350);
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

  // 손가락·마우스: 누른 칸에서 끄는 칸까지 네모
  function at(e) {
    const r = cellsBox.getBoundingClientRect();
    const c = Math.floor((e.clientX - r.left) / r.width * COLS), w = Math.floor((e.clientY - r.top) / r.height * ROWS);
    return {r: Math.max(0, Math.min(ROWS - 1, w)), c: Math.max(0, Math.min(COLS - 1, c))};
  }
  cellsBox.addEventListener('pointerdown', e => {
    if (!running || e.button > 0) return;
    e.preventDefault(); dragging = true; anchor = null;
    a = b = at(e); cellsBox.setPointerCapture(e.pointerId); paint();
  });
  cellsBox.addEventListener('pointermove', e => {
    if (!dragging) return;
    const p = at(e); if (p.r !== b.r || p.c !== b.c) { b = p; paint(); }
  });
  const up = () => { if (!dragging) return; dragging = false; commit(); };
  cellsBox.addEventListener('pointerup', up);
  cellsBox.addEventListener('pointercancel', () => { dragging = false; a = b = null; paint(); });

  // 키보드: 화살표로 이동, 스페이스로 시작점 → 화살표로 넓히고 → 스페이스로 확정, Esc 취소
  board.addEventListener('keydown', e => {
    if (!running) return;
    const d = {ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1]}[e.key];
    if (d) {
      e.preventDefault();
      cur = {r: Math.max(0, Math.min(ROWS - 1, cur.r + d[0])), c: Math.max(0, Math.min(COLS - 1, cur.c + d[1]))};
      if (anchor) { a = anchor; b = cur; }
      const [s] = paint();
      live.textContent = anchor ? L(`합 ${s}`, `Sum ${s}`) : (g[cur.r * COLS + cur.c] || L('빈 칸', 'empty')) + L(` (${cur.r + 1}줄 ${cur.c + 1}칸)`, ` (row ${cur.r + 1}, col ${cur.c + 1})`);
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
    bar.classList.toggle('low', left <= 15);
  }
  document.addEventListener('visibilitychange', () => { last = performance.now(); });

  function start() {
    deal(); score = 0; left = TIME; hints = HINTS; a = b = anchor = null; cur = {r: 0, c: 0};
    if (!findMove()) deal();
    scoreEl.textContent = 0; $('#mk-hint').textContent = L(`힌트 ${hints}`, `Hint ${hints}`); $('#mk-hint').disabled = false;
    cover.hidden = true; $('#out').hidden = true; $('#share').hidden = true; $('#mk-ctl').hidden = false;
    running = true; last = performance.now(); showTime(); paint();
    cancelAnimationFrame(raf); raf = requestAnimationFrame(tick);
    board.focus({preventScroll: true});
    // 점수·시간 줄이 위 메뉴 바로 아래에 오게 (판 전체와 버튼이 한 화면에)
    const head = document.querySelector('.top'), y = $('.mk-top').getBoundingClientRect().top - (head ? head.offsetHeight : 0) - 10;
    if (Math.abs(y) > 8) scrollBy({top: y, behavior: calm ? 'auto' : 'smooth'});
  }
  function end(why) {
    if (!running) return;
    running = false; cancelAnimationFrame(raf); a = b = anchor = null; paint();
    $('#mk-ctl').hidden = true;
    const isBest = score > best;
    if (isBest) { best = score; try { localStorage.setItem(KEY, best); } catch (e) {} }
    $('#k').textContent = why === 'clear' ? L('전부 지웠습니다! 🎉', 'Board cleared! 🎉') : why === 'stuck' ? L('더 만들 10이 없습니다', 'No more tens to make') : why === 'quit' ? L('그만하기', 'Stopped') : L('시간 종료', "Time's up");
    $('#big').textContent = L(`${score}점`, `${score} points`);
    const pct = Math.round(score / (ROWS * COLS) * 100);
    $('#sub').textContent = L(`전체 ${ROWS * COLS}칸 중 ${pct}%를 지웠습니다`, `You cleared ${pct}% of ${ROWS * COLS} tiles`) + (isBest && score ? L(' · 새 최고 기록!', ' · New best!') : '');
    $('#out').hidden = false; cover.hidden = false; $('#share').hidden = !score;
    $('#mk-go').textContent = L('다시 하기', 'Play again');
    showBest();
    $('#out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'});
  }
  function showBest() { $('#best').textContent = best ? L(`이 기기 최고 기록: ${best}점`, `Best on this device: ${best} points`) : ''; }

  $('#mk-go').addEventListener('click', start);
  $('#mk-quit').addEventListener('click', () => end('quit'));
  $('#mk-hint').addEventListener('click', () => {
    if (!running || !hints) return;
    const m = findMove(); if (!m) return;
    hints--; $('#mk-hint').textContent = L(`힌트 ${hints}`, `Hint ${hints}`); $('#mk-hint').disabled = !hints;
    a = {r: m.r0, c: m.c0}; b = {r: m.r1, c: m.c1}; paint(); box.classList.add('hint');
    live.textContent = L(`${m.r0 + 1}줄 ${m.c0 + 1}칸부터 ${m.r1 + 1}줄 ${m.c1 + 1}칸까지`, `Row ${m.r0 + 1} col ${m.c0 + 1} to row ${m.r1 + 1} col ${m.c1 + 1}`);
    setTimeout(() => { if (!dragging && !anchor) { a = b = null; paint(); } }, 1400);
    board.focus({preventScroll: true});
  });
  $('#share').addEventListener('click', () => T.share(L(`10 만들기 ${score}점 나왔어요. 저를 이길 수 있나요?`, `I scored ${score} in Make 10. Can you beat me?`)));
  deal(); paint(); showTime(); showBest();
})();
