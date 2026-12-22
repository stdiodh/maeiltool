// 똑똑 타일: 4×4 판에서 20초 동안 칠해진 칸만 누름. 빈 칸을 누르면 바로 끝
// 오늘의 판: 서버가 준 씨앗으로 칠해진 칸 자리를 정하고(core/daily_games.tt_spawn와 같은 순서), 끝나면 누른 순서를 서버가 다시 눌러 확인 (tt_replay)
(function(){
  const {$, L, toast} = T;
  const N = 16, DARK = 3, SECS = 20, BEST = 'maeiltool.tiles.best', DAY = 'maeiltool.tiles.day';
  const board = $('#tt'), cells = [...board.querySelectorAll('.tt-c')], cover = $('#tt-cover'), live = $('#tt-live');
  const scoreEl = $('#tt-score'), timeEl = $('#tt-time'), bar = $('#tt-bar');
  let dark = [], R = null, day = null, moves = '', score = 0, t0 = 0, tEnd = 0, state = 'idle', best = 0, raf = 0;   // state: idle · ready(첫 칸 기다림) · run · over

  const cryptoR = () => { const u = new Uint32Array(1); crypto.getRandomValues(u); return u[0] / 4294967296; };
  function spawn(last) {
    const free = []; for (let i = 0; i < N; i++) if (!dark.includes(i) && i !== last) free.push(i);
    dark.push(free[Math.floor((R || cryptoR)() * free.length)]);
  }
  function draw() {
    cells.forEach((c, i) => { const on = dark.includes(i); c.classList.toggle('on', on); c.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    scoreEl.textContent = score;
  }
  function clock() {
    const left = state === 'run' ? Math.max(0, SECS - (performance.now() - t0) / 1000) : SECS;
    timeEl.textContent = left.toFixed(1);
    bar.style.transform = `scaleX(${left / SECS})`; bar.classList.toggle('low', left <= 5);
    if (state === 'run') { if (left <= 0) end('time'); else raf = requestAnimationFrame(clock); }
  }
  function records() {
    T.rec([[L('내 최고 기록', 'My best'), best ? `${best}칸` : '-'], [L('오늘의 판 내 최고', "Today's best"), dayBest(T.kday()) ? `${dayBest(T.kday())}칸` : '-']]);
  }

  const dayBest = k => { try { const x = JSON.parse(localStorage.getItem(DAY)); return x && x.day === k ? x.best : 0; } catch (e) { return 0; } };
  async function start() {
    if (state === 'loading') return;
    state = 'loading'; $('#tt-start').disabled = true;
    try { const d = await play.start(); day = {day: d.day, tok: d.tok, best: dayBest(d.day)}; R = T.rng(d.seed); }
    catch (e) { day = null; R = null; toast(L('오늘의 판을 받지 못해 연습 판으로 합니다. 랭킹에는 오르지 않습니다', "Couldn't load today's board. Practice only")); }
    $('#tt-start').disabled = false;
    dark = []; moves = ''; score = 0;
    for (let i = 0; i < DARK; i++) spawn(null);
    cells.forEach(c => c.classList.remove('miss', 'hit'));
    board.classList.remove('done');
    $('#tt-out').hidden = true; cover.hidden = true; state = 'ready';
    draw(); clock();
    live.textContent = L('칠해진 칸을 누르면 20초가 시작됩니다', 'Tap a dark tile to start the 20 seconds');
    // 판이 화면에서 잘려 있으면 바로(부드럽게 말고) 옮김: 움직이는 중에 누르면 엉뚱한 칸이 눌림
    const r = board.getBoundingClientRect(); if (r.top < 70 || r.bottom > innerHeight) board.scrollIntoView({block: 'center'});
  }
  function tap(i) {
    if (state !== 'ready' && state !== 'run') return;
    if (state === 'ready') { state = 'run'; t0 = performance.now(); raf = requestAnimationFrame(clock); }
    const c = cells[i];
    if (!dark.includes(i)) { c.classList.add('miss'); if (navigator.vibrate) try { navigator.vibrate([20, 40, 20]); } catch (e) {} end('miss'); return; }
    dark.splice(dark.indexOf(i), 1); spawn(i); moves += String.fromCharCode(65 + i); score++;
    c.classList.remove('hit'); void c.offsetWidth; c.classList.add('hit');
    draw();
    if (navigator.vibrate) try { navigator.vibrate(4); } catch (e) {}
  }
  function end(why) {
    if (state !== 'run') return;
    cancelAnimationFrame(raf);
    const secs = Math.min(SECS, (performance.now() - t0) / 1000);
    tEnd = performance.now(); state = 'over'; board.classList.add('done'); clock();
    if (why === 'time') { timeEl.textContent = '0.0'; bar.style.transform = 'scaleX(0)'; }
    const isBest = score > best;
    if (isBest) { best = score; try { localStorage.setItem(BEST, best); } catch (e) {} }
    if (day && score > day.best) { day.best = score; try { localStorage.setItem(DAY, JSON.stringify({day: day.day, best: score})); } catch (e) {} }
    $('#tt-k').textContent = why === 'time' ? L('20초 끝', "Time's up") : L('빈 칸을 눌러 끝났습니다', 'You tapped a light tile');
    $('#tt-big').textContent = `${score}칸`;
    $('#tt-sub').textContent = score ? `1초에 ${(score / Math.max(secs, 1)).toFixed(1)}칸` + (isBest ? ' · 새 최고 기록!' : '') : '첫 칸부터 천천히 다시 해 보세요';
    $('#tt-out').hidden = false; records();
    if (isBest && score >= 10) setTimeout(() => T.confetti(), 200);
    live.textContent = `${score}칸을 눌렀습니다`;
    if (day && score) play.send({tok: day.tok, moves});
    else if (!day && score) toast(L('연습 판이라 랭킹에는 오르지 않았습니다', 'Practice game, not ranked'));
    // 끝난 직후 잘못 누른 손가락이 '다시 하기'를 누르지 않게 잠깐 뒤에 옮김
    setTimeout(() => { $('#tt-out').scrollIntoView({block: 'nearest', behavior: 'smooth'}); $('#tt-again').focus({preventScroll: true}); }, 400);
  }

  // 누르는 순간 반응 (손을 떼기 전). 키보드는 click(detail 0)으로
  board.addEventListener('pointerdown', e => { const c = e.target.closest('.tt-c'); if (!c) return; e.preventDefault(); tap(+c.dataset.i); });
  board.addEventListener('click', e => { const c = e.target.closest('.tt-c'); if (c && e.detail === 0) tap(+c.dataset.i); });
  board.addEventListener('contextmenu', e => e.preventDefault());
  $('#tt-start').addEventListener('click', start);
  $('#tt-again').addEventListener('click', () => { if (performance.now() - tEnd > 600) start(); });
  $('#tt-share').addEventListener('click', () => T.share(day ? `오늘의 똑똑 타일 ${score}칸! 같은 판으로 이겨 보세요` : `똑똑 타일 20초에 ${score}칸! 이길 수 있나요?`));

  const play = T.playDaily('tt', 'tiles', {
    fmt: v => `${v}칸`,
    title: d => `오늘의 랭킹${d ? ` (${d})` : ''}`,
    empty: () => '아직 아무도 없습니다. 한 판 끝내면 1위로 올라갑니다'});
  try { best = +localStorage.getItem(BEST) || 0; } catch (e) {}
  $('#tt-cover-p').textContent = '칠해진 칸만 누르세요. 빈 칸을 누르면 끝입니다';
  for (let i = 0; i < DARK; i++) spawn(null);   // 덮개 뒤로 보이는 판 모양 (연습용 난수, 시작하면 오늘의 판으로 바뀜)
  draw(); clock(); records();
})();
