// 색 정렬: 병을 눌러 맨 위 공을 옮기고, 병마다 한 가지 색만 모이면 단계 완료. 시간 제한 없음
(function(){
  const {$, L, toast} = T;
  const CAP = 4, en = document.documentElement.lang === 'en';
  const KEY = 'maeiltool.sort' + (en ? '.en' : ''), DKEY = KEY + '.day', MKEY = 'maeiltool.sort.mode';
  // 색이 비슷해 보이지 않게 고른 12색 (어두운 화면에서도 구분되게 채도 높은 값) + 색 이름
  const COLORS = ['#EF4444', '#3B82F6', '#22C55E', '#F59E0B', '#A855F7', '#EC4899', '#14B8A6', '#F97316', '#64748B', '#84CC16', '#0EA5E9', '#92400E'];
  const NAMES = en ? ['red', 'blue', 'green', 'yellow', 'purple', 'pink', 'teal', 'orange', 'gray', 'lime', 'sky', 'brown']
                   : ['빨강', '파랑', '초록', '노랑', '보라', '분홍', '청록', '주황', '회색', '연두', '하늘', '갈색'];
  const SHAPES = ['●', '■', '▲', '◆', '★', '♥', '✚', '⬟', '▼', '◐', '✱', '⬢'];
  const box = $('#st'), lvEl = $('#st-level'), movesEl = $('#st-moves'), live = $('#st-live');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let save = {level: 1, shapes: false};
  try { Object.assign(save, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) {}
  let tubes = [], start = [], hist = [], sel = -1, moves = 0, extra = false, done = false;
  // 오늘의 판: 서버가 정한 같은 병 배치, 적게 옮길수록 위. day = {day, board, tok, log, best, sent}. log는 서버가 다시 둘 수 (daily_games.st_replay)
  let mode = 'daily', day = null, busy = false;
  const daily = () => mode === 'daily' && day;
  const EXTRA_COST = 5;
  const lvLab = lvEl.previousElementSibling;
  const colors = () => new Set(start.flat()).size;
  let flog = '';   // 자유 플레이 이번 단계에 둔 수 (깨면 서버가 다시 두어 단계 랭킹에 올림)
  const lg = x => { if (daily()) day.log += x; else flog += x; };

  // 단계마다 같은 판이 나오게 하는 난수 (친구와 같은 단계를 비교할 수 있게)
  const prng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const colorsFor = lv => Math.min(12, 3 + Math.floor((lv - 1) / 2));
  const empties = () => 2;   // 빈 병 2개 (막히면 '빈 병 추가'로 하나 더)

  const top = t => t[t.length - 1];
  const run = t => { let n = 0; for (let i = t.length - 1; i >= 0 && t[i] === top(t); i--) n++; return n; };
  const can = (T_, a, b) => a !== b && T_[a].length && T_[b].length < CAP && (!T_[b].length || top(T_[b]) === top(T_[a]));
  const solvedTube = t => !t.length || (t.length === CAP && t.every(x => x === t[0]));
  // 풀 수 있는 판인지 확인 (깊이 우선 탐색, 노드 수 제한)
  function solvable(T0) {
    const seen = new Set(); let nodes = 0;
    const key = T_ => T_.map(t => t.join(',')).sort().join('|');
    const dfs = T_ => {
      if (T_.every(solvedTube)) return true;
      if (++nodes > 40000) return false;
      const k = key(T_); if (seen.has(k)) return false; seen.add(k);
      for (let a = 0; a < T_.length; a++) {
        if (!T_[a].length || solvedTube(T_[a])) continue;
        const r = run(T_[a]);
        for (let b = 0; b < T_.length; b++) {
          if (!can(T_, a, b)) continue;
          if (!T_[b].length && r === T_[a].length) continue;   // 한 색뿐인 병을 빈 병으로 옮기는 건 의미 없음
          const n = Math.min(r, CAP - T_[b].length);
          const nx = T_.map(t => t.slice());
          nx[b].push(...nx[a].splice(nx[a].length - n, n));
          if (dfs(nx)) return true;
        }
      }
      return false;
    };
    return dfs(T0);
  }
  // 판은 단계마다 새로 무작위로 섞음 (예전엔 단계 번호로만 섞어 모두 같은 판). 섞은 값은 저장해 두어 새로 고침해도 같은 판이 이어짐
  function make(lv, seed) {
    const k = colorsFor(lv);
    for (let v = 0; v < 50; v++) {
      const r = prng(seed + v * 104729);
      const balls = []; for (let c = 0; c < k; c++) for (let i = 0; i < CAP; i++) balls.push(c);
      for (let i = balls.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [balls[i], balls[j]] = [balls[j], balls[i]]; }
      const T_ = []; for (let c = 0; c < k; c++) T_.push(balls.slice(c * CAP, c * CAP + CAP));
      if (T_.some(solvedTube)) continue;   // 처음부터 다 맞춰진 병은 없게
      for (let e = 0; e < empties(lv); e++) T_.push([]);
      if (solvable(T_)) return T_;
    }
    const T_ = []; for (let c = 0; c < k; c++) T_.push([c, c, c, c]); T_.push([], []); return T_;   // 만약을 위한 예비
  }

  function label(i) {
    const t = tubes[i];
    return L(`${i + 1}번 병: `, `Tube ${i + 1}: `) + (t.length ? t.map(c => NAMES[c]).join(', ') + L(' (오른쪽이 맨 위)', ' (last is on top)') : L('비어 있음', 'empty')) + (sel === i ? L(', 집어 든 상태', ', picked up') : '');
  }
  function render(changed) {
    box.style.setProperty('--n', Math.ceil(tubes.length / (tubes.length > 7 ? 2 : 1)));
    // 병 버튼은 그대로 두고 안의 공만 다시 그림 (누른 병의 포커스·테두리가 튀지 않게)
    while (box.children.length < tubes.length) { const b = document.createElement('button'); b.type = 'button'; b.dataset.i = box.children.length; box.append(b); }
    while (box.children.length > tubes.length) box.lastElementChild.remove();
    tubes.forEach((t, i) => {
      const b = box.children[i];
      b.className = 'st-tube' + (sel === i ? ' sel' : '') + (solvedTube(t) && t.length ? ' full' : '');
      b.setAttribute('aria-label', label(i)); b.style.setProperty('--e', CAP - t.length);
      const lift = sel === i ? run(t) : 0;
      b.replaceChildren(...t.map((c, j) => {
        const s = document.createElement('span');
        s.className = 'st-ball' + (j >= t.length - lift ? ' up' : '');
        s.style.background = COLORS[c];
        if (save.shapes) s.textContent = SHAPES[c];
        return s;
      }));
    });
    // 옮긴 공은 집어 들었던 자리에서 포물선을 그리며 날아가 들어감
    if (changed && changed.from && !calm) {
      const balls = [...box.children[changed.to].children].slice(-changed.n);
      balls.forEach((el, k) => {
        const a = changed.from[k], z = el.getBoundingClientRect(); if (!a) return;
        const dx = a.left - z.left, dy = a.top - z.top, top = Math.min(dy, 0) - 34;
        el.animate([{transform: `translate(${dx}px,${dy}px)`}, {transform: `translate(${dx * .5}px,${top}px)`, offset: .45}, {transform: 'translate(0,0)'}],
          {duration: 300 + k * 30, easing: 'cubic-bezier(.35,.1,.3,1)'});
      });
    }
    lvEl.textContent = daily() ? L(`오늘의 판 · ${colors()}색`, `Daily · ${colors()} colors`) : save.level; lvLab.textContent = daily() ? L('모드', 'Mode') : L('단계', 'Level'); movesEl.textContent = moves;
    $('#st-undo').disabled = !hist.length || done;
    $('#st-extra').disabled = extra || done;
    $('#st-reset').disabled = done && !daily();   // 깬 단계의 판을 다음 단계 번호로 다시 풀지 않게
    T.rec([[L('오늘의 판 내 최고', "Today's board best"), day && day.day === T.kday() && day.best ? L(`${day.best}번`, `${day.best} moves`) : '-'], [L('지금 단계', 'Current level'), L(`${save.level}단계`, `Level ${save.level}`)], [L('깬 단계', 'Levels cleared'), L(`${save.level - 1}개`, `${save.level - 1}`)], [L('이번 단계 옮긴 횟수', 'Moves this level'), L(`${moves}번`, `${moves}`)]]);
  }
  function load(lv, fresh) {
    if (save.seedLv !== lv || !Number.isInteger(save.seed)) { const u = new Uint32Array(1); crypto.getRandomValues(u); save.seed = u[0] | 0; save.seedLv = lv; persist(); }
    tubes = make(lv, save.seed); start = tubes.map(t => t.slice()); hist = []; sel = -1; moves = 0; extra = false; done = false; flog = '';
    const c = save.cur;
    if (!fresh && c && c.lv === lv && Array.isArray(c.t) && c.t.length === tubes.length + (c.x ? 1 : 0)) { tubes = c.t.map(t => t.slice()); moves = c.m | 0; extra = !!c.x; flog = typeof c.log === 'string' ? c.log : ''; }
    $('#st-win').hidden = true; render(); stuckCheck();
    if (fresh) live.textContent = L(`${lv}단계, 색 ${colorsFor(lv)}가지`, `Level ${lv}, ${colorsFor(lv)} colors`);
  }
  function persist() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) {} }
  // 단계 중간 상태도 저장해 새로고침·다른 화면에 다녀와도 이어서 함
  function keep() {
    if (!tubes.length) return;   // 아직 판을 그리기 전
    if (daily()) { try { localStorage.setItem(DKEY, JSON.stringify({...day, t: done ? null : tubes, m: moves, x: extra})); } catch (e) {} return; }
    save.cur = done ? null : {lv: save.level, t: tubes, m: moves, x: extra, log: flog}; persist();
  }
  // 쓸모 있는 수(색을 옮기거나 다른 병에 쌓는 수)가 하나도 없으면 되돌리기·빈 병을 권함
  // 풀 수 있는지 끝까지 찾아봄: 'yes' 풀림, 'no' 모든 수를 다 봐도 안 풀림(막힌 판), '?' 너무 커서 다 못 봄
  function search(T0, limit = 60000) {
    const seen = new Set(); let nodes = 0, cut = false;
    const key = T_ => T_.map(t => t.join(',')).sort().join('|');
    const dfs = T_ => {
      if (T_.every(solvedTube)) return true;
      if (++nodes > limit) { cut = true; return false; }
      const k = key(T_); if (seen.has(k)) return false; seen.add(k);
      for (let a = 0; a < T_.length; a++) {
        if (!T_[a].length || solvedTube(T_[a])) continue;
        const r = run(T_[a]);
        for (let b = 0; b < T_.length; b++) {
          if (!can(T_, a, b) || (!T_[b].length && r === T_[a].length)) continue;
          const n = Math.min(r, CAP - T_[b].length), nx = T_.map(t => t.slice());
          nx[b].push(...nx[a].splice(nx[a].length - n, n));
          if (dfs(nx)) return true;
          if (cut) return false;
        }
      }
      return false;
    };
    return dfs(T0.map(t => t.slice())) ? 'yes' : cut ? '?' : 'no';
  }
  // 옮길 때마다 '이대로 더 풀 수 있는지' 확인. 막혔으면 그 자리에서 알려 주고, 빈 병을 놓거나 풀 수 있던 곳으로 한 번에 돌아가게 함
  let deadEl = null, checkId = 0;
  function banner(msg, label, act) {
    if (!deadEl) { deadEl = document.createElement('div'); deadEl.className = 'st-dead'; deadEl.setAttribute('role', 'status'); $('#st-reset').closest('.g-tools').after(deadEl); }
    if (!msg) { deadEl.hidden = true; return; }
    const b = Object.assign(document.createElement('button'), {type: 'button', className: 'btn', textContent: label});
    b.addEventListener('click', act);
    deadEl.replaceChildren(Object.assign(document.createElement('p'), {textContent: msg}), b); deadEl.hidden = false;
    live.textContent = msg;
  }
  function rewind(k) {
    for (let x = 0; x < k && hist.length; x++) { tubes = hist.pop(); moves++; lg('Z'); }
    sel = -1; render(); keep(); stuckCheck();
    toast(L(`${k}수 전으로 돌아갔습니다`, `Went back ${k} move${k > 1 ? 's' : ''}`));
  }
  function stuckCheck() {
    banner(null); $('#st-extra').classList.remove('pulse');
    if (done) return;
    const id = ++checkId;
    setTimeout(() => {
      if (id !== checkId || done || search(tubes) !== 'no') return;
      const cost = daily() ? L(' (오늘의 판에서는 되돌린 수만큼 옮긴 횟수에 더해집니다)', ' (on the daily board each step back counts as a move)') : '';
      if (!extra && search(tubes.concat([[]])) === 'yes') {
        $('#st-extra').classList.add('pulse');
        return banner(L('이대로는 더 풀 수 없습니다. 빈 병을 하나 더 놓으면 풀 수 있습니다', "This can't be solved as it is, but one more empty tube will do it"), L('빈 병 놓기', 'Add a tube'), () => $('#st-extra').click());
      }
      let k = 0;
      for (let x = hist.length - 1; x >= 0; x--) { const h = hist[x]; if (search(h) !== 'no') { k = hist.length - x; break; } }
      if (k) banner(L(`이대로는 더 풀 수 없습니다. ${k}수 전으로 돌아가면 다시 풀 수 있습니다`, `This can't be solved from here. Going back ${k} move${k > 1 ? 's' : ''} makes it solvable again`) + cost, L(`${k}수 전으로 돌아가기`, `Go back ${k}`), () => rewind(k));
      else banner(L('이대로는 더 풀 수 없습니다. 처음부터 다시 해 보세요', "This can't be solved from here. Try restarting"), L('처음부터', 'Restart'), () => $('#st-reset').click());
    }, 60);
  }

  function tap(i) {
    if (done || busy) return;
    if (sel < 0) {
      if (!tubes[i].length || solvedTube(tubes[i])) { if (tubes[i].length) live.textContent = L('이미 다 모은 병입니다', 'This tube is already done'); return; }
      sel = i; render(); live.textContent = label(i);
      return;
    }
    if (sel === i) { sel = -1; render(); return; }
    if (!can(tubes, sel, i)) {
      const t = box.children[i];
      if (!calm) { t.classList.remove('no'); void t.offsetWidth; t.classList.add('no'); }
      live.textContent = L('여기에는 넣을 수 없습니다. 비어 있거나 맨 위 색이 같아야 합니다', "Can't pour here. The tube must be empty or have the same color on top");
      if (tubes[i].length && !solvedTube(tubes[i])) { sel = i; render(); }   // 다른 병을 고르려던 것으로 보고 그 병을 집어 듦
      return;
    }
    const n = Math.min(run(tubes[sel]), CAP - tubes[i].length);
    const from = [...box.children[sel].children].slice(-n).map(e => e.getBoundingClientRect());
    hist.push(tubes.map(t => t.slice()));
    if (hist.length > 200) hist.shift();
    lg(String.fromCharCode(97 + sel, 97 + i));
    tubes[i].push(...tubes[sel].splice(tubes[sel].length - n, n));
    sel = -1; moves++;
    if (navigator.vibrate) try { navigator.vibrate(8); } catch (e) {}
    render({to: i, n, from});
    if (solvedTube(tubes[i]) && tubes[i].length) { const tb = box.children[i]; if (tb) { const r = tb.getBoundingClientRect(); T.burst(r.left + r.width / 2, r.top + 8, COLORS[tubes[i][0]], 10); } }
    if (tubes.every(solvedTube)) win(); else stuckCheck();
    keep();
  }
  function win() {
    done = true;
    if (daily()) return winDaily();
    const lv = save.level, seed = save.seed, log = flog;
    save.level = lv + 1; persist();
    sendStage(lv, seed, log);
    $('#st-win-t').textContent = L(`${lv}단계 완료!`, `Level ${lv} complete!`);
    $('#st-win-s').textContent = L(`${moves}번 만에 모았습니다`, `Solved in ${moves} moves`);
    $('#st-win').hidden = false; render(); setTimeout(() => T.confetti(50), 120);
    live.textContent = L(`${lv}단계 완료`, `Level ${lv} complete`);
    setTimeout(() => $('#st-next').focus({preventScroll: true}), 50);
    $('#st-win').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'});
  }

  // 다시 그려도 포커스가 같은 병에 남게
  box.addEventListener('click', e => { const b = e.target.closest('.st-tube'); if (b) tap(+b.dataset.i); });
  // 키보드: 좌우 화살표로 병 사이를 옮겨 다님
  box.addEventListener('keydown', e => {
    const b = e.target.closest('.st-tube'); if (!b) return;
    const d = {ArrowLeft: -1, ArrowRight: 1, ArrowUp: -1, ArrowDown: 1}[e.key];
    if (d) { e.preventDefault(); const n = box.children[(+b.dataset.i + d + tubes.length) % tubes.length]; n && n.focus(); }
    else if (e.key === 'Escape' && sel >= 0) { sel = -1; render(); box.children[+b.dataset.i].focus(); }
  });
  $('#st-undo').addEventListener('click', () => { if (!hist.length) return; tubes = hist.pop(); sel = -1; moves++; lg('Z'); render(); keep(); $('#st-undo').classList.remove('pulse'); stuckCheck(); live.textContent = L('한 수 되돌렸습니다', 'Undid one move'); });
  $('#st-reset').addEventListener('click', async () => { if (moves > 0 && !done && !await T.ask(L('이 단계를 처음부터 다시 할까요? 지금까지 옮긴 것은 사라집니다.', 'Restart this level? Your moves so far will be lost.'), L('처음부터', 'Restart'), L('계속하기', 'Keep playing'))) return; if (daily()) return newDaily(); tubes = start.map(t => t.slice()); hist = []; sel = -1; moves = 0; extra = false; done = false; flog = ''; $('#st-win').hidden = true; render(); keep(); stuckCheck(); live.textContent = L('처음부터 다시 합니다', 'Restarted'); });
  $('#st-extra').addEventListener('click', () => { if (extra) return; extra = true; tubes.push([]); hist = hist.map(h => h.concat([[]])); lg('X'); if (daily()) moves += EXTRA_COST; render(); keep(); stuckCheck(); live.textContent = L('빈 병을 하나 더 놓았습니다', 'Added an empty tube'); toast(daily() ? L(`빈 병을 하나 더 놓았습니다 (오늘의 판에서는 ${EXTRA_COST}번 옮긴 것으로 셉니다)`, `Added an empty tube (counts as ${EXTRA_COST} moves on the daily board)`) : L('빈 병을 하나 더 놓았습니다', 'Added an empty tube')); });
  $('#st-next').addEventListener('click', () => { if (daily()) { setMode('free'); return; } load(save.level, true); box.scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'}); const f = box.querySelector('.st-tube'); f && f.focus({preventScroll: true}); });
  const sh = $('#st-shapes');
  sh.setAttribute('aria-pressed', save.shapes);
  sh.addEventListener('click', () => { save.shapes = !save.shapes; sh.setAttribute('aria-pressed', save.shapes); persist(); render(); });
  $('#st-share').addEventListener('click', () => T.share(daily() ? L(`오늘의 색 정렬을 ${moves}번 만에 모았어요. 같은 판으로 이겨 보세요!`, `I solved today's Color Sort in ${moves} moves. Same board for you!`)
                                                                : L(`색 정렬 ${save.level - 1}단계까지 깼어요. 같이 해요!`, `I've cleared level ${save.level - 1} in Color Sort. Join me!`)));

  // ---- 단계 랭킹: 깬 단계와 둔 수를 보내면 서버가 같은 판을 만들어 확인하고, 이 단계까지 온 사람 수를 알려 줌 ----
  let askedName = false;
  async function sendStage(lv, seed, log) {
    if (!log) return;   // 새로 고침 전 기록이 없는 판(예전 저장)은 올리지 않음
    const name = T.nick();
    if (!name) { if (!askedName) { askedName = true; setTimeout(() => toast(L('닉네임을 정하면 올해 최고 단계 랭킹에 올라갑니다', 'Set a name to join the yearly level ranking')), 1800); } return; }
    try {
      const r = await fetch('/api/pl', {method: 'POST', body: JSON.stringify({g: 'stage', lv, seed, moves: log, name, d: T.dev()})});
      const d = await r.json().catch(() => ({}));
      if (r.ok && d.reached) {
        play.rank.show(d);
        const s = $('#st-win-s'); if (!$('#st-win').hidden && s) s.textContent += L(` · 올해 ${lv}단계까지 온 사람 ${d.reached}명`, ` · ${d.reached} player${d.reached > 1 ? 's' : ''} reached level ${lv} this year`);
      }
    } catch (e) {}
  }
  // ---- 오늘의 판 ----
  function winDaily() {
    const isBest = !day.best || moves < day.best;
    if (isBest) day.best = moves;
    $('#st-win-t').textContent = L('오늘의 판 완료!', "Today's board solved!");
    $('#st-win-s').textContent = L(`${moves}번 만에 모았습니다`, `Solved in ${moves} moves`) + (isBest ? L(' · 오늘 내 최고 기록', ' · your best today') : L(` · 오늘 최고 ${day.best}번`, ` · best today ${day.best}`));
    $('#st-next').textContent = L('자유 플레이로', 'Go to free play');
    $('#st-win').hidden = false; render(); keep(); setTimeout(() => T.confetti(60), 120);
    live.textContent = L(`오늘의 판 완료, ${moves}번`, `Today's board solved in ${moves} moves`);
    if (day.log && day.sent !== day.log) { day.sent = day.log; keep(); play.send({tok: day.tok, moves: day.log}); }
    $('#st-win').scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'});
  }
  function startDay(b) {
    tubes = b.map(t => t.slice()); start = b.map(t => t.slice()); hist = []; sel = -1; moves = 0; extra = false; done = false;
    $('#st-win').hidden = true; render(); stuckCheck();
  }
  async function newDaily() {
    busy = true;
    try {
      const d = await play.start(), keepBest = day && day.day === d.day ? day.best : 0;
      day = {day: d.day, board: d.board, tok: d.tok, log: '', best: keepBest || 0, v: 2};
      busy = false; startDay(d.board); keep();
      live.textContent = L('오늘의 판입니다. 모두에게 같은 병이 나옵니다', "Today's board. Everyone gets the same tubes");
    } catch (e) { busy = false; toast(L('오늘의 판을 받지 못했습니다. 자유 플레이로 합니다', "Couldn't load today's board. Switching to free play")); setMode('free'); }
  }
  const play = T.playDaily('st', 'sort', {
    fmt: v => L(`${v}번`, `${v} moves`),
    title: d => L(`오늘의 판 랭킹${d ? ` (${d})` : ''}`, `Today's board ranking${d ? ` (${d})` : ''}`),
    empty: () => L('아직 아무도 없습니다. 오늘의 판을 다 모으면 1위로 올라갑니다', "No one yet. Solve today's board to take #1")});
  function setMode(m) {
    if (busy) return modeSeg.set(mode);
    keep(); mode = m; modeSeg.set(m); $('#st-win').hidden = true;
    try { localStorage.setItem(MKEY, m); } catch (e) {}
    if (m === 'daily') {
      let s = null; try { s = JSON.parse(localStorage.getItem(DKEY) || 'null'); } catch (e) {}
      if (s && s.day === T.kday() && Array.isArray(s.board) && s.v === 2) {
        day = {day: s.day, board: s.board, tok: s.tok, log: s.log || '', best: s.best || 0, sent: s.sent, v: 2};
        startDay(s.board);
        if (Array.isArray(s.t)) { tubes = s.t.map(t => t.slice()); moves = s.m | 0; extra = !!s.x; render(); stuckCheck(); }
        else { done = true; $('#st-win-t').textContent = L('오늘의 판 완료!', "Today's board solved!"); $('#st-win-s').textContent = L(`오늘 최고 ${day.best}번 · 처음부터를 누르면 다시 도전합니다`, `Best today ${day.best} moves · press Restart to try again`); $('#st-next').textContent = L('자유 플레이로', 'Go to free play'); $('#st-win').hidden = false; render(); }
      } else { day = s && s.day === T.kday() ? day : null; newDaily(); }
    } else { day = null; $('#st-next').textContent = L('다음 단계', 'Next level'); load(save.level, false); }
  }
  const modeSeg = T.seg($('#st-mode'), v => { if (v !== mode) setMode(v); else modeSeg.set(mode); });
  try { const m = localStorage.getItem(MKEY); mode = m ? (m === 'free' ? 'free' : 'daily') : (save.level > 1 || save.cur ? 'free' : 'daily'); } catch (e) {}
  if (/[?&]m=daily\b/.test(location.search)) mode = 'daily';   // '오늘의 도전'에서 들어오면 오늘의 판으로
  setMode(mode);
})();
