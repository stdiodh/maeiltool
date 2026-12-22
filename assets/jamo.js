// 오늘의 낱말 맞히기: 두 글자 낱말을 자모로 나눠 6번 안에 맞힘.
// split은 core/jamo.py의 split과 같은 규칙. 색은 서버(/api/jm)가 매기고 답은 맞히거나 기회를 다 쓴 뒤에만 받음
(function(){
  const {$, toast} = T;
  const KEY = 'maeiltool.jamo', TRIES = 6, MIN_T = 10;
  const CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';
  const JUNG = ['ㅏ', 'ㅐ', 'ㅑ', 'ㅒ', 'ㅓ', 'ㅔ', 'ㅕ', 'ㅖ', 'ㅗ', 'ㅗㅏ', 'ㅗㅐ', 'ㅗㅣ', 'ㅛ', 'ㅜ', 'ㅜㅓ', 'ㅜㅔ', 'ㅜㅣ', 'ㅠ', 'ㅡ', 'ㅡㅣ', 'ㅣ'];
  const JONG = ['', 'ㄱ', 'ㄲ', 'ㄱㅅ', 'ㄴ', 'ㄴㅈ', 'ㄴㅎ', 'ㄷ', 'ㄹ', 'ㄹㄱ', 'ㄹㅁ', 'ㄹㅂ', 'ㄹㅅ', 'ㄹㅌ', 'ㄹㅍ', 'ㄹㅎ', 'ㅁ', 'ㅂ', 'ㅂㅅ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ'];
  const KEYS = ['ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ', 'ㄲㄸㅃㅆㅉ', 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅛㅜㅠㅡㅣ'];
  const NAME = ['없음', '다른 자리', '맞음'], BOX = ['⬜', '🟨', '🟩'];
  // 글자 하나 → 자모들. 아직 짜는 중인 낱자(ㄱ, ㅏ)는 그대로 한 칸
  const split1 = ch => { const c = ch.charCodeAt(0) - 0xAC00; if (c < 0 || c >= 11172) return /[ㄱ-ㅣ]/.test(ch) ? [ch] : null;
    return [CHO[Math.floor(c / 588)], ...JUNG[Math.floor(c % 588 / 28)], ...JONG[c % 28]]; };
  const split = w => [...w].flatMap(ch => split1(ch) || []);
  const whole = w => w.length === 2 && [...w].every(ch => { const c = ch.charCodeAt(0) - 0xAC00; return c >= 0 && c < 11172; });

  const board = $('#jm'), wrap = $('#jm-wrap'), form = $('#jm-form'), inp = $('#jm-in'), err = $('#jm-err'), live = $('#jm-live'), timeEl = $('#jm-time');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) {}
  store.hist = store.hist || {};   // 날짜 → 맞힌 횟수 (못 맞히면 0)
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) {} };
  const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  const fmtScore = s => `${Math.floor(s / 1000)}번 · ${fmt(s % 1000)}`;
  const today = () => store.g && store.g.day === T.kday() ? store.g : null;
  let running = false, busy = false, last = 0, tick = 0;

  // ---- 판 그리기 ----
  function tile(j, c, i) {
    const s = document.createElement('span'); s.className = 'jm-t' + (c === undefined ? '' : ' c' + c); s.textContent = j || '';
    s.setAttribute('role', 'gridcell');
    if (j) s.setAttribute('aria-label', c === undefined ? j : `${i + 1}번째 ${j}, ${NAME[c]}`);
    return s;
  }
  function render(typing) {
    const g = today(), n = g ? g.n : 5;
    board.style.setProperty('--n', n);
    const rows = [];
    for (let r = 0; r < TRIES; r++) {
      const row = document.createElement('div'); row.className = 'jm-r'; row.setAttribute('role', 'row');
      const w = g && g.ws[r], cur = g && !g.done && r === g.ws.length ? split(typing || '') : null;
      const js = w ? split(w) : cur || [];
      if (w) row.setAttribute('aria-label', `${r + 1}번째 ${w}`);
      if (cur) row.classList.add('now');
      for (let i = 0; i < n; i++) row.append(tile(js[i], w ? g.cs[r][i] : undefined, i));
      if (cur && cur.length > n) row.classList.add('over');
      rows.push(row);
    }
    board.replaceChildren(...rows);
    $('#jm-tries').textContent = `${g ? g.ws.length : 0} / ${TRIES}`;
    timeEl.textContent = fmt(g ? g.t : 0);
    $('#jm-hint').textContent = g ? `오늘의 낱말은 두 글자, 자음·모음 ${g.n}칸입니다` : '';
    keys(g);
    const done = Object.values(store.hist), won = done.filter(x => x > 0);
    T.rec([['맞힌 날', done.length ? `${won.length}일 / ${done.length}일` : '-'],
           ['평균 횟수', won.length ? `${(won.reduce((a, b) => a + b, 0) / won.length).toFixed(1)}번` : '-'],
           ['연속 참여', (k => k.n ? `${k.n}일 (최고 ${k.best}일)` : '-')(T.streakOf('jamo'))]]);
  }
  function keys(g) {
    const best = {};   // 자모 → 가장 좋은 색
    if (g) g.ws.forEach((w, r) => split(w).forEach((j, i) => { best[j] = Math.max(best[j] ?? -1, g.cs[r][i]); }));
    $('#jm-keys').replaceChildren(...KEYS.map(line => {
      const d = document.createElement('div');
      d.append(...[...line].map(j => { const s = document.createElement('span'); s.textContent = j; if (best[j] !== undefined) { s.className = 'c' + best[j]; s.setAttribute('aria-label', `${j} ${NAME[best[j]]}`); } return s; }));
      return d;
    }));
  }
  function cover() {
    const g = today(), wait = !running && !(g && g.done);
    $('#jm-cover').hidden = !wait; wrap.classList.toggle('wait', wait);
    form.hidden = !running;
    $('#jm-start').textContent = g && g.ws.length ? '이어서 하기' : '시작하기';
    $('#jm-cover-p').textContent = g && g.ws.length ? `${g.ws.length}번 냈고 ${fmt(g.t)} 지났습니다` : '누르면 오늘의 낱말 칸 수가 나오고 시간이 흐릅니다';
  }

  // ---- 시작·내기 ----
  async function api(body) {
    const r = await fetch('/api/jm', {method: 'POST', body: JSON.stringify(body)});
    const d = await r.json().catch(() => null);
    if (!d) throw 0;
    return {ok: r.ok, status: r.status, d};
  }
  async function begin() {
    if (today() && today().done) return;
    if (!today()) {
      $('#jm-start').disabled = true;
      try {
        const {ok, d} = await api({});
        if (!ok || !d.tok) throw 0;
        store.g = {day: d.day, tok: d.tok, n: d.n, ws: [], cs: [], t: 0, done: false};
        store.y = {day: d.day, ...d.y}; persist();
      } catch (e) { toast('판을 받지 못했습니다. 잠시 뒤 다시 눌러 주세요'); return; }
      finally { $('#jm-start').disabled = false; }
    }
    running = true; last = performance.now(); cover(); render(); yesterday();
    T.fitGame(); inp.focus();
  }
  $('#jm-start').addEventListener('click', begin);
  inp.addEventListener('input', () => { err.textContent = ''; render(inp.value); });
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const g = today(); if (busy) return;
    if (!g) { toast('자정이 지나 새 낱말이 나왔습니다'); show(); return; }
    if (g.done) return;
    const w = inp.value.trim();
    if (!whole(w)) { err.textContent = '완성된 한글 두 글자를 적어 주세요 (예: 사과)'; return; }
    const n = split(w).length;
    if (n !== g.n) { err.textContent = `'${w}'는 자음·모음 ${n}칸입니다. ${g.n}칸인 낱말을 적어 주세요`; return; }
    if (g.ws.includes(w)) { err.textContent = `'${w}'는 이미 냈습니다`; return; }
    busy = true; form.querySelector('button').disabled = true;
    try {
      const {ok, d} = await api({tok: g.tok, ws: [...g.ws, w]});
      if (d.old) { toast('자정이 지나 새 낱말이 나왔습니다'); store.g = null; persist(); running = false; show(); return; }
      if (!ok) throw 0;
      g.ws.push(w); g.cs = d.c; inp.value = '';
      live.textContent = `${w}: ` + split(w).map((j, i) => `${j} ${NAME[d.c[d.c.length - 1][i]]}`).join(', ');
      if (d.ans) finish(d);
      else { persist(); render(); flip(g.ws.length - 1); }
    } catch (e) { toast('연결이 잠시 끊겼습니다. 다시 눌러 주세요'); }
    finally { busy = false; form.querySelector('button').disabled = false; }
  });
  function flip(r) {
    if (calm || !T.fxOn()) return;
    [...board.children[r].children].forEach((t, i) => t.animate([{transform: 'rotateX(90deg)'}, {transform: 'rotateX(0)'}], {duration: 260, delay: i * 70, easing: 'ease-out', fill: 'backwards'}));
  }

  // ---- 끝 ----
  function finish(d) {
    const g = today();
    g.done = true; g.win = d.win; g.ans = d.ans; running = false;
    store.hist[g.day] = d.win ? g.ws.length : 0;
    T.streak('jamo', g.day);
    persist(); cover(); render(); flip(g.ws.length - 1);
    if (d.win && !calm && T.fxOn()) setTimeout(() => T.confetti(), 500);
    showDone();
    if (d.win) submit();
  }
  function showDone() {
    const g = today(); if (!g || !g.done) return;
    $('#jm-k').textContent = g.win ? `${g.ws.length}번 만에 맞혔습니다!` : '아쉽게도 6번 안에 못 맞혔습니다';
    $('#jm-big').textContent = g.ans.w;
    const sub = $('#jm-sub'); sub.replaceChildren(Object.assign(document.createElement('span'), {textContent: g.ans.m}), document.createElement('br'),
      Object.assign(document.createElement('i'), {textContent: `예) ${g.ans.e}`}));
    $('#jm-out').hidden = false;
    setTimeout(() => $('#jm-out').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}), 60);
  }
  function yesterday() {
    const y = store.y, el = $('#jm-y');
    if (!y || y.day !== T.kday() || !y.w) { el.hidden = true; return; }
    el.replaceChildren(Object.assign(document.createElement('b'), {textContent: `어제의 낱말: ${y.w}`}), ` · ${y.m}`);
    el.hidden = false;
  }
  $('#jm-share').addEventListener('click', () => {
    const g = today(); if (!g || !g.done) return;
    const k = g.day;
    T.share(`오늘의 낱말 맞히기 ${+k.slice(4, 6)}월 ${+k.slice(6)}일 ${g.win ? g.ws.length : 'X'}/${TRIES}\n` + g.cs.map(r => r.map(c => BOX[c]).join('')).join('\n'));
  });

  // ---- 랭킹 ----
  const rank = T.rankBoard('jm', {
    g: () => 'jamo', fmt: fmtScore, streak: 'jamo',
    title: d => `오늘의 랭킹${d ? ` (${d})` : ''}`,
    empty: () => '아직 아무도 없습니다. 맞히면 1위로 올라갑니다',
    onName: () => { const g = today(); if (g && g.pend) submit(); else rank.load(); }});
  async function submit() {
    const g = today();
    if (!g || !g.win || g.ranked) return;
    if (g.t < MIN_T) { toast('너무 빨리 맞혀 랭킹에 넣지 않았습니다'); return; }
    const name = T.nick();
    if (!name) { g.pend = true; persist(); rank.openNick(); toast('닉네임을 정하면 오늘의 랭킹에 올라갑니다'); return; }
    g.pend = false;
    try {
      const {ok, status, d} = await api({tok: g.tok, ws: g.ws, t: Math.floor(g.t), name, d: T.dev()});
      if (ok && d.top) { g.ranked = true; persist(); rank.show(d); if (d.me) toast(`오늘의 랭킹 ${d.me.rank}위입니다`); }
      else if (d.old) toast('자정이 지나 어제 판은 랭킹에 넣지 않았습니다');
      else if (status === 400 && d.e === 'name') { g.pend = true; persist(); rank.openNick(T.nameErr(d.why)); }
      else if (status === 400) toast('기록을 확인하지 못해 랭킹에 올리지 못했습니다');
      else throw 0;
    } catch (e) { g.pend = true; persist(); }
  }

  function show() {
    running = false; $('#jm-out').hidden = true;
    render(); cover(); yesterday();
    if (today() && today().done) showDone();
  }
  setInterval(() => {
    const now = performance.now(), dt = (now - last) / 1000; last = now;
    const g = today();
    if (!g || g.done || !running || document.hidden || dt > 5) return;
    g.t += dt; timeEl.textContent = fmt(g.t);
    if (++tick % 10 === 0) persist();
  }, 1000);
  last = performance.now();
  addEventListener('pagehide', () => persist());
  rank.load();
  show();
  if (today() && today().pend && T.nick()) submit();
})();
