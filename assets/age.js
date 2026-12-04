// 만 나이 계산
(function(){
  const {$, comma, saveState, loadState} = T;
  const s = loadState(), b = $('#birth'), base = $('#base');
  const iso = d => new Date(d.getTime() - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
  b.value = s.b || b.dataset.def || '1995-05-15';   // 출생 연도별 페이지는 그 해로 채워 둠
  base.value = s.d || iso(new Date());
  const ZODIAC = ['원숭이', '닭', '개', '돼지', '쥐', '소', '호랑이', '토끼', '용', '뱀', '말', '양'];
  const STARS = [[120, '염소자리'], [219, '물병자리'], [321, '물고기자리'], [420, '양자리'], [521, '황소자리'], [621, '쌍둥이자리'],
                 [723, '게자리'], [823, '사자자리'], [923, '처녀자리'], [1023, '천칭자리'], [1122, '전갈자리'], [1222, '사수자리'], [1232, '염소자리']];
  const parse = v => { const [y, m, d] = v.split('-').map(Number); return {y, m, d}; };
  function run() {
    const out = $('#out');
    if (!b.value || !base.value) { out.hidden = true; return; }
    const B = parse(b.value), D = parse(base.value);
    if (b.value > base.value) { out.hidden = false; $('#big').textContent = '-'; $('#sub').textContent = '태어난 날이 기준일보다 늦습니다.'; $('#lines').innerHTML = ''; return; }
    out.hidden = false;
    let age = D.y - B.y; if (D.m < B.m || (D.m === B.m && D.d < B.d)) age--;
    const bd = new Date(B.y, B.m - 1, B.d), dd = new Date(D.y, D.m - 1, D.d);
    const lived = Math.round((dd - bd) / 864e5);
    let nb = new Date(D.y, B.m - 1, B.d); if (nb < dd) nb = new Date(D.y + 1, B.m - 1, B.d);
    const toNext = Math.round((nb - dd) / 864e5);
    const md = B.m * 100 + B.d, star = STARS.find(([lim]) => md < lim)[1];
    $('#big').textContent = `만 ${age}세`;
    $('#sub').textContent = toNext === 0 ? '오늘이 생일입니다. 축하합니다!' : `다음 생일까지 ${comma(toNext)}일 · 만 ${age + 1}세가 됩니다`;
    $('#lines').innerHTML = [['연 나이 (현재 연도 − 출생 연도)', `${D.y - B.y}세`], ['세는 나이 (예전 한국식)', `${D.y - B.y + 1}세`],
      ['살아온 날', `${comma(lived + 1)}일째`], ['띠', `${ZODIAC[B.y % 12]}띠`], ['별자리', star]]
      .map(([k, v]) => `<div class="line"><span>${k}</span><span>${v}</span></div>`).join('');
    saveState({b: b.value, d: base.value === iso(new Date()) ? '' : base.value});
    $('#share').dataset.share = `만 ${age}세`;
  }
  [b, base].forEach(e => e.addEventListener('input', run));
  run();
})();
