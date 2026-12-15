// 타이머·스톱워치
(function(){
  const {$, seg, L} = T;
  const disp = $('#disp'), start = $('#start'), reset = $('#reset'), mm = $('#mm'), ss = $('#ss'), laps = $('#laps');
  const mode = seg($('#tmode'), () => { stop(); sync(); });
  let total = 0, left = 0, t0 = 0, acc = 0, raf = 0, running = false, wake = null, beepT = null, bgI = 0;
  // 뽀모도로: 25분 집중 → 5분 휴식을 저절로 이어 감. 집중 4번마다 15분 길게 쉼
  let phase = 0, round = 1;
  const pomo = $('#pomo'), isPm = () => mode.get() === 'pm';
  function pomoSet() {
    const brk = phase === 1, min = brk ? (round % 4 === 0 ? 15 : 5) : 25;
    total = left = min * 6e4; show(left);
    pomo.replaceChildren();
    const b = document.createElement('b'); b.textContent = brk ? L(`휴식 ${min}분`, `Break · ${min} min`) : L(`집중 ${round}회차 · 25분`, `Focus #${round} · 25 min`);
    pomo.append(b, ' ');
    if (brk) {
      const a = document.createElement('a'); a.href = L('/games/', '/en/games/'); a.target = '_blank'; a.rel = 'noopener';
      a.textContent = L('쉬는 동안 두뇌 게임 한 판', 'Play a quick puzzle');
      pomo.append(a, L(' (새 탭, 이 타이머는 계속 갑니다)', ' (new tab, this timer keeps going)'));
    } else pomo.append(L('끝나면 휴식이 저절로 시작됩니다', 'A break starts automatically'));
    pomo.classList.toggle('brk', brk);
  }
  const pad = n => String(n).padStart(2, '0');
  const show = ms => {
    const neg = ms < 0; ms = Math.abs(ms);
    const h = Math.floor(ms / 36e5), m = Math.floor(ms / 6e4) % 60, s = Math.floor(ms / 1e3) % 60, cs = Math.floor(ms / 10) % 100;
    const txt = (h ? h + ':' + pad(m) : pad(m)) + ':' + pad(s) + (mode.get() === 'sw' ? '.' + pad(cs) : '');
    disp.textContent = (neg ? '-' : '') + txt;
    document.title = running ? txt + ' · ' + (mode.get() === 'sw' ? L('스톱워치', 'Stopwatch') : isPm() ? (phase ? L('휴식', 'Break') : L('집중', 'Focus')) : L('타이머', 'Timer')) : document.title.replace(/^[\d:.\-]+ · .*$/, baseTitle);
  };
  const baseTitle = document.title;
  function setFromInput() { total = ((+mm.value || 0) * 60 + (+ss.value || 0)) * 1000; left = total; show(left); }
  function sync() {
    const sw = mode.get() === 'sw', pm = isPm();
    $('#f-set').hidden = sw || pm; $('#presets').hidden = sw || pm; $('#lap').hidden = !sw; pomo.hidden = !pm;
    laps.innerHTML = ''; acc = 0; disp.classList.remove('done');
    if (sw) show(0); else if (pm) { phase = 0; round = 1; pomoSet(); } else setFromInput();
    start.textContent = L('시작', 'Start');
  }
  async function lock() { try { wake = await navigator.wakeLock?.request('screen'); } catch (e) {} }
  function tick() {
    const now = performance.now();
    if (mode.get() === 'sw') show(acc + now - t0);
    else {
      left = total - (acc + now - t0);
      if (left <= 0) { left = 0; show(0); finish(); return; }
      show(left + 999);   // 남은 초를 올림 표시
    }
    raf = requestAnimationFrame(tick);
  }
  function go() {
    if (mode.get() === 'tm' && left <= 0) setFromInput();
    if (mode.get() === 'tm' && total <= 0) return;
    running = true; t0 = performance.now(); start.textContent = L('일시정지', 'Pause'); lock(); beepInit(); tick();
    // 다른 탭을 보는 동안에는 화면 그리기가 멈추므로 1초마다 따로 확인해 제때 알림
    clearInterval(bgI);
    if (mode.get() !== 'sw') bgI = setInterval(() => { if (running && document.hidden && total - (acc + performance.now() - t0) <= 0) { cancelAnimationFrame(raf); left = 0; show(0); finish(); } }, 1000);
  }
  function stop() {
    if (running) acc += performance.now() - t0;
    running = false; cancelAnimationFrame(raf); clearInterval(bgI); start.textContent = L('계속', 'Resume');
    wake?.release?.(); wake = null; clearInterval(beepT); beepT = null;
  }
  let ac = null;
  function beepInit() { try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); ac.resume(); } catch (e) {} }
  function beep() {
    if (!ac) return;
    const o = ac.createOscillator(), g = ac.createGain();
    o.frequency.value = 880; o.connect(g); g.connect(ac.destination);
    g.gain.setValueAtTime(0.0001, ac.currentTime); g.gain.exponentialRampToValueAtTime(0.4, ac.currentTime + 0.02);
    g.gain.exponentialRampToValueAtTime(0.0001, ac.currentTime + 0.4); o.start(); o.stop(ac.currentTime + 0.45);
  }
  function finish() {
    clearInterval(bgI);
    if (isPm()) {   // 다음 단계로 넘어가 바로 이어서 셈. 알림은 짧게
      running = false; acc = 0; beep(); setTimeout(beep, 500); setTimeout(beep, 1000); navigator.vibrate?.([200, 120, 200]);
      if (phase === 0) phase = 1; else { phase = 0; round++; }
      T.toast(phase ? L('집중 끝! 쉬는 시간입니다', 'Focus done. Take a break') : L('휴식 끝! 다시 집중합니다', 'Break over. Back to focus'));
      pomoSet(); go(); return;
    }
    running = false; acc = 0; disp.classList.add('done'); start.textContent = L('다시 시작', 'Restart');
    document.title = L('⏰ 시간 끝!', '⏰ Time is up!');
    beep(); let k = 0; beepT = setInterval(() => { beep(); if (++k > 8) { clearInterval(beepT); beepT = null; } }, 700);
    navigator.vibrate?.([300, 150, 300, 150, 300]);
    wake?.release?.(); wake = null;
  }
  start.addEventListener('click', () => {
    if (beepT) { clearInterval(beepT); beepT = null; }
    if (running) stop();
    else { if (disp.classList.contains('done')) { disp.classList.remove('done'); setFromInput(); acc = 0; } if (isPm() && left <= 0) pomoSet(); go(); }
  });
  reset.addEventListener('click', () => { stop(); acc = 0; sync(); document.title = baseTitle; });
  $('#lap').addEventListener('click', () => {
    if (!running) return;
    const li = document.createElement('li');
    li.append(Object.assign(document.createElement('span'), {textContent: `${L('랩', 'Lap')} ${laps.children.length + 1}`}), Object.assign(document.createElement('span'), {textContent: disp.textContent}));
    laps.prepend(li);
  });
  [mm, ss].forEach(e => e.addEventListener('input', () => { if (!running) { acc = 0; disp.classList.remove('done'); setFromInput(); start.textContent = L('시작', 'Start'); } }));
  document.querySelectorAll('[data-min]').forEach(b => b.addEventListener('click', () => {
    stop(); mm.value = b.dataset.min; ss.value = 0; acc = 0; disp.classList.remove('done'); setFromInput(); go();
  }));
  document.addEventListener('keydown', e => { if (e.code === 'Space' && !/INPUT|TEXTAREA|SELECT|BUTTON/.test(document.activeElement.tagName)) { e.preventDefault(); start.click(); } });
  if (new URLSearchParams(location.search).get('m') === 'pm') mode.set('pm');   // 마감 플래너의 '25분 집중 시작'에서 바로 뽀모도로로
  sync();
})();
