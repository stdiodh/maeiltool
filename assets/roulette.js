// 룰렛 돌리기: 멈출 칸을 먼저 암호학적 난수로 정하고, 돌림판은 그 칸에 천천히 멈추도록 움직임
(function(){
  const {$, $$, toast, L} = T;
  const EN = document.documentElement.lang === 'en';
  const NS = 'http://www.w3.org/2000/svg', KEY = 'maeiltool.roulette' + (document.documentElement.lang === 'en' ? '.en' : ''), MAX = 16;
  const COLORS = ['#1E3A8A', '#2563EB', '#334155', '#1D4ED8', '#475569', '#0F172A', '#1E40AF', '#64748B'];
  const PRESET = EN ? {
    lunch: ['Pizza', 'Burger', 'Sushi', 'Tacos', 'Pasta', 'Salad', 'Curry', 'Noodles'],
    yn: ['Yes', 'No'],
    num: ['1', '2', '3', '4', '5', '6'],
    fine: ['Buy coffee', 'Sing a song', 'Do the dishes', 'Free pass!', 'Run an errand', 'Buy snacks'],
  } : {
    lunch: ['짜장면', '짬뽕', '김치찌개', '돈가스', '제육볶음', '국밥', '비빔밥', '마라탕'],
    yn: ['예', '아니오'],
    num: ['1', '2', '3', '4', '5', '6'],
    fine: ['커피 쏘기', '노래 한 곡', '설거지', '통과!', '심부름', '간식 사기'],
  };
  const CALM = matchMedia('(prefers-reduced-motion: reduce)');
  const rnd = n => { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] % n; };
  const svg = $('#wheel'), box = $('#items'), res = $('#wres'), btn = $('#spin'), ic = $('#ic'), hist = $('#hist'), drop = $('#drop'), pin = $('.wheel-pin');
  let items = [], rot = 0, busy = false, last = null, count = 0, g;
  // 처음 값: 공유받은 주소 → 이 기기에 저장한 값 → 기본 목록
  const q = new URLSearchParams(location.search).get('i');
  let saved = null; try { saved = JSON.parse(localStorage.getItem(KEY)); } catch (e) {}
  if (q) box.value = q.split('|').join('\n');
  else if (saved && Array.isArray(saved.items) && saved.items.length) { box.value = saved.items.join('\n'); drop.checked = !!saved.drop; }
  const parse = () => box.value.split(/[\n,]/).map(s => s.trim()).filter(Boolean);
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify({items: parse().slice(0, 40), drop: drop.checked})); } catch (e) {}
    const all = parse().slice(0, MAX);
    const u = new URL(location.href); u.searchParams.set('i', all.join('|'));
    history.replaceState(null, '', all.length >= 2 && u.toString().length < 1800 ? u.pathname + u.search : location.pathname);
  }
  const short = (s, max) => [...s].length > max ? [...s].slice(0, max - 1).join('') + '…' : s;
  function render() {
    const all = parse(); items = all.slice(0, MAX);
    const n = items.length;
    const pc = (100 / n).toFixed(n % 3 ? 1 : 0);
    ic.textContent = n < 2 ? L('2개 이상 적어 주세요.', 'Enter at least 2 items.') : all.length > MAX ? L(`${all.length}개 중 앞의 ${MAX}개만 올렸습니다. 더 많으면 랜덤 뽑기를 쓰세요.`, `Only the first ${MAX} of ${all.length} are on the wheel. For more, use the random picker.`) : L(`${n}개 · 칸마다 ${pc}% 확률`, `${n} items · ${pc}% chance each`);
    ic.style.color = n < 2 || all.length > MAX ? 'var(--bad-text, #B91C1C)' : '';
    btn.disabled = n < 2;
    svg.replaceChildren();
    g = document.createElementNS(NS, 'g'); g.style.transform = `rotate(${rot}deg)`; svg.appendChild(g);
    const R = 100, slice = 360 / Math.max(n, 1);
    if (n < 2) {
      const c = document.createElementNS(NS, 'circle'); c.setAttribute('r', R); c.setAttribute('fill', 'var(--muted-bg)'); c.setAttribute('stroke', 'var(--line-strong)'); g.appendChild(c);
    }
    const fs = n <= 4 ? 15 : n <= 8 ? 13 : n <= 12 ? 11 : 10, max = n <= 6 ? 7 : n <= 10 ? 6 : 5;
    items.forEach((t, i) => {
      // 0도 = 위쪽, 시계 방향
      const a0 = (i * slice - 90) * Math.PI / 180, a1 = ((i + 1) * slice - 90) * Math.PI / 180;
      const p = document.createElementNS(NS, 'path');
      p.setAttribute('d', `M0,0L${R * Math.cos(a0)},${R * Math.sin(a0)}A${R},${R} 0 ${slice > 180 ? 1 : 0} 1 ${R * Math.cos(a1)},${R * Math.sin(a1)}Z`);
      let col = COLORS[i % COLORS.length];
      if (i === n - 1 && n > 1 && col === COLORS[0]) col = COLORS[3];   // 마지막 칸이 첫 칸과 같은 색이면 바꿈
      p.setAttribute('fill', col); p.style.transition = 'opacity .4s'; p.setAttribute('stroke', '#fff'); p.setAttribute('stroke-width', '1.5');
      g.appendChild(p);
      const mid = (i + .5) * slice;
      const tx = document.createElementNS(NS, 'text');
      tx.dataset.mid = mid; tx.setAttribute('transform', `rotate(${mid - 90}) translate(${R * .6},0)`);
      tx.setAttribute('text-anchor', 'middle'); tx.setAttribute('dominant-baseline', 'central');
      tx.setAttribute('fill', '#fff'); tx.setAttribute('font-size', fs); tx.setAttribute('font-weight', '700');
      tx.textContent = short(t, max);
      g.appendChild(tx);
    });
    upright();
    const hub = document.createElementNS(NS, 'circle'); hub.setAttribute('r', 13); hub.setAttribute('fill', 'var(--card)'); hub.setAttribute('stroke', 'var(--line-strong)'); hub.setAttribute('stroke-width', '2');
    svg.appendChild(hub);
    svg.setAttribute('aria-label', n >= 2 ? L(`돌림판, ${n}칸: `, `Wheel, ${n} slices: `) + items.join(', ') : L('돌림판, 항목이 부족합니다', 'Wheel, not enough items'));
  }
  // 빠르게 돌다가 끝으로 갈수록 아주 천천히 (긴장감)
  const ease = t => 1 - Math.pow(1 - t, 4.2);
  function spin() {
    if (busy) return;
    if (last !== null && drop.checked) {   // 지난 결과를 이번 판에서 뺌
      const all = parse(), k = all.indexOf(last);
      if (k >= 0) { all.splice(k, 1); box.value = all.join('\n'); }
      last = null; render(); save();
      if (items.length < 2) { res.textContent = items.length ? L('남은 항목: ', 'Left: ') + items[0] : ''; toast(L('남은 항목이 1개 이하라 더 돌릴 수 없습니다', 'Only one item left, nothing to spin')); return; }
    }
    const n = items.length; if (n < 2) return;
    busy = true; btn.disabled = true; box.readOnly = true; $$('[data-set]').forEach(b => b.disabled = true);
    res.classList.remove('pop'); res.textContent = L('돌아가는 중…', 'Spinning…');
    $$('path', g).forEach(p => p.style.opacity = '');
    const win = rnd(n), slice = 360 / n;
    const off = (rnd(1000) / 1000 - .5) * slice * .7;                    // 칸 안쪽 아무 곳에서 멈춤 (경계는 피함)
    const target = -((win + .5) * slice + off);                          // 이 칸이 위쪽 화살표에 오도록
    const turns = CALM.matches ? 2 : 6 + rnd(2);
    const from = rot, to = from - ((from - target) % 360 + 360) % 360 + 360 * turns;
    const dur = CALM.matches ? 1800 : 5600 + rnd(800), t0 = performance.now();
    let lastIdx = -1, kick = 0;
    const frame = now => {
      const t = Math.min(1, (now - t0) / dur);
      rot = from + (to - from) * ease(t);
      g.style.transform = `rotate(${rot}deg)`;
      // 칸 경계가 화살표를 지날 때마다 화살표가 살짝 튕김
      const idx = Math.floor((((-rot) % 360 + 360) % 360) / slice);
      if (idx !== lastIdx) { lastIdx = idx; kick = 1; }
      kick *= .82; pin.style.transform = `translateX(-50%) rotate(${-14 * kick}deg)`;
      if (t < 1) requestAnimationFrame(frame); else done(win);
    };
    requestAnimationFrame(frame);
  }
  // 멈췄을 때 왼쪽 절반의 글자가 거꾸로 보이지 않게 180도 돌려 세움
  function upright() {
    $$('text[data-mid]', g).forEach(tx => {
      const m = +tx.dataset.mid, a = (((m - 90 + rot) % 360) + 360) % 360;
      tx.setAttribute('transform', `rotate(${m - 90}) translate(60,0)` + (a > 90 && a < 270 ? ' rotate(180)' : ''));
    });
  }
  function done(win) {
    rot = ((rot % 360) + 360) % 360; g.style.transform = `rotate(${rot}deg)`;   // 숫자가 너무 커지지 않게
    upright();
    pin.style.transform = '';
    busy = false; btn.disabled = false; box.readOnly = false; $$('[data-set]').forEach(b => b.disabled = false);
    const v = items[win]; last = v; count++;
    $$('path', g).forEach((p, i) => p.style.opacity = i === win ? '' : '.4');   // 뽑힌 칸만 또렷하게
    res.textContent = '🎉 ' + v; res.classList.add('pop');
    try { navigator.vibrate && navigator.userActivation?.hasBeenActive && navigator.vibrate([30, 40, 30]); } catch (e) {}
    const li = document.createElement('li');
    li.append(Object.assign(document.createElement('span'), {textContent: L(`${count}번째`, `#${count}`)}), Object.assign(document.createElement('b'), {textContent: v}));
    hist.prepend(li);
    $('#share').dataset.share = L(`룰렛 결과: ${v} (${items.join(', ')} 중에서)`, `The wheel picked: ${v} (from ${items.join(', ')})`); $('#share-box').hidden = false;
    btn.textContent = drop.checked ? L('다음 판 돌리기', 'Next spin') : L('한 번 더 돌리기', 'Spin again');
    const r = res.getBoundingClientRect(); if (r.bottom > innerHeight - 60 || r.top < 60) res.scrollIntoView({behavior: 'smooth', block: 'center'});
  }
  btn.addEventListener('click', spin);
  svg.addEventListener('click', spin);
  box.addEventListener('input', () => { last = null; render(); save(); });
  drop.addEventListener('change', () => { save(); btn.textContent = last !== null && drop.checked ? L('다음 판 돌리기', 'Next spin') : last !== null ? L('한 번 더 돌리기', 'Spin again') : L('돌리기', 'Spin'); });
  $$('[data-set]').forEach(b => b.addEventListener('click', () => {
    box.value = PRESET[b.dataset.set].join('\n'); last = null; hist.replaceChildren(); count = 0; res.textContent = ''; btn.textContent = L('돌리기', 'Spin');
    render(); save();
  }));
  render();
})();
