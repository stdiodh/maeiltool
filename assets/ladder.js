// 사다리타기
(function(){
  const {$, stepper, L} = T;
  const COLORS = ['#2563EB', '#EF4444', '#10B981', '#F59E0B', '#8B5CF6', '#EC4899', '#0EA5E9', '#64748B'];
  const ROWS = 9, TOP = 20, H = 300, wrap = document.querySelector('.ladder-wrap');
  let GAP = 72;
  const rnd = n => { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] % n; };
  const names = $('#names'), results = $('#results'), svg = $('#ladder'), maps = $('#maps');
  let n = 4, rungs = [], revealed = new Set(), animated = new Set();
  const cnt = stepper($('#cnt'), 2, 8, () => { n = cnt.get(); fields(); build(); });
  function fields() {
    const keep = (box, def) => {
      const old = [...box.querySelectorAll('input')].map(i => i.value);
      box.innerHTML = '';
      for (let i = 0; i < n; i++) {
        const inp = document.createElement('input'); inp.className = 'plain'; inp.style.fontSize = '16px'; inp.style.padding = '10px 12px';
        inp.value = old[i] ?? def(i); inp.setAttribute('aria-label', box.dataset.label + ' ' + (i + 1));
        inp.addEventListener('input', draw); box.appendChild(inp);
      }
    };
    keep(names, i => L(`참가자${i + 1}`, `Player ${i + 1}`));
    keep(results, i => i === 0 ? L('당첨', 'Winner') : L('꽝', 'Miss'));
  }
  function build() {
    rungs = Array.from({length: ROWS}, () => Array(n - 1).fill(false));
    for (let r = 0; r < ROWS; r++) for (let c = 0; c < n - 1; c++)
      if (!(c > 0 && rungs[r][c - 1]) && rnd(100) < 45) rungs[r][c] = true;
    for (let c = 0; c < n - 1; c++) if (!rungs.some(row => row[c])) { const r = rnd(ROWS); rungs[r][c] = true; if (c > 0) rungs[r][c - 1] = false; if (c < n - 2) rungs[r][c + 1] = false; }
    revealed = new Set(); animated = new Set(); draw();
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
  function draw() {
    GAP = Math.max(40, Math.min(72, Math.floor((wrap.clientWidth - 64) / (n - 1))));   // 화면 폭에 맞춤
    const w = X(n - 1) + 32, h = TOP + H + 20;
    let g = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${L('사다리', 'Ladder')}">`;
    for (let i = 0; i < n; i++) g += `<line x1="${X(i)}" y1="${TOP}" x2="${X(i)}" y2="${TOP + H}" stroke="var(--line-strong)" stroke-width="4" stroke-linecap="round"/>`;
    rungs.forEach((row, r) => row.forEach((on, c) => { if (on) g += `<line x1="${X(c)}" y1="${Y(r)}" x2="${X(c + 1)}" y2="${Y(r)}" stroke="var(--line-strong)" stroke-width="4" stroke-linecap="round"/>`; }));
    revealed.forEach(i => {
      const {pts} = trace(i);
      const d = 'M' + pts.map(p => p.join(',')).join('L');
      g += `<path d="${d}" fill="none" stroke="${COLORS[i]}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round" class="trace" data-i="${i}"/>`;
    });
    g += '</svg>';
    svg.innerHTML = g;
    svg.querySelectorAll('path.trace').forEach(p => {
      if (animated.has(+p.dataset.i)) return;
      animated.add(+p.dataset.i);
      const len = p.getTotalLength(); p.style.strokeDasharray = len; p.style.strokeDashoffset = len;
      p.getBoundingClientRect(); p.style.transition = 'stroke-dashoffset 1.2s ease'; p.style.strokeDashoffset = 0;
    });
    // 이름 버튼 줄
    const btns = $('#starts'); btns.innerHTML = '';
    btns.style.width = w + 'px';
    for (let i = 0; i < n; i++) {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'chip';
      b.style.cssText = `position:absolute;left:${X(i)}px;transform:translateX(-50%);max-width:${GAP - 4}px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;padding:0 ${GAP < 60 ? 4 : 8}px;${revealed.has(i) ? `border-color:${COLORS[i]};color:${COLORS[i]}` : ''}`;
      const nm = val(names, i); b.textContent = !nm || (GAP < 60 && [...nm].length > 3) ? i + 1 : nm; b.title = nm; b.setAttribute('aria-label', (nm || i + 1) + ' ' + L('결과 보기', 'reveal'));
      b.addEventListener('click', () => { revealed.add(i); draw(); });
      btns.appendChild(b);
    }
    const ends = $('#ends'); ends.innerHTML = ''; ends.style.width = w + 'px';
    for (let i = 0; i < n; i++) {
      const hit = [...revealed].find(j => trace(j).end === i);
      const sp = document.createElement('span');
      sp.style.cssText = `position:absolute;left:${X(i)}px;transform:translateX(-50%);max-width:${GAP - 4}px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:14px;font-weight:700;${hit !== undefined ? `color:${COLORS[hit]}` : 'color:var(--sub)'}`;
      sp.textContent = val(results, i); ends.appendChild(sp);
    }
    $('#swipe').hidden = wrap.scrollWidth <= wrap.clientWidth + 2;
    maps.innerHTML = [...revealed].map(i => `<li><span style="color:${COLORS[i]};font-weight:700"></span><span></span></li>`).join('');
    [...revealed].forEach((i, k) => { const li = maps.children[k]; li.children[0].textContent = val(names, i); li.children[1].textContent = '→ ' + val(results, trace(i).end); });
  }
  $('#all').addEventListener('click', () => { for (let i = 0; i < n; i++) revealed.add(i); draw(); });
  $('#again').addEventListener('click', build);
  let rw = 0; addEventListener('resize', () => { if (wrap.clientWidth !== rw) { rw = wrap.clientWidth; draw(); } });
  fields(); build();
})();
