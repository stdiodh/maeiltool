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
  }
  sync();
  function run() {
    const m = mode.get(), out = $('#out'), one = inc.checked ? 1 : 0;
    if (!d1.value || (!d2.value && (m === 'dday' || m === 'diff'))) { out.hidden = true; return; }
    out.hidden = false;
    let big = '', sub = '';
    if (m === 'dday') {
      const k = diff(d1.value, d2.value);
      big = k === 0 ? 'D-day' : k > 0 ? `D-${comma(k)}` : `D+${comma(-k)}`;
      sub = `${fmt(parse(d2.value))}${k > 0 ? `까지 ${comma(k)}일 남았습니다` : k < 0 ? `부터 ${comma(-k)}일 지났습니다` : ' 바로 오늘입니다'}`;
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
      $('#lst').innerHTML = items.map(([k, t]) => {
        const left = Math.round((t - now) / D);
        return `<li class="${left < 0 ? 'past' : ''}"><span>${k}</span><span>${fmt(t)} · ${left === 0 ? '오늘' : left > 0 ? `D-${comma(left)}` : '지남'}</span></li>`;
      }).join('');
    }
    $('#big').textContent = big; $('#sub').textContent = sub;
    saveState({m, a: d1.value === today ? '' : d1.value, b: (m === 'dday' || m === 'diff') ? d2.value : '', n: m === 'add' ? n.value : '', i: inc.checked ? 1 : ''});
    $('#share').dataset.share = `${big} · ${sub}`;
  }
  d1.addEventListener('input', () => { s.a = d1.value; });
  [d1, d2, n, inc].forEach(e => e.addEventListener('input', run));
  document.querySelectorAll('[data-n]').forEach(b => b.addEventListener('click', () => { n.value = b.dataset.n; run(); }));
  run();
})();
