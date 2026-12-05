// 연차: 1년 미만은 매달 1일(최대 11일), 1년부터 15일, 3년 차부터 2년마다 1일씩 (최대 25일)
(function(){
  const {$, saveState, loadState} = T;
  const s = loadState();
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const parse = v => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); return m ? new Date(+m[1], m[2] - 1, +m[3]) : null; };
  const WD = '일월화수목금토', fmt = d => `${d.getFullYear()}. ${d.getMonth() + 1}. ${d.getDate()}.(${WD[d.getDay()]})`;
  // 1월 31일 + 1개월 = 2월 마지막 날 (없는 날짜는 그달 말일로)
  const addM = (d, k) => { const y = d.getFullYear(), m = d.getMonth() + k, last = new Date(y, m + 1, 0).getDate(); return new Date(y, m, Math.min(d.getDate(), last)); };
  const yearly = y => Math.min(25, 15 + Math.floor((y - 1) / 2));   // y년 근무를 마쳤을 때 생기는 연차
  const join = $('#join'), base = $('#base'), today = new Date();
  join.value = s.j || iso(addM(today, -15)); base.value = s.b || iso(today);
  function run() {
    const out = $('#out'), a = parse(join.value), b = parse(base.value);
    if (!a || !b) { out.hidden = true; return; }
    out.hidden = false;
    const big = $('#big'), sub = $('#sub'), lines = $('#lines');
    if (b < a) { big.textContent = '-'; sub.textContent = '기준일이 입사일보다 앞입니다. 날짜를 확인해 주세요.'; lines.innerHTML = ''; return; }
    let m = 0; while (addM(a, m + 1) <= b) m++;                       // 다 채운 개월 수
    const y = Math.floor(m / 12), rm = m % 12;
    const L = [['근속 기간', y ? `${y}년 ${rm}개월` : `${rm}개월`]];
    let total = Math.min(11, m);
    for (let k = 1; k <= y; k++) total += yearly(k);
    if (y === 0) {
      const now = Math.min(11, m);
      big.textContent = now + '일';
      sub.textContent = `입사 1년 미만 · 한 달 개근할 때마다 1일 (최대 11일)`;
      L.push(m < 11 ? ['다음 1일이 생기는 날', fmt(addM(a, m + 1))] : ['첫해 연차', '11일 모두 생김']);
      L.push(['1년을 채우면', `${fmt(addM(a, 12))}에 15일`]);
      L.push(['첫해 끝까지 생기는 연차', '11일']);
    } else {
      big.textContent = yearly(y) + '일';
      sub.textContent = `${fmt(addM(a, 12 * y))}에 생긴 ${y + 1}년 차 연차`;
      L.push(['다음 연차', `${fmt(addM(a, 12 * (y + 1)))}에 ${yearly(y + 1)}일`]);
      if (yearly(y) < 25) { let k = y; while (yearly(k) < 25) k++; L.push(['25일이 되는 해', `${addM(a, 12 * k).getFullYear()}년`]); }
      if (y === 1) L.push(['첫해 월 단위 연차', '11일 (따로 생김)']);
    }
    L.push(['지금까지 생긴 연차 합계', total + '일']);
    lines.innerHTML = L.map(([k, v]) => `<div class="line"><span>${k}</span><span>${v}</span></div>`).join('');
    saveState({j: join.value, b: base.value === iso(today) ? '' : base.value});
    $('#share').dataset.share = `입사 ${y ? y + '년 ' + rm + '개월' : rm + '개월'} 차, 지금 연차 ${big.textContent}`;
  }
  [join, base].forEach(e => e.addEventListener('input', run));
  run();
})();
