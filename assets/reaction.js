// 반응속도 테스트: 초록색이 되면 누르기, 5번 평균
(function(){
  const {$, $$, L, toast} = T;
  const pad = $('#pad'), tt = $('#rx-t'), ts = $('#rx-s'), dots = $$('#dots li'), out = $('#out');
  const KEY = 'maeiltool.reaction', N = 5;
  let state = 'idle', times = [], timer = 0, goAt = 0, best = 0, lockUntil = 0;
  try { best = +localStorage.getItem(KEY) || 0; } catch (e) {}
  const grade = ms => ms < 200 ? L('번개 ⚡', 'Lightning ⚡') : ms < 250 ? L('아주 빠름', 'Very fast') : ms < 300 ? L('빠름', 'Fast') : ms < 350 ? L('보통', 'Average') : L('느긋함', 'Relaxed');
  const showBest = () => { $('#best').textContent = best ? L(`이 기기 최고 평균: ${best}ms`, `Best average on this device: ${best}ms`) : ''; };
  // 친구가 보낸 도전장 (?c=서버가 서명한 기록). 주소의 숫자를 고치면 서명이 맞지 않아 기록을 보여 주지 않음
  let rival = 0, token = '';
  const qs = new URLSearchParams(location.search), sent = qs.get('c');
  const badLink = () => { $('#vs').hidden = false; $('#vs').textContent = L('기록을 확인할 수 없는 도전 링크입니다. 직접 해 보세요!', "This challenge link can't be verified. Give it a try yourself!"); };
  if (sent) {
    fetch('/api/challenge?k=reaction&c=' + encodeURIComponent(sent.slice(0, 64)))
      .then(r => r.ok ? r.json() : null)
      .then(d => {
        if (!d || !d.v) return badLink();
        rival = d.v; $('#vs').hidden = false;
        $('#vs').textContent = L(`친구 기록 ${rival}ms – 이겨 보세요!`, `Your friend scored ${rival}ms. Can you beat it?`);
      }).catch(() => {});
  } else if (qs.has('r')) badLink();   // 예전 형식(?r=숫자)은 고쳐 쓸 수 있어 믿지 않음
  // 내 기록에 서명을 미리 받아 둠 (공유 버튼을 누르는 순간 바로 공유 창이 뜨도록)
  const sign = avg => { token = ''; fetch('/api/challenge', {method: 'POST', body: JSON.stringify({k: 'reaction', v: avg})})
    .then(r => r.ok ? r.json() : null).then(d => { if (d && d.c && parseInt(d.c) === avg) token = d.c; }).catch(() => {}); };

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
    if (avg >= 80 && avg <= 2000) sign(avg);
    if (tok) { T.streak('reaction', T.kday()); pend = {tok, times: times.slice()}; tok = ''; submit(); }
    showBest();
  }
  function press() {
    if (performance.now() < lockUntil) return;
    if (state === 'idle' || state === 'done') { if (state === 'done') { times = []; paintDots(); out.hidden = true; } getTok(); arm(); }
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
  // 기다리는 중에 다른 탭·앱으로 가면 그 판은 다시 (돌아와서 누른 시간이 기록되지 않게)
  document.addEventListener('visibilitychange', () => { if (document.hidden && (state === 'wait' || state === 'go')) { clearTimeout(timer); set('early', L('잠시 멈췄습니다', 'Paused'), L('눌러서 이 판 다시 하기', 'Tap to retry this round')); } });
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
    history.replaceState(null, '', location.pathname + (token && parseInt(token) === avg ? '?c=' + token : ''));   // 서명을 못 받았으면 기록 없이 페이지만 공유
    T.share(L(`반응속도 평균 ${avg}ms 나왔어요. 저를 이길 수 있나요?`, `My reaction time is ${avg}ms. Can you beat me?`));
  });
  showBest();
  // ---- 오늘의 랭킹: 첫 판을 시작할 때 시작 표를 받고, 5판을 마치면 판마다의 ms를 보냄 (평균은 서버가 계산) ----
  let tok = '', pend = null;
  const getTok = () => { tok = ''; fetch('/api/rx', {method: 'POST', body: '{}'}).then(r => r.ok ? r.json() : null).then(d => { if (d && d.tok) tok = d.tok; }).catch(() => {}); };
  const rank = T.rankBoard('rx', {g: () => 'reaction', fmt: v => `${v}ms`, streak: 'reaction',
    title: d => L(`오늘의 반응속도 랭킹${d ? ` (${d})` : ''}`, `Today's reaction ranking${d ? ` (${d})` : ''}`),
    empty: () => L('아직 아무도 없습니다. 5번을 다 재면 1위로 올라갑니다', 'No times yet. Finish all 5 rounds to take #1'),
    onName: () => pend ? submit() : rank.load()});
  rank.load();
  async function submit() {
    if (!pend) return;
    const name = T.nick();
    if (!name) { rank.openNick(); toast(L('닉네임을 정하면 오늘의 랭킹에 올라갑니다', "Set a name to join today's ranking")); return; }
    try {
      const r = await fetch('/api/rx', {method: 'POST', body: JSON.stringify({...pend, name, d: T.dev()})});
      const d = await r.json().catch(() => ({}));
      if (r.ok && d.top) { pend = null; rank.show(d); T.streak('reaction', d.day); if (d.me) toast(L(`오늘의 랭킹 ${d.me.rank}위입니다`, `You're #${d.me.rank} today`)); }
      else if (r.status === 400 && d.e === 'name') rank.openNick(T.nameErr(d.why));
      else if (r.status === 400 || d.old) pend = null;
      else throw 0;
    } catch (e) { toast(L('랭킹에 올리지 못했습니다. 닉네임 저장을 다시 누르면 다시 올립니다', "Couldn't submit. Save your name again to retry")); }
  }
  // 결과 이미지: 5번 평균과 등급
  $('#card').addEventListener('click', () => { const avg = parseInt($('#big').textContent);
    T.card({icon: 'reaction', color: '#B91C1C', file: 'reaction', title: L('반응속도 테스트', 'Reaction time test'), when: (d => L(`${+d.slice(4, 6)}월 ${+d.slice(6)}일`, `${d.slice(0, 4)}-${d.slice(4, 6)}-${d.slice(6)}`))(T.kday()),
      big: `${avg}ms`, sub: L('5번 평균 · ', 'Average of 5 · ') + grade(avg).replace(/ ?⚡/, ''), line: best ? L(`이 기기 최고 ${best}ms`, `Best on this device: ${best}ms`) : '',
      text: L(`반응속도 평균 ${avg}ms 나왔어요. 저를 이길 수 있나요?`, `My reaction time is ${avg}ms. Can you beat me?`)}); });
})();
