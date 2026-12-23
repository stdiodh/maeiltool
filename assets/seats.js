// 자리 바꾸기. 확인: node scripts/check_seats.js
// 자리는 앞줄 왼쪽부터 0, 1, 2 … 번. seats[자리] = 사람 번호, 빈자리는 -1
const seatNear = (a, b, cols) => Math.abs(a % cols - b % cols) <= 1 && Math.abs(Math.floor(a / cols) - Math.floor(b / cols)) <= 1;   // 앞뒤·옆·대각선
const seatMate = (i, cols, pair) => { if (!pair) return -1; const c = i % cols, m = c % 2 ? i - 1 : i + 1; return c % 2 || c + 1 < cols ? m : -1; };   // 같은 책상 옆자리
const pairKey = (a, b) => a < b ? a + '|' + b : b + '|' + a;

// 조건이 어긋난 곳: front(앞 두 줄에 못 앉은 사람), apart(붙어 앉은 두 사람), again(지난번과 같은 짝)
function seatBad(seats, o) {
  const at = []; seats.forEach((p, i) => { if (p >= 0) at[p] = i; });
  const front = o.front.filter(p => at[p] >= o.cols * 2), apart = o.apart.filter(([a, b]) => seatNear(at[a], at[b], o.cols)), again = [];
  if (o.last.size) seats.forEach((p, i) => { const m = seatMate(i, o.cols, o.pair); if (m > i && p >= 0 && seats[m] >= 0 && o.last.has(pairKey(o.names[p], o.names[seats[m]]))) again.push([p, seats[m]]); });
  return {front, apart, again, cost: front.length * 100 + apart.length * 10 + again.length};
}

// 모두 고르게 섞은 뒤, 어긋난 조건이 줄어드는 자리 바꿈만 받아들임. 몇 번 새로 섞어도 안 되면 가장 덜 어긋난 자리
function seatDraw(o, rnd) {
  const n = o.names.length, size = Math.ceil(n / o.cols) * o.cols;
  let best = null;
  for (let t = 0; t < 30; t++) {
    const seats = Array.from({length: size}, (_, i) => i < n ? i : -1);
    for (let i = n - 1; i > 0; i--) { const j = rnd(i + 1); [seats[i], seats[j]] = [seats[j], seats[i]]; }   // 빈자리는 맨 뒤에
    let bad = seatBad(seats, o);
    for (let k = 0; bad.cost && k < 1500; k++) {
      const a = rnd(n), b = rnd(n);
      [seats[a], seats[b]] = [seats[b], seats[a]];
      const next = seatBad(seats, o);
      if (next.cost <= bad.cost) bad = next; else [seats[a], seats[b]] = [seats[b], seats[a]];
    }
    if (!best || bad.cost < best.bad.cost) best = {seats, bad};
    if (!best.bad.cost) break;
  }
  return best;
}

// 받은 링크: [가로 칸 수, 짝 여부, 이름들(빈자리는 ''), 조건 글]. 모양이 맞을 때만 씀
function seatUnpack(v) {
  if (!Array.isArray(v)) return null;
  const [cols, pair, cells, rule] = v;
  return Number.isInteger(cols) && cols >= 1 && cols <= 10 && Array.isArray(cells) && cells.length >= 2 && cells.length <= 70 && cells.length % cols === 0
    && cells.every(x => typeof x === 'string' && x.length <= 20) && typeof rule === 'string' && rule.length <= 60 ? {cols, pair: !!pair, cells, rule} : null;
}

