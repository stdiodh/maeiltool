// 반응속도 테스트: 초록색이 되면 누르기, 5번 평균
(function(){
  const {$, $$, L, toast} = T;
  const pad = $('#pad'), tt = $('#rx-t'), ts = $('#rx-s'), dots = $$('#dots li'), out = $('#out');
  const KEY = 'maeiltool.reaction', N = 5;
  let state = 'idle', times = [], timer = 0, goAt = 0, best = 0, lockUntil = 0;
  try { best = +localStorage.getItem(KEY) || 0; } catch (e) {}
  const grade = ms => ms < 200 ? L('번개 ⚡', 'Lightning ⚡') : ms < 250 ? L('아주 빠름', 'Very fast') : ms < 300 ? L('빠름', 'Fast') : ms < 350 ? L('보통', 'Average') : L('느긋함', 'Relaxed');
  const showBest = () => { $('#best').textContent = best ? L(`이 기기 최고 평균: ${best}ms`, `Best average on this device: ${best}ms`) : ''; };
  // 친구가 보낸 도전장 (?r=268)
  const vs = Math.round(+new URLSearchParams(location.search).get('r'));
  const rival = vs >= 80 && vs <= 2000 ? vs : 0;
  if (rival) { $('#vs').hidden = false; $('#vs').textContent = L(`친구 기록 ${rival}ms – 이겨 보세요!`, `Your friend scored ${rival}ms. Can you beat it?`); }

  function set(s, t, sub) { state = s; pad.dataset.s = s; tt.textContent = t; ts.textContent = sub || ''; }
  function paintDots() { dots.forEach((d, i) => { d.className = i < times.length ? 'on' : ''; d.textContent = times[i] ? times[i] : ''; }); }
  function arm() {
    set('wait', L('기다리세요…', 'Wait…'), L('초록색이 되면 누르세요', 'Tap when it turns green'));
    clearTimeout(timer);
    timer = setTimeout(() => { set('go', L('지금!', 'Now!')); goAt = performance.now(); }, 1000 + Math.random() * 3000);
  }
  function finish() {
    const avg = Math.round(times.reduce((a, b) => a + b, 0) / N), fast = Math.min(...times);
    set('done', `${avg}ms`, L('눌러서 다시 하기', 'Tap to play again'));
    lockUntil = performance.now() + 900;   // 마지막 판 직후 연달아 누른 손가락에 결과가 사라지지 않게
    out.hidden = false;
    $('#big').textContent = `${avg}ms`;
    $('#sub').textContent = grade(avg) + (rival ? ' · ' + (avg < rival ? L(`친구보다 ${rival - avg}ms 빠릅니다 🎉`, `${rival - avg}ms faster than your friend 🎉`) : avg === rival ? L('친구와 동점입니다', 'Tied with your friend') : L(`친구보다 ${avg - rival}ms 느립니다`, `${avg - rival}ms slower than your friend`)) : '');
    const rows = [[L('가장 빠른 판', 'Fastest'), fast + 'ms'], [L('가장 느린 판', 'Slowest'), Math.max(...times) + 'ms']];
    const isBest = !best || avg < best;
    if (isBest) { best = avg; try { localStorage.setItem(KEY, best); } catch (e) {} }
    rows.push([L('최고 기록', 'Best'), isBest ? L(`${best}ms (새 기록!)`, `${best}ms (new!)`) : best + 'ms']);
    $('#lines').replaceChildren(...rows.map(([k, v]) => { const d = document.createElement('div'); d.className = 'line'; d.append(Object.assign(document.createElement('span'), {textContent: k}), Object.assign(document.createElement('b'), {textContent: v})); return d; }));
    $('#again').hidden = $('#share').hidden = false;
    showBest();
  }
  function press() {
    if (performance.now() < lockUntil) return;
    if (state === 'idle' || state === 'done') { if (state === 'done') { times = []; paintDots(); out.hidden = true; } arm(); }
    else if (state === 'wait') { clearTimeout(timer); set('early', L('너무 빨랐습니다', 'Too soon!'), L('눌러서 이 판 다시 하기', 'Tap to retry this round')); }
    else if (state === 'early') arm();
    else if (state === 'go') {
      const ms = Math.round(performance.now() - goAt);
      times.push(ms); paintDots();
      if (times.length >= N) finish();
      else set('wait-next', `${ms}ms`, L(`${times.length}/${N} · 눌러서 다음 판`, `${times.length}/${N} · Tap for next`));
    }
    else if (state === 'wait-next') arm();
  }
  // 손가락이 닿는 순간을 재기 위해 click 대신 pointerdown
  pad.addEventListener('pointerdown', e => { if (e.button === 0) { e.preventDefault(); press(); } });
  pad.addEventListener('keydown', e => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); press(); } });
  pad.addEventListener('click', e => { if (e.detail === 0) return; e.preventDefault(); });   // pointerdown에서 이미 처리
  document.addEventListener('keydown', e => {
    if (e.code === 'Space' && !e.repeat && document.activeElement !== pad && !/INPUT|TEXTAREA|SELECT|BUTTON|A/.test(document.activeElement.tagName)) { e.preventDefault(); press(); }
  });
  $('#again').addEventListener('click', () => { times = []; paintDots(); out.hidden = true; set('idle', L('눌러서 시작', 'Tap to start'), L('초록색으로 바뀌면 최대한 빨리 누르세요', 'Tap as fast as you can when it turns green')); pad.focus(); });
  $('#share').addEventListener('click', () => {
    const avg = parseInt($('#big').textContent);
    history.replaceState(null, '', location.pathname + '?r=' + avg);
    T.share(L(`반응속도 평균 ${avg}ms 나왔어요. 저를 이길 수 있나요?`, `My reaction time is ${avg}ms. Can you beat me?`));
  });
  showBest();
})();
