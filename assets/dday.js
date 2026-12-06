// D-day·날짜 계산: 디데이, 며칠 뒤, 두 날짜 사이, 기념일
(function(){
  const {$, comma, seg, saveState, loadState} = T;
  const s = loadState(), D = 864e5;
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const parse = v => { const [y, m, d] = v.split('-').map(Number); return new Date(y, m - 1, d); };
  const diff = (a, b) => Math.round((parse(b) - parse(a)) / D);   // 달력 날짜 차이 (서머타임 영향 없음)
  const WD = '일월화수목금토';
  const fmt = d => `${d.getFullYear()}년 ${d.getMonth() + 1}월 ${d.getDate()}일 (${WD[d.getDay()]})`;
  const today = iso(new Date());
  const d1 = $('#d1'), d2 = $('#d2'), n = $('#n'), inc = $('#inc');
  const next100 = new Date(); next100.setDate(next100.getDate() + 100);
  d1.value = s.a || today; d2.value = s.b || iso(new Date(new Date().getFullYear(), 11, 25)); n.value = s.n || '100';
  if (s.i === '1') inc.checked = true;
  let incTouched = s.i !== undefined || !!s.m;
  inc.addEventListener('change', () => incTouched = true);
  const mode = seg($('#mode'), () => { if (mode.get() === 'anniv' && !incTouched) inc.checked = true; sync(); run(); });
  if (s.m) mode.set(s.m);
  function sync() {
    const m = mode.get();
    $('#f-d2').hidden = !(m === 'dday' || m === 'diff');
    $('#f-n').hidden = m !== 'add';
    $('#f-inc').hidden = m === 'dday';
    $('#d1-lbl').textContent = {dday: '오늘 (기준일)', add: '시작일', diff: '시작일', anniv: '처음 만난 날 · 시작일'}[m];
    $('#d2-lbl').textContent = m === 'dday' ? '목표일' : '종료일';
    $('#lst').hidden = m !== 'anniv';
    const pk = $('#picks'); if (pk) pk.hidden = m !== 'dday';
  }
  // 자주 찾는 날: 누르면 목표일이 바로 바뀜. 음력·시험일은 발표된 날짜만 (해마다 추가)
  const EV = {'수능': ['2027-11-18', '2028-11-16'], '설날': ['2027-02-07', '2028-01-26'], '추석': ['2027-09-15']};
  const yr = new Date().getFullYear(), after = v => v >= today;
  const PICKS = [
    ['수능', EV['수능'].find(after)], ['설날', EV['설날'].find(after)], ['추석', EV['추석'].find(after)],
    ['크리스마스', after(`${yr}-12-25`) ? `${yr}-12-25` : `${yr + 1}-12-25`], ['새해 첫날', `${yr + 1}-01-01`]].filter(x => x[1]);
  let picked = '';
  $('#picks').replaceChildren(...PICKS.map(([k, v]) => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.textContent = k; b.dataset.d = v;
    b.addEventListener('click', () => { if (mode.get() !== 'dday') mode.set('dday'); d2.value = v; picked = k; sync(); run(); });
    return b;
  }));
  d2.addEventListener('input', () => { picked = ''; });
  sync();
  // 하루 종일 일정 한 개짜리 .ics 파일을 만들어 내려받음. 휴대폰에서는 캘린더 앱이 열림
  const cal = {list: [], ev: null, clear() { this.list = []; }, get(li) { return this.list[+li.dataset.i]; }};
  const ymd = d => iso(d).replace(/-/g, '');
  $('#ics').addEventListener('click', () => {
    if (!cal.ev) return;
    const [d, name] = cal.ev, e = new Date(d); e.setDate(e.getDate() + 1);
    const ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//maeiltool//dday//KO', 'CALSCALE:GREGORIAN', 'BEGIN:VEVENT',
      `UID:${ymd(d)}-${Date.now()}@maeiltool.com`, `DTSTAMP:${new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '')}`,
      `DTSTART;VALUE=DATE:${ymd(d)}`, `DTEND;VALUE=DATE:${ymd(e)}`, `SUMMARY:${name.replace(/[,;\\]/g, ' ')}`, 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([ics], {type: 'text/calendar;charset=utf-8'}));
    a.download = `dday-${ymd(d)}.ics`; document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  });
  function run() {
    const m = mode.get(), out = $('#out'), one = inc.checked ? 1 : 0;
    if (!d1.value || (!d2.value && (m === 'dday' || m === 'diff'))) { out.hidden = true; cal.ev = null; $('#ics').hidden = true; return; }
    out.hidden = false;
    let big = '', sub = '';
    if (m === 'dday') {
      const k = diff(d1.value, d2.value);
      big = k === 0 ? 'D-day' : k > 0 ? `D-${comma(k)}` : `D+${comma(-k)}`;
      sub = `${picked ? picked + ' · ' : ''}${fmt(parse(d2.value))}${k > 0 ? `까지 ${comma(k)}일 남았습니다` : k < 0 ? `부터 ${comma(-k)}일 지났습니다` : ' 바로 오늘입니다'}`;
    } else if (m === 'add') {
      const k = Math.round(+n.value || 0), t = parse(d1.value);
      t.setDate(t.getDate() + k - (one && k > 0 ? 1 : one && k < 0 ? -1 : 0));
      big = fmt(t);
      sub = `${fmt(parse(d1.value))}부터 ${comma(k)}일${k < 0 ? ' 전' : one ? '째 되는 날 (시작일 = 1일)' : ' 뒤'}`;
    } else if (m === 'diff') {
      const k = diff(d1.value, d2.value), t = Math.abs(k) + one;
      big = `${comma(t)}일`;
      const w = Math.floor(t / 7), r = t % 7;
      sub = `${w ? `${comma(w)}주 ${r}일 · ` : ''}약 ${(t / 30.4375).toFixed(1)}개월 · ${(t / 365.25).toFixed(2)}년${one ? ' (시작일 포함)' : ''}`;
    } else if (d1.value === today && !s.a) {
      big = '날짜를 골라 주세요'; sub = '처음 만난 날이나 시작일을 넣으면 100일·1주년이 언제인지 바로 나옵니다';
      $('#lst').innerHTML = '';
    } else {
      const k = diff(d1.value, today) + (one ? 1 : 0);
      big = k > 0 ? `${comma(k)}일째` : k === 0 ? '오늘 시작' : `D-${-k}`;
      sub = `${fmt(parse(d1.value))}부터 오늘까지`;
      const items = [];
      for (const x of [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1500, 2000, 3000]) {
        const t = parse(d1.value); t.setDate(t.getDate() + x - one);
        items.push([`${comma(x)}일`, t]);
      }
      for (let y = 1; y <= 10; y++) { const t = parse(d1.value); t.setFullYear(t.getFullYear() + y); items.push([`${y}주년`, t]); }
      items.sort((a, b) => a[1] - b[1]);
      const now = parse(today);
      cal.clear();
      $('#lst').innerHTML = items.map(([k, t]) => {
        const left = Math.round((t - now) / D);
        cal.list.push(t);
        return `<li class="${left < 0 ? 'past' : ''}" data-i="${cal.list.length - 1}"><span>${k}</span><span>${fmt(t)} · ${left === 0 ? '오늘' : left > 0 ? `D-${comma(left)}` : '지남'}</span></li>`;
      }).join('');
    }
    $('#big').textContent = big; $('#sub').textContent = sub;
    // 캘린더에 넣을 날: 디데이는 목표일, 며칠 뒤는 결과 날짜, 기념일은 다가오는 가장 가까운 날
    let ev = null;
    if (m === 'dday' && d2.value) ev = [parse(d2.value), picked || 'D-day'];
    else if (m === 'add' && !/NaN/.test(big)) { const t = parse(d1.value), k = Math.round(+n.value || 0); t.setDate(t.getDate() + k - (one && k > 0 ? 1 : one && k < 0 ? -1 : 0)); ev = [t, `${comma(k)}일${k < 0 ? ' 전' : one ? '째 되는 날' : ' 뒤'}`]; }
    else if (m === 'anniv' && $('#lst li:not(.past)')) { const li = $('#lst li:not(.past)'); ev = [cal.get(li), li.firstChild.textContent + ' 기념일']; }
    cal.ev = ev; $('#ics').hidden = !ev || isNaN(ev[0]);
    saveState({m, a: d1.value === today ? '' : d1.value, b: (m === 'dday' || m === 'diff') ? d2.value : '', n: m === 'add' ? n.value : '', i: inc.checked ? 1 : ''});
    $('#share').dataset.share = `${big} · ${sub}`;
    document.querySelectorAll('#picks .chip').forEach(b => b.setAttribute('aria-pressed', m === 'dday' && b.dataset.d === d2.value && b.textContent === picked ? 'true' : 'false'));
  }
  d1.addEventListener('input', () => { s.a = d1.value; });
  [d1, d2, n, inc].forEach(e => e.addEventListener('input', run));
  document.querySelectorAll('[data-n]').forEach(b => b.addEventListener('click', () => { n.value = b.dataset.n; run(); }));
  run();
})();