(function(){
  if (typeof document === 'undefined') return;
  const {$, seg, stepper, num} = T, KEY = 'maeiltool.seats', LINK = 'maeiltool.seats.link', MAX = 60;
  const rnd = n => { const a = new Uint32Array(1), lim = Math.floor(2 ** 32 / n) * n; do crypto.getRandomValues(a); while (a[0] >= lim); return a[0] % n; };
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let mem = {}; try { mem = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
  const names = $('#names'), count = $('#count'), front = $('#front'), apart = $('#apart'), avoid = $('#avoid'), board = $('#st-board'), go = $('#go');
  if (mem.names) names.value = mem.names; if (mem.count) count.value = mem.count;
  front.value = mem.front || ''; apart.value = mem.apart || ''; avoid.checked = mem.avoid !== false;
  if (mem.by) $('#by').dataset.value = mem.by; if (mem.pair) $('#pair').dataset.value = mem.pair; if (mem.cols) $('#cols').dataset.value = mem.cols;
  const by = seg($('#by'), sync), pair = seg($('#pair'), sync), cols = stepper($('#cols'), 1, 10, sync);
  [names, count, front, apart, avoid].forEach(e => e.addEventListener('input', sync));
  const split = s => s.split(/[\n,]/).map(x => x.trim()).filter(Boolean);
  const people = () => by.get() === 'num' ? Array.from({length: Math.min(MAX + 1, Math.floor(num(count)))}, (_, i) => String(i + 1)) : split(names.value).map(x => x.slice(0, 20));
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch (e) {} };
  function sync() {
    const n = people().length;
    $('#f-names').hidden = by.get() === 'num'; $('#f-count').hidden = by.get() !== 'num';
    $('#n-hint').textContent = n > MAX ? `${MAX}명까지 넣을 수 있습니다` : `${n}명 · ${cols.get()}칸씩 ${Math.ceil(n / cols.get())}줄`;
    Object.assign(mem, {names: names.value, count: count.value, front: front.value, apart: apart.value, avoid: avoid.checked, by: by.get(), pair: pair.get(), cols: cols.get()});
    keep();
  }
  // 지금 보이는 자리표: {cols, pair, cells: [이름 또는 ''], rule: 지킨 조건 글}
  let cur = null, flip = false, pick = -1, timer = 0, hide = null;
  function draw() {
    const {cols: w, pair: two, cells} = cur;
    board.style.setProperty('--st-c', w); board.classList.toggle('two', two);
    board.replaceChildren(...cells.map((name, i) => {
      const b = document.createElement('button'), shut = hide && hide.has(i);
      b.type = 'button'; b.dataset.i = i; b.className = 'st-seat' + (name ? '' : ' none') + (shut ? ' shut' : '') + (two && i % w % 2 && i % w < w - 1 ? ' gap' : '');
      b.textContent = shut ? '?' : name;
      b.setAttribute('aria-pressed', pick === i);
      b.setAttribute('aria-label', `앞에서 ${Math.floor(i / w) + 1}번째 줄 왼쪽에서 ${i % w + 1}번째, ${shut ? '아직 안 열림' : name || '빈자리'}`);
      return b;
    }));
    $('#st-room').classList.toggle('flip', flip);
    $('#st-flip').textContent = flip ? '학생 쪽에서 보기' : '교탁 쪽에서 보기';
    $('#st-rule').textContent = cur.rule;
    $('#share').dataset.hash = 's=' + T.pack([w, two ? 1 : 0, cells, cur.rule]);
    $('#share').dataset.share = '자리표가 나왔어요. 링크를 열면 자리를 볼 수 있어요.';
  }
  function finish() {
    if (!hide) return;
    clearInterval(timer); hide = null; draw(); go.disabled = false; go.textContent = '다시 뽑기'; $('#st-tools').hidden = $('#share-box').hidden = false;
    $('#st-say').textContent = '자리를 모두 정했습니다';
  }
  go.addEventListener('click', () => {
    const list = people(), n = list.length;
    const find = x => list.reduce((a, y, i) => (y === x && a.push(i), a), []);   // 이름이 같은 사람이 있으면 모두
    const f = split(front.value), pairs = apart.value.split('\n').map(split).filter(x => x.length), all = [...f, ...pairs.flat()], miss = [...new Set(all.filter(x => !find(x).length))];
    const stop = n < 2 ? '두 명 이상 넣어 주세요.' : n > MAX ? `${MAX}명까지 넣을 수 있습니다.`
      : miss.length ? `명단에 없는 이름입니다: ${miss.join(', ')}. 조건에 적은 이름을 확인하세요.`
      : pairs.some(x => x.length < 2) ? '떨어뜨릴 사람은 한 줄에 두 명 이상 적어 주세요.' : '';
    T.chk(stop); if (stop) { if (all.length && n > 1) $('#opts').open = true; $('#chk').scrollIntoView({block: 'center'}); return; }
    // 지난번 짝: 오늘보다 앞서 뽑은 마지막 자리표의 짝 (오늘 여러 번 다시 뽑아도 기준은 그대로)
    const today = T.kday(), two = pair.get() === '2';
    if (mem.now && mem.now.day !== today) mem.prev = mem.now;
    const last = avoid.checked && two && mem.prev ? mem.prev : null, ids = [];
    pairs.forEach(g => g.forEach((a, i) => g.slice(i + 1).forEach(b => find(a).forEach(p => find(b).forEach(q => { if (p !== q) ids.push([p, q]); })))));
    const o = {names: list, cols: cols.get(), pair: two, front: [...new Set(f.flatMap(find))], apart: ids, last: new Set(last ? last.pairs : [])};
    const {seats, bad} = seatDraw(o, rnd), nm = p => list[p];
    const rule = [f.length && `앞자리 ${o.front.length}명`, ids.length && `떨어뜨리기 ${ids.length}쌍`, last && '지난번 짝 피하기'].filter(Boolean).join(' · ');
    cur = {cols: o.cols, pair: two, cells: seats.map(p => p < 0 ? '' : nm(p)), rule: rule ? '넣은 조건: ' + rule : '조건 없이 무작위로 뽑았습니다'};
    T.chk(!bad.cost ? '' : '이 인원과 칸 수로는 조건을 모두 지키지 못했습니다. ' + [bad.front.length && `앞 두 줄에 못 앉은 사람: ${bad.front.map(nm).join(', ')}`,
      bad.apart.length && `붙어 앉은 사람: ${bad.apart.map(x => x.map(nm).join('·')).join(', ')}`, bad.again.length && `지난번과 같은 짝: ${bad.again.map(x => x.map(nm).join('·')).join(', ')}`].filter(Boolean).join(' / '));
    savePairs();
    pick = -1; $('#st-out').hidden = false; $('#st-say').textContent = '';
    const order = cur.cells.map((x, i) => i).filter(i => cur.cells[i]).reverse();   // 뒷줄부터 한 자리씩 열기
    hide = new Set(order); go.disabled = true; draw();
    $('#st-out').scrollIntoView({behavior: calm ? 'auto' : 'smooth', block: 'start'});
    if (calm) return finish();
    timer = setInterval(() => {
      const i = order.shift(); if (i === undefined) return finish();
      hide.delete(i); const b = board.children[i]; b.textContent = cur.cells[i]; b.classList.remove('shut'); b.classList.add('pop');
    }, Math.max(45, Math.min(150, 3600 / order.length)));
  });
  function savePairs() {
    const {cols: w, pair: two, cells} = cur;
    mem.now = {day: T.kday(), pairs: two ? cells.flatMap((x, i) => { const m = seatMate(i, w, two); return m > i && x && cells[m] ? [pairKey(x, cells[m])] : []; }) : []};
    keep();
  }
  let mine = true;   // 받은 자리표는 내 '지난번 짝'으로 저장하지 않음
  board.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (hide) { finish(); if (b) board.children[b.dataset.i].focus({preventScroll: true}); return; }   // 여는 중에 누르면 바로 모두 열기
    if (!b) return;
    const i = +b.dataset.i;
    if (pick < 0) pick = i;
    else {
      if (pick !== i) { [cur.cells[pick], cur.cells[i]] = [cur.cells[i], cur.cells[pick]]; if (!/직접 바꿈/.test(cur.rule)) cur.rule += ' · 직접 바꿈'; if (mine) savePairs(); $('#st-say').textContent = '두 자리를 바꿨습니다'; }
      pick = -1;
    }
    draw(); board.children[i].focus({preventScroll: true});
  });
  $('#st-flip').addEventListener('click', () => { flip = !flip; draw(); });
  $('#st-print').addEventListener('click', () => print());
  function fromLink() {
    let code = window.SEATS; if (!code) try { code = sessionStorage.getItem(LINK); } catch (e) {}
    const got = code && seatUnpack(T.unpack(code)); if (!got) return false;
    clearInterval(timer); hide = null; pick = -1; mine = false; cur = got; go.disabled = false;
    $('#st-out').hidden = $('#st-tools').hidden = $('#share-box').hidden = false; draw();
    $('#st-out').scrollIntoView({block: 'start'}); T.toast('받은 자리표입니다');
    return true;
  }
  go.addEventListener('click', () => { mine = true; window.SEATS = ''; try { sessionStorage.removeItem(LINK); } catch (e) {} });
  addEventListener('hashchange', () => {   // 이 화면을 연 채로 다른 자리표 링크를 붙여 넣은 때
    if (!location.hash.startsWith('#s=')) return;
    window.SEATS = location.hash.slice(3); try { sessionStorage.setItem(LINK, window.SEATS); } catch (e) {}
    history.replaceState(history.state, '', location.pathname + location.search); fromLink();
  });
  T.opts(() => { const f = split(front.value).length, a = apart.value.split('\n').filter(x => x.trim()).length;
    return `${f ? `앞자리 ${f}명` : '앞자리 없음'} · ${a ? `떨어뜨리기 ${a}줄` : '떨어뜨리기 없음'}${avoid.checked ? ' · 지난번 짝 피하기' : ''}`; });
  sync(); fromLink();
})();
