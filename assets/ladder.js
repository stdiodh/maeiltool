// 사다리타기: 이름을 누르면 말이 한 칸씩 내려가고, 바닥에 닿아야 결과가 열림

// 가로줄 만들기. 줄을 아무렇게나 놓으면(9줄) 8명일 때 1번이 1번 결과로 갈 확률이 29%, 8번 결과로 갈 확률이 0.3%로 크게 치우침.
// 그래서 결과 순서를 먼저 고르게 섞고(Fisher–Yates), 그 순서가 되도록 이웃끼리 바꾸는 줄(홀짝 교환 정렬, n단계 ≤ rows)을 놓음.
// 남는 빈 줄에는 위아래 같은 자리에 두 번 놓아 서로 지워지는 줄을 넣어 사다리처럼 보이게 함 (결과는 그대로)
function ladderRungs(n, rows, rnd) {
  const a = [...Array(n).keys()];
  for (let i = n - 1; i > 0; i--) { const j = rnd(i + 1); [a[i], a[j]] = [a[j], a[i]]; }
  const steps = [];
  for (let k = 0; k < n; k++) {
    const row = Array(n - 1).fill(false);
    for (let c = k % 2; c < n - 1; c += 2) if (a[c] > a[c + 1]) { [a[c], a[c + 1]] = [a[c + 1], a[c]]; row[c] = true; }
    if (row.some(Boolean)) steps.push(row);
  }
  steps.reverse();   // 정렬을 거꾸로 하면 처음 순서 → 섞은 순서
  const out = [];
  let free = rows - steps.length, k = rnd(2);
  // 짝 줄은 홀·짝 자리를 번갈아 모두 채움 → 짝이 두 쌍이면 모든 세로줄 사이에 가로줄이 생김
  const pair = () => { const r = Array(n - 1).fill(false); for (let c = n > 2 ? k++ % 2 : 0; c < n - 1; c += 2) r[c] = true; out.push(r, r.slice()); free -= 2; };
  for (const row of steps) { while (free >= 2 && rnd(3) === 0) pair(); out.push(row); }
  while (free >= 2) pair();
  while (out.length < rows) out.push(Array(n - 1).fill(false));
  return out;
}

