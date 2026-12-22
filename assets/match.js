// 짝 맞추기: 카드를 두 장씩 뒤집어 같은 그림을 찾음.
// 랭킹 판(20장)은 서버가 판마다 섞고 한 장씩 뒤집을 때만 그림을 알려 줌 (뒤집은 횟수도 서버가 셈). 자유 플레이는 여기서 섞음
(function(){
  const {$, $$, L, toast} = T;
  const en = document.documentElement.lang === 'en';
  const KEY = 'maeiltool.match' + (en ? '.en' : ''), MKEY = 'maeiltool.match.mode', MIN_T = 15, DAILY_N = 20;
  const SIZES = {12: 3, 16: 4, 20: 4, 30: 5};   // 장 수: 가로 칸 수
  const boardEl = $('#mt'), wrap = $('#mt-wrap'), live = $('#mt-live'), timeEl = $('#mt-time');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) {}
  store.best = store.best || {};
  let mode = 'daily', g = null, running = false, last = 0, tick = 0, busy = false, shown = [], hideT = 0, combo = 0;
  try { mode = localStorage.getItem(MKEY) === 'free' ? 'free' : 'daily'; } catch (e) {}
  if (/[?&]m=daily\b/.test(location.search)) mode = 'daily';
  const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  const fmtScore = s => L(`${Math.floor(s / 1000)}번 · ${fmt(s % 1000)}`, `${Math.floor(s / 1000)} tries · ${fmt(s % 1000)}`);
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };

  // ---- 카드 그림 15가지 (직접 그린 단순한 모양, 모양과 색이 모두 달라 색을 구분하기 어려워도 찾을 수 있음) ----
  const star = (cx, cy, R, r) => Array.from({length: 10}, (_, k) => { const a = -Math.PI / 2 + k * Math.PI / 5, d = k % 2 ? r : R; return `${(cx + d * Math.cos(a)).toFixed(1)},${(cy + d * Math.sin(a)).toFixed(1)}`; }).join(' ');
  const ART = [
    ['#FB7185', '하트', 'heart', '<path d="M20 33C8 25 4.5 18 7.5 12.5 10.5 7.5 17 7.5 20 12.5 23 7.5 29.5 7.5 32.5 12.5 35.5 18 32 25 20 33z"/>'],
    ['#FBBF24', '별', 'star', `<polygon points="${star(20, 21, 14, 6)}"/>`],
    ['#60A5FA', '물방울', 'drop', '<path d="M20 5c6 9.5 10.5 15 10.5 20.5a10.5 10.5 0 0 1-21 0C9.5 20 14 14.5 20 5z"/>'],
    ['#34D399', '나뭇잎', 'leaf', '<path d="M7 33C7 17 17 7 33 7c0 16-10 26-26 26z"/><path d="M9 31 25 15" stroke="#fff" stroke-width="2" stroke-linecap="round" fill="none"/>'],
    ['#A78BFA', '달', 'moon', '<path d="M25 6a14.5 14.5 0 1 0 9 25A11.5 11.5 0 1 1 25 6z"/>'],
    ['#FB923C', '해', 'sun', '<circle cx="20" cy="20" r="7.5"/>' + Array.from({length: 8}, (_, k) => { const a = k * Math.PI / 4, c = Math.cos(a), s = Math.sin(a); return `<path d="M${(20 + 11 * c).toFixed(1)} ${(20 + 11 * s).toFixed(1)}L${(20 + 15.5 * c).toFixed(1)} ${(20 + 15.5 * s).toFixed(1)}" stroke-width="3" stroke-linecap="round"/>`; }).join('')],
    ['#F472B6', '꽃', 'flower', Array.from({length: 5}, (_, k) => { const a = -Math.PI / 2 + k * 2 * Math.PI / 5; return `<circle cx="${(20 + 8 * Math.cos(a)).toFixed(1)}" cy="${(20 + 8 * Math.sin(a)).toFixed(1)}" r="6.2"/>`; }).join('') + '<circle cx="20" cy="20" r="4.6" fill="#FDE047"/>'],
    ['#2DD4BF', '세모', 'triangle', '<path d="M20 6 34 32H6z" stroke-linejoin="round" stroke-width="3"/>'],
    ['#3B82F6', '마름모', 'diamond', '<path d="M20 4 34 20 20 36 6 20z"/>'],
    ['#84CC16', '세잎', 'clover', '<circle cx="20" cy="12.5" r="6.5"/><circle cx="12.5" cy="23" r="6.5"/><circle cx="27.5" cy="23" r="6.5"/><path d="M20 22v13" stroke-width="3" stroke-linecap="round"/>'],
    ['#F87171', '사과', 'apple', '<path d="M20 13c-6-4-13-1-12 8 1 9 7 13 12 10 5 3 11-1 12-10 1-9-6-12-12-8z"/><path d="M20 13c0-4 2-6 5-7" stroke-width="2.4" stroke-linecap="round" fill="none"/><path d="M22 9c3-3 7-2 8 0-3 2-6 2-8 0z" fill="#34D399" stroke="none"/>'],
    ['#818CF8', '구름', 'cloud', '<path d="M11 30a7 7 0 0 1 .5-14 9.5 9.5 0 0 1 17.5-2.5A8.2 8.2 0 0 1 29.5 30z"/>'],
    ['#EAB308', '번개', 'bolt', '<path d="M23 4 9 23h10l-3 13 15-20H21z" stroke-linejoin="round"/>'],
    ['#22D3EE', '음표', 'note', '<circle cx="14" cy="29" r="5.5"/><path d="M18 29V8l13 4v6l-10-3" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" fill="none"/>'],
    ['#F43F5E', '고리', 'ring', '<circle cx="20" cy="20" r="11" fill="none" stroke-width="6.5"/>'],
  ];
  const face = k => { const a = ART[k % ART.length]; return `<svg viewBox="0 0 40 40" fill="${a[0]}" stroke="${a[0]}" stroke-width="0" aria-hidden="true">${a[3]}</svg>`; };
  const nameOf = k => en ? ART[k % ART.length][2] : ART[k % ART.length][1];

  // ---- 판 ----
  function shuffle(n) {
    const pick = [...ART.keys()], r = T.rng(crypto.getRandomValues(new Uint32Array(1))[0]);
    for (let i = pick.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [pick[i], pick[j]] = [pick[j], pick[i]]; }
    const f = pick.slice(0, n / 2).flatMap(k => [k, k]);
    for (let i = f.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [f[i], f[j]] = [f[j], f[i]]; }
    return f;
  }
  let cards = [];
  function build() {
    const n = g.n, cols = SIZES[n];
    boardEl.style.setProperty('--c', cols); boardEl.style.setProperty('--r', n / cols);
    wrap.style.setProperty('--c', cols); wrap.style.setProperty('--r', n / cols);
    cards = Array.from({length: n}, (_, i) => {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'mt-c'; b.dataset.i = i;
      b.innerHTML = '<span class="mt-in"><span class="mt-back" aria-hidden="true"></span><span class="mt-face"></span></span>';
      return b;
    });
    boardEl.replaceChildren(...cards);
    render();
  }
  function setCard(i) {
    const b = cards[i], f = g.face[i], up = g.got[i] !== undefined || shown.includes(i);
    b.classList.toggle('up', up); b.classList.toggle('got', g.got[i] !== undefined);
    if (up && f !== undefined && b.dataset.f !== String(f)) { b.querySelector('.mt-face').innerHTML = face(f); b.dataset.f = f; }
    b.setAttribute('aria-label', up && f !== undefined ? L(`${i + 1}번 카드, ${nameOf(f)}${g.got[i] !== undefined ? ', 맞춤' : ''}`, `Card ${i + 1}, ${nameOf(f)}${g.got[i] !== undefined ? ', matched' : ''}`) : L(`${i + 1}번 카드, 뒤집혀 있음`, `Card ${i + 1}, face down`));
    b.disabled = g.got[i] !== undefined || !running;
  }
  function render() {
    if (!g) return;
    cards.forEach((_, i) => setCard(i));
    const pairs = Object.keys(g.got).length / 2;
    $('#mt-moves').textContent = g.moves;
    $('#mt-pairs').textContent = L(`${pairs} / ${g.n / 2}쌍`, `${pairs} / ${g.n / 2} pairs`);
    $('#mt-bar').style.width = (pairs / (g.n / 2) * 100) + '%';
    timeEl.textContent = fmt(g.t);
    const B = n => store.best[n] ? L(`${store.best[n].m}번 · ${fmt(store.best[n].t)}`, `${store.best[n].m} tries · ${fmt(store.best[n].t)}`) : '-';
    T.rec([[L('오늘 랭킹 판 최고', "Today's best (ranked)"), store.today && store.today.day === T.kday() ? fmtScore(store.today.s) : '-'],
           ...Object.keys(SIZES).map(n => [L(`${n}장 최고 기록`, `${n} cards best`), B(n)]),
           [L('연속 참여', 'Streak'), (k => k.n ? L(`${k.n}일 (최고 ${k.best}일)`, `${k.n} day${k.n > 1 ? 's' : ''} (best ${k.best})`) : '-')(T.streakOf('match'))]]);
  }
  function cover() {
    const wait = !running && !(g && g.done);
    $('#mt-cover').hidden = !wait; wrap.classList.toggle('wait', wait);
    $('#mt-start').textContent = g && g.t > 0 ? L('이어서 하기', 'Continue') : mode === 'daily' ? L('랭킹 판 시작', 'Start ranked game') : L('시작하기', 'Start');
    $('#mt-cover-p').textContent = g && g.t > 0 ? L(`지금까지 ${g.moves}번 뒤집고 ${fmt(g.t)} 걸렸습니다`, `${g.moves} tries, ${fmt(g.t)} so far`)
      : mode === 'daily' ? L('20장으로 겨룹니다. 적게 뒤집을수록, 같으면 빠를수록 위입니다', '20 cards. Fewer tries rank higher, then faster time')
      : L('누르면 카드가 나오고 시간이 흐릅니다', 'Cards appear and the timer starts when you press Start');
  }
  function fresh(n, extra) { return Object.assign({n, face: {}, got: {}, moves: 0, t: 0, done: false}, extra); }
  function show() {
    running = false; shown = []; busy = false; clearTimeout(hideT); combo = 0;
    $('#mt-out').hidden = true; $('#mt-size-field').hidden = mode !== 'free';
    $('#mt-new').textContent = mode === 'daily' ? L('새 랭킹 판', 'New ranked game') : L('새 판', 'New game');
    if (mode === 'daily') {
      const d = store.daily;
      g = d && d.day === T.kday() ? d : fresh(DAILY_N, {day: T.kday(), blank: true});
    } else {
      if (!store.free || store.free.n !== store.size) { const f = shuffle(store.size); store.free = fresh(store.size, {all: f}); persist(); }
      g = store.free;
      g.all.forEach((f, i) => { if (g.got[i] !== undefined) g.face[i] = f; });
    }
    build(); cover();
    if (g.done) showDone(false);
  }
  async function api(body) {
    const r = await fetch('/api/mt', {method: 'POST', body: JSON.stringify(body)});
    if (!r.ok) throw 0;
    return r.json();
  }
  async function begin() {
    if (mode === 'daily') {
      $('#mt-start').disabled = true;
      try {
        if (g.tok && !g.blank) {   // 이어서: 서버에 남은 판 상태를 받아 맞춘 카드를 다시 보여 줌
          const s = await api({tok: g.tok});
          if (mode !== 'daily') return;   // 기다리는 사이 자유 플레이로 바꿨으면 그만둠
          if (s.gone) { toast(L('판이 오래되어 새 랭킹 판을 시작합니다', 'That game expired. Starting a new ranked game')); g.blank = true; }
          else { g.got = {}; g.face = {}; Object.entries(s.got).forEach(([k, f]) => { g.got[k] = f; g.face[k] = f; }); g.moves = s.moves; shown = s.open !== null ? [s.open] : []; if (s.open !== null) g.face[s.open] = s.of; }
        }
        if (g.blank || !g.tok) {
          const r = await fetch('/api/pz', {method: 'POST', body: JSON.stringify({g: 'match'})});
          const d = r.ok ? await r.json() : null;
          if (mode !== 'daily') return;
          if (!d || !d.tok) throw 0;
          g = store.daily = fresh(DAILY_N, {day: d.day, tok: d.tok});
          build();
        }
        persist();
      } catch (e) { toast(L('판을 받지 못했습니다. 잠시 뒤 다시 눌러 주세요', "Couldn't start the game. Please try again")); return; }
      finally { $('#mt-start').disabled = false; }
    }
    running = true; last = performance.now(); cover(); render();
    T.fitGame();
  }
  $('#mt-start').addEventListener('click', begin);

  // ---- 뒤집기 ----
  boardEl.addEventListener('click', e => { const b = e.target.closest('.mt-c'); if (b) flip(+b.dataset.i); });
  async function flip(i) {
    if (!running || g.done || busy || g.got[i] !== undefined || shown.includes(i) && shown.length === 1) return;
    if (shown.length === 2) { clearTimeout(hideT); hideNow(); }   // 틀린 두 장이 보이는 중에 다른 카드를 누르면 바로 덮고 넘어감
    if (shown.includes(i)) return;
    busy = true;
    let res; const was = g;
    try {
      if (mode === 'daily') res = await api({tok: g.tok, i});
      else {
        const f = g.all[i];
        if (!shown.length) res = {f};
        else { const a = shown[0], hit = g.all[a] === f; g.moves++; res = {f, m: +hit, moves: g.moves}; }
      }
    } catch (e) { busy = false; toast(L('연결이 잠시 끊겼습니다. 다시 눌러 주세요', 'Connection hiccup. Please tap again')); return; }
    if (g !== was) return;   // 답을 기다리는 사이 크기·모드를 바꿨으면 예전 판의 답은 버림
    busy = false;
    if (res.gone || res.e) { toast(L('판이 오래되어 새 랭킹 판을 시작합니다', 'That game expired. Starting a new ranked game')); store.daily = null; persist(); running = false; show(); return; }
    g.face[i] = res.f; shown.push(i);
    if (res.moves !== undefined) g.moves = res.moves;
    setCard(i);
    if (shown.length < 2) { say(i); return render(); }
    const [a, b2] = shown;
    if (res.m) {
      g.got[a] = g.face[a]; g.got[b2] = g.face[b2]; shown = []; combo++;
      render(); pop([a, b2]);
      live.textContent = L(`${nameOf(res.f)} 짝을 찾았습니다`, `Found the ${nameOf(res.f)} pair`);
      if (combo >= 2) bubble(L(`연속 ${combo}!`, `${combo} in a row!`));
      if (Object.keys(g.got).length === g.n) return win();
      persist();
    } else {
      combo = 0; render();
      live.textContent = L(`${nameOf(g.face[a])}, ${nameOf(res.f)}. 다릅니다`, `${nameOf(g.face[a])} and ${nameOf(res.f)}. No match`);
      hideT = setTimeout(hideNow, 900);
      persist();
    }
  }
  function hideNow() { const s = shown; shown = []; s.forEach(setCard); }
  function say(i) { live.textContent = nameOf(g.face[i]); }
  function pop(list) {
    if (calm || !T.fxOn()) return;
    list.forEach(i => cards[i].animate([{transform: 'scale(1)'}, {transform: 'scale(1.1)'}, {transform: 'scale(1)'}], {duration: 320, delay: 180, easing: 'ease-out'}));
  }
  function bubble(text) {
    if (calm || !T.fxOn()) return;
    const el = document.createElement('div'); el.className = 'mt-bubble'; el.textContent = text; wrap.appendChild(el);
    el.animate([{opacity: 0, transform: 'translate(-50%,8px)'}, {opacity: 1, transform: 'translate(-50%,0)', offset: .2}, {opacity: 1, offset: .75}, {opacity: 0, transform: 'translate(-50%,-10px)'}], {duration: 1100, easing: 'ease-out'}).onfinish = () => el.remove();
  }

  // ---- 끝 ----
  function win() {
    g.done = true; running = false; persist();
    let isBest = false;
    if (mode === 'free') {
      const b = store.best[g.n], t = Math.max(1, Math.round(g.t));
      isBest = !b || g.moves < b.m || (g.moves === b.m && t < b.t);
      if (isBest) store.best[g.n] = {m: g.moves, t};
    } else T.streak('match', g.day);
    persist(); render();
    if (!calm && T.fxOn()) setTimeout(() => T.confetti(), 250);
    showDone(isBest);
    if (mode === 'daily') submit();
  }
  function showDone(isBest) {
    const daily = mode === 'daily';
    $('#mt-k').textContent = daily ? L('랭킹 판 완성!', 'Ranked game cleared!') : L(`${g.n}장 완성!`, `${g.n} cards cleared!`);
    $('#mt-big').textContent = L(`${g.moves}번 · ${fmt(g.t)}`, `${g.moves} tries · ${fmt(g.t)}`);
    const k = T.streakOf('match'), perfect = g.n / 2;
    $('#mt-sub').textContent = daily ? [L(`가장 적게 하면 ${perfect}번입니다`, `The minimum is ${perfect} tries`), k.n >= 2 ? T.streakText(k.n) : ''].filter(Boolean).join(' · ')
      : isBest ? L('이 크기 최고 기록!', 'Best for this size!') : store.best[g.n] ? L(`최고 ${store.best[g.n].m}번 · ${fmt(store.best[g.n].t)}`, `Best ${store.best[g.n].m} tries · ${fmt(store.best[g.n].t)}`) : '';
    $('#mt-again').textContent = daily ? L('한 번 더 (최고 기록만 남음)', 'Play again (best counts)') : L('새 판', 'New game');
    $('#mt-out').hidden = false;
    setTimeout(() => $('#mt-out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}), 60);
  }
  async function restart() {
    if (g && !g.done && g.moves > 0 && !await T.ask(L('지금 판을 그만두고 새로 섞을까요?', 'Quit this game and shuffle a new one?'), L('새로 섞기', 'Shuffle'), L('계속 하기', 'Keep playing'))) return;
    if (mode === 'daily') { store.daily = null; persist(); show(); begin(); }
    else { store.free = null; persist(); show(); begin(); }
  }
  $('#mt-again').addEventListener('click', restart);
  $('#mt-new').addEventListener('click', restart);
  function setMode(m) {
    if (m === mode) return;
    mode = m; modeSeg.set(m);
    try { localStorage.setItem(MKEY, m); } catch (e) {}
    show();
  }
  const modeSeg = T.seg($('#mt-mode'), v => setMode(v));
  modeSeg.set(mode);
  store.size = SIZES[store.size] ? store.size : 16;
  const sizeSeg = T.seg($('#mt-size'), async v => {
    const n = +v; if (n === store.size) return;
    if (g && !g.done && g.moves > 0 && !await T.ask(L(`${n}장으로 바꿀까요? 지금 판은 사라집니다.`, `Switch to ${n} cards? This game will be lost.`), L('바꾸기', 'Switch'), L('계속 하기', 'Keep playing'))) { sizeSeg.set(String(store.size)); return; }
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

  // ---- 랭킹 ----
  const rank = T.rankBoard('mt', {
    g: () => 'match', fmt: fmtScore, streak: 'match',
    title: d => L(`오늘의 랭킹${d ? ` (${d})` : ''}`, `Today's ranking${d ? ` (${d})` : ''}`),
    empty: () => L('아직 아무도 없습니다. 랭킹 판을 끝내면 1위로 올라갑니다', 'No scores yet. Finish a ranked game to take #1'),
    onName: () => { const d = store.daily; if (d && d.done && d.pend) submit(); else rank.load(); }});
  async function submit() {
    const d = store.daily;
    if (!d || !d.done || !d.tok || d.ranked || d.day !== T.kday()) return;
    if (d.t < MIN_T) { toast(L('너무 빨리 끝나 랭킹에 넣지 않았습니다', 'Too fast to be ranked')); return; }
    const name = T.nick();
    if (!name) { d.pend = true; persist(); rank.openNick(); toast(L('닉네임을 정하면 오늘의 랭킹에 올라갑니다', "Set a name to join today's ranking")); return; }
    d.pend = false;
    try {
      const r = await fetch('/api/pz', {method: 'POST', body: JSON.stringify({g: 'match', tok: d.tok, t: Math.floor(d.t), name, d: T.dev()})});
      const res = await r.json().catch(() => ({}));
      if (r.ok && res.top) {
        d.ranked = true;
        if (!store.today || store.today.day !== d.day || res.s < store.today.s) store.today = {day: d.day, s: res.s};
        persist(); rank.show(res); render(); ch.sign(res.s);
        if (res.me) toast(L(`오늘의 랭킹 ${res.me.rank}위입니다`, `You're #${res.me.rank} today`));
      }
      else if (res.old) toast(L('자정이 지나 어제 판은 랭킹에 넣지 않았습니다', "Past midnight, so yesterday's game was not ranked"));
      else if (r.status === 400 && res.e === 'name') { d.pend = true; persist(); rank.openNick(T.nameErr(res.why)); }
      else if (r.status === 400) toast(L('기록을 확인하지 못해 랭킹에 올리지 못했습니다', "We couldn't verify this, so it was not ranked"));
      else throw 0;
    } catch (e) { d.pend = true; persist(); }
  }
  const ch = T.challenge({kind: () => 'match', fmt: fmtScore, low: true, box: $('#mt-vs'),
    banner: v => L(`친구가 짝 맞추기 20장을 ${fmtScore(v)}에 끝냈습니다. 이겨 보세요!`, `Your friend cleared 20 cards in ${fmtScore(v)}. Can you beat it?`),
    onRival: () => { if (mode !== 'daily' && !(g && g.moves > 0 && !g.done)) setMode('daily'); }});
  rank.load();
  show();
  if (store.daily && store.daily.done && store.daily.pend && T.nick()) submit();
  $('#mt-share').addEventListener('click', () => {
    const daily = mode === 'daily', s = daily && store.daily && store.daily.ranked && store.today ? store.today.s : -1;
    ch.share(daily ? L(`오늘의 짝 맞추기를 ${g.moves}번 만에 ${fmt(g.t)}에 끝냈어요!`, `I cleared today's Memory Match in ${g.moves} tries, ${fmt(g.t)}!`)
      : L(`짝 맞추기 ${g.n}장을 ${g.moves}번 만에 ${fmt(g.t)}에 끝냈어요!`, `I cleared ${g.n} cards in ${g.moves} tries, ${fmt(g.t)}!`), s);
  });
  $('#mt-card').addEventListener('click', () => {
    const daily = mode === 'daily', d = rank.get(), me = daily && d && d.me, st = daily ? T.streakText(T.streakOf('match').n) : '';
    T.card({icon: 'match', color: '#BE185D', file: 'memory-match', title: daily ? L('짝 맞추기 랭킹 판', 'Memory match, ranked') : L(`짝 맞추기 ${g.n}장`, `Memory match, ${g.n} cards`),
      when: (k => L(`${+k.slice(4, 6)}월 ${+k.slice(6)}일`, `${k.slice(0, 4)}-${k.slice(4, 6)}-${k.slice(6)}`))(T.kday()), big: L(`${g.moves}번`, `${g.moves} tries`),
      sub: [me ? L(`오늘의 랭킹 ${me.rank}위`, `#${me.rank} today`) : '', st].filter(Boolean).join(' · '),
      line: L(`${fmt(g.t)} 걸림`, `Time ${fmt(g.t)}`), text: L(`짝 맞추기를 ${g.moves}번 만에 끝냈어요!`, `I cleared memory match in ${g.moves} tries!`)});
  });
})();