// 링크에 담는 사다리: [이름들, 결과들, 가로줄(0/1 글자)] → base64url. 받은 값은 모양이 맞을 때만 씀
function ladderPack(names, results, rungs) {
  const bytes = new TextEncoder().encode(JSON.stringify([names, results, rungs.map(r => r.map(Number).join('')).join('')]));
  return btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function ladderUnpack(code, rows) {
  try {
    const bin = atob(code.replace(/-/g, '+').replace(/_/g, '/'));
    const [names, results, bits] = JSON.parse(new TextDecoder().decode(Uint8Array.from(bin, c => c.charCodeAt(0))));
    const n = names.length, w = n - 1, text = a => Array.isArray(a) && a.length === n && a.every(x => typeof x === 'string' && x.length <= 40);
    if (!(n >= 2 && n <= 8) || !text(names) || !text(results) || !/^[01]+$/.test(bits) || bits.length !== rows * w) return null;
    const rungs = Array.from({length: rows}, (_, r) => [...bits.slice(r * w, r * w + w)].map(b => b === '1'));
    return rungs.some(r => r.some((on, c) => on && r[c + 1])) ? null : {n, names, results, rungs};   // 이웃한 가로줄이 붙으면 사다리가 아님
  } catch (e) { return null; }
}

(function(){
  const {$, stepper, L} = T;
  const COLORS = ['#2563EB', '#EF4444', '#10B981', '#F59E0B', '#8B5CF6', '#EC4899', '#0EA5E9', '#64748B'];
  // 글자색: 선 색과 같은 계열이되 배경과 대비 4.5:1 이상 (라이트는 진하게, 다크는 밝게)
  const INK_L = ['#1D4ED8', '#B91C1C', '#047857', '#B45309', '#6D28D9', '#BE185D', '#0369A1', '#475569'];
  const INK_D = ['#93C5FD', '#FCA5A5', '#6EE7B7', '#FCD34D', '#C4B5FD', '#F9A8D4', '#7DD3FC', '#CBD5E1'];
  const dark = () => { const t = document.documentElement.dataset.theme; return t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; };
  const ink = i => (dark() ? INK_D : INK_L)[i];
  const ROWS = 9, TOP = 20, H = 300, wrap = document.querySelector('.ladder-wrap');
  const CALM = matchMedia('(prefers-reduced-motion: reduce)');
  let GAP = 72;
  const rnd = n => { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] % n; };
  const names = $('#names'), results = $('#results'), svg = $('#ladder'), maps = $('#maps'), say = $('#lad-say');
  // done: 바닥까지 내려간 사람, run: 내려가는 중인 사람 (i → 시작 시각·걸리는 시간), order: 결과가 나온 순서
  let n = 4, rungs = [], done = new Set(), run = new Map(), order = [], raf = 0, fresh = false;
  const cnt = stepper($('#cnt'), 2, 8, () => { n = cnt.get(); fields(); build(); });
  function fields() {
    const keep = (box, def) => {
      const old = [...box.querySelectorAll('input')].map(i => i.value);
      box.innerHTML = '';
      for (let i = 0; i < n; i++) {
        const inp = document.createElement('input'); inp.className = 'plain';
        inp.value = old[i] ?? def(i); inp.setAttribute('aria-label', box.dataset.label + ' ' + (i + 1));
        inp.autocomplete = 'off'; inp.enterKeyHint = 'next'; inp.maxLength = 40;
        inp.addEventListener('input', draw); box.appendChild(inp);
      }
    };
    keep(names, i => L(`참가자${i + 1}`, `Player ${i + 1}`));
    keep(results, i => i === 0 ? L('당첨', 'Winner') : L('꽝', 'Miss'));
  }
  function build() {
    rungs = ladderRungs(n, ROWS, rnd);
    done = new Set(); run = new Map(); order = []; cancelAnimationFrame(raf); say.textContent = ''; dropLink(); draw();
  }
  // 받은 사다리는 주소 대신 이 탭에 보관 (build.py 의 LADDER_JS 가 광고 코드보다 먼저 옮겨 둠). 새로고침해도 같은 사다리
  const KEEP = 'maeiltool.ladder';
  function dropLink() { window.LADDER = ''; try { sessionStorage.removeItem(KEEP); } catch (e) {} }
  // 타기 전에는 '이 사다리 보내기', 결과가 나오면 '결과 공유'. 둘 다 받은 사람은 같은 사다리를 봄
  function shareReady() {
    const b = $('#share'), vals = box => [...box.querySelectorAll('input')].map(i => i.value);
    b.dataset.hash = 'l=' + ladderPack(vals(names), vals(results), rungs);
    b.textContent = order.length ? L('결과 공유', 'Share result') : L('이 사다리 보내기', 'Send this ladder');
    b.dataset.share = order.length ? L('사다리타기 결과: ', 'Ladder result: ') + order.map(i => `${val(names, i)} → ${val(results, trace(i).end)}`).join(', ')
      : L('사다리 만들었어요. 링크를 열고 자기 이름을 눌러 보세요.', 'I made a ladder. Open the link and tap your name.');
  }
  const X = i => 32 + i * GAP, Y = r => TOP + (r + 1) * (H / (ROWS + 1));
  function trace(c) {
    const pts = [[X(c), TOP]];
    for (let r = 0; r < ROWS; r++) {
      pts.push([X(c), Y(r)]);
      if (rungs[r][c]) c++; else if (c > 0 && rungs[r][c - 1]) c--;
      pts.push([X(c), Y(r)]);
    }
    pts.push([X(c), TOP + H]);
    return {pts, end: c};
  }
  const val = (box, i) => (box.querySelectorAll('input')[i] || {}).value || '';
  // 처음엔 일정하게 내려가다가 바닥 근처에서 느려져 긴장감을 줌
  const ease = t => t < .6 ? t / .6 * .818 : .818 + .182 * (1 - Math.pow(1 - (t - .6) / .4, 3));   // 마지막 40% 시간 동안 남은 18%만 천천히
  // 이름·결과 글자: 칸이 좁으면 글씨를 줄이고 두 줄까지 보여 줌 (… 로 잘리지 않게)
  const clamp = 'display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;word-break:break-all;';
  const tag = (el, x, text) => {
    const fs = GAP >= 64 ? 14 : GAP >= 50 ? 13 : 12;
    el.style.cssText = `position:absolute;bottom:0;left:${x}px;transform:translateX(-50%);width:${GAP - 4}px;font-size:${fs}px;line-height:1.2;text-align:center;`;
    const t = document.createElement('span'); t.style.cssText = clamp; t.textContent = text; el.replaceChildren(t);
  };
  function draw() {
    GAP = Math.max(44, Math.min(72, Math.floor((wrap.clientWidth - 64) / (n - 1))));   // 화면 폭에 맞춤
    const w = X(n - 1) + 32, h = TOP + H + 20;
    let g = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${L('사다리', 'Ladder')}">`;
    for (let i = 0; i < n; i++) g += `<line x1="${X(i)}" y1="${TOP}" x2="${X(i)}" y2="${TOP + H}" stroke="var(--line-strong)" stroke-width="4" stroke-linecap="round"/>`;
    rungs.forEach((row, r) => row.forEach((on, c) => { if (on) g += `<line x1="${X(c)}" y1="${Y(r)}" x2="${X(c + 1)}" y2="${Y(r)}" stroke="var(--line-strong)" stroke-width="4" stroke-linecap="round"/>`; }));
    [...done, ...run.keys()].forEach(i => {
      const d = 'M' + trace(i).pts.map(p => p.join(',')).join('L');
      g += `<path d="${d}" fill="none" stroke="${COLORS[i]}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round" data-i="${i}"/>`;
    });
    run.forEach((_, i) => { g += `<circle r="10" fill="${COLORS[i]}" stroke="var(--card)" stroke-width="3" data-t="${i}" cx="${X(i)}" cy="${TOP}"/>`; });
    g += '</svg>';
    svg.innerHTML = g;
    if (run.size) { place(performance.now()); cancelAnimationFrame(raf); raf = requestAnimationFrame(frame); }   // 다시 그려도 내려가던 위치 그대로
    // 이름 버튼 줄
    const btns = $('#starts'); btns.innerHTML = ''; btns.style.width = w + 'px';
    for (let i = 0; i < n; i++) {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'lad-name';
      const nm = val(names, i) || String(i + 1);
      b.title = nm; tag(b, X(i), nm);
      if (done.has(i) || run.has(i)) { b.style.borderColor = COLORS[i]; b.style.color = ink(i); }
      b.disabled = run.has(i);
      b.setAttribute('aria-label', nm + ' ' + L('사다리 타기', 'go down the ladder'));
      b.addEventListener('click', () => go(i));
      btns.appendChild(b);
    }
    // 바닥 결과: 누군가 도착하기 전에는 ? 로 가려 둠
    const ends = $('#ends'); ends.innerHTML = ''; ends.style.width = w + 'px';
    for (let i = 0; i < n; i++) {
      const hit = [...done].find(j => trace(j).end === i);
      const sp = document.createElement('span'); tag(sp, X(i), hit === undefined ? '?' : val(results, i));
      sp.style.fontWeight = '800';
      if (hit === undefined) { sp.style.color = 'var(--sub)'; sp.style.fontSize = '17px'; }
      else { sp.style.color = ink(hit); if (hit === order[order.length - 1] && fresh) { sp.className = 'lad-pop'; fresh = false; } }
      ends.appendChild(sp);
    }
    $('#swipe').hidden = wrap.scrollWidth <= wrap.clientWidth + 2;
    maps.innerHTML = order.map(i => `<li><span style="color:${ink(i)};font-weight:700"></span><span></span></li>`).join('');
    shareReady();
    order.forEach((i, k) => { const li = maps.children[k]; li.children[0].textContent = val(names, i); li.children[1].textContent = '→ ' + val(results, trace(i).end); });
  }
  function land(list) {   // 바닥 도착: 결과를 열고 짧게 진동, 화면 읽기 프로그램에도 알림
    list.forEach(i => { run.delete(i); done.add(i); order.push(i); });
    fresh = true;
    try { navigator.vibrate && navigator.userActivation?.hasBeenActive && navigator.vibrate(35); } catch (e) {}
    say.textContent = list.map(i => `${val(names, i)} → ${val(results, trace(i).end)}`).join(', ');
    draw();
  }
  function place(now) {   // 말과 색 선을 지금 시각에 맞는 위치로. 도착한 사람 목록을 돌려줌
    const finished = [];
    run.forEach((a, i) => {
      const p = svg.querySelector(`path[data-i="${i}"]`), dot = svg.querySelector(`circle[data-t="${i}"]`);
      if (!p) return;
      const len = p.getTotalLength(), t = Math.min(1, Math.max(0, (now - a.t0) / a.dur)), d = len * ease(t);
      p.style.strokeDasharray = len; p.style.strokeDashoffset = len - d;
      const pt = p.getPointAtLength(d); if (dot) { dot.setAttribute('cx', pt.x); dot.setAttribute('cy', pt.y); }
      if (t >= 1) finished.push(i);
    });
    return finished;
  }
  function frame(now) {
    const finished = place(now);
    if (finished.length) land(finished);   // land → draw 가 다음 프레임을 예약함
    else if (run.size) raf = requestAnimationFrame(frame);
  }
  function go(i, delay = 0) {
    if (done.has(i) || run.has(i)) return;
    run.set(i, {t0: performance.now() + delay, dur: CALM.matches ? 1600 : 3400});   // 움직임 줄이기 설정이면 짧게
    draw();
    // 휴대폰에서 사다리가 화면 밖이면 보이게
    const r = wrap.getBoundingClientRect(); if (r.top < 60 || r.bottom > innerHeight - 80) wrap.scrollIntoView({behavior: 'smooth', block: 'center'});
  }
  $('#all').addEventListener('click', () => {
    const left = [...Array(n).keys()].filter(i => !done.has(i) && !run.has(i));
    left.forEach((i, k) => run.set(i, {t0: performance.now() + k * (CALM.matches ? 250 : 450), dur: CALM.matches ? 1600 : 3400}));   // 한 명씩 조금씩 늦게 출발
    if (left.length) { draw(); const r = wrap.getBoundingClientRect(); if (r.top < 60 || r.bottom > innerHeight - 80) wrap.scrollIntoView({behavior: 'smooth', block: 'center'}); }
  });
  $('#again').addEventListener('click', build);
  let rw = 0; addEventListener('resize', () => { if (wrap.clientWidth !== rw) { rw = wrap.clientWidth; draw(); } });
  function fromLink() {
    let code = window.LADDER;
    if (!code) try { code = sessionStorage.getItem(KEEP); } catch (e) {}
    const got = code && ladderUnpack(code, ROWS);
    if (!got) return false;
    cancelAnimationFrame(raf); n = got.n; cnt.set(n); fields();
    [[names, got.names], [results, got.results]].forEach(([box, v]) => box.querySelectorAll('input').forEach((inp, i) => { inp.value = v[i]; }));
    rungs = got.rungs; done = new Set(); run = new Map(); order = []; draw();
    T.toast(L('받은 사다리입니다. 이름을 눌러 타 보세요', 'Shared ladder. Tap a name to start'));
    wrap.scrollIntoView({block: 'center'});
    return true;
  }
  if (!fromLink()) { fields(); build(); }
  // 이 화면을 연 채로 다른 사다리 링크를 붙여 넣은 때
  addEventListener('hashchange', () => {
    if (!location.hash.startsWith('#l=')) return;
    window.LADDER = location.hash.slice(3); try { sessionStorage.setItem(KEEP, window.LADDER); } catch (e) {}
    history.replaceState(history.state, '', location.pathname + location.search); fromLink();
  });
})();
