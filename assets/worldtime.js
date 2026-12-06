// 세계 시간 변환: 고른 도시의 날짜·시각을 다른 도시 시각으로. 서머타임은 브라우저의 시간대 정보(Intl)로 반영
(function(){
  const {$} = T;
  const CITY = [['서울', 'Asia/Seoul'], ['도쿄', 'Asia/Tokyo'], ['베이징·상하이', 'Asia/Shanghai'], ['홍콩', 'Asia/Hong_Kong'], ['싱가포르', 'Asia/Singapore'],
    ['방콕·하노이', 'Asia/Bangkok'], ['뉴델리', 'Asia/Kolkata'], ['두바이', 'Asia/Dubai'], ['모스크바', 'Europe/Moscow'], ['베를린·파리', 'Europe/Berlin'],
    ['런던', 'Europe/London'], ['뉴욕', 'America/New_York'], ['시카고', 'America/Chicago'], ['로스앤젤레스', 'America/Los_Angeles'], ['밴쿠버', 'America/Vancouver'],
    ['상파울루', 'America/Sao_Paulo'], ['시드니', 'Australia/Sydney'], ['오클랜드', 'Pacific/Auckland'], ['호놀룰루', 'Pacific/Honolulu']];
  const from = $('#wfrom'), date = $('#wdate'), time = $('#wtime'), list = $('#wlist');
  from.replaceChildren(...CITY.map(([k, z]) => Object.assign(document.createElement('option'), {value: z, textContent: k})));
  try { const z = localStorage.getItem('maeiltool.wt'); if (z && CITY.some(c => c[1] === z)) from.value = z; } catch (e) {}
  // 그 시간대에서 본 순간의 '벽시계' 값
  const parts = (ms, tz) => Object.fromEntries(new Intl.DateTimeFormat('en-US', {timeZone: tz, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit'})
    .formatToParts(new Date(ms)).filter(p => p.type !== 'literal').map(p => [p.type, +p.value]));
  const offset = (ms, tz) => { const p = parts(ms, tz); return Date.UTC(p.year, p.month - 1, p.day, p.hour % 24, p.minute) - Math.floor(ms / 6e4) * 6e4; };
  // 그 도시의 날짜·시각 → 실제 순간(ms). 서머타임 경계에서도 맞도록 두 번 맞춤
  const toMs = (y, mo, d, h, mi, tz) => { const g = Date.UTC(y, mo - 1, d, h, mi); let ms = g - offset(g, tz); ms = g - offset(ms, tz); return ms; };
  const pad = n => String(n).padStart(2, '0');
  function setNow() {
    const p = parts(Date.now(), from.value);
    date.value = `${p.year}-${pad(p.month)}-${pad(p.day)}`; time.value = `${pad(p.hour % 24)}:${pad(p.minute)}`;
  }
  const WD = '일월화수목금토';
  function run() {
    if (!date.value || !time.value) { list.replaceChildren(); return; }
    const [y, mo, d] = date.value.split('-').map(Number), [h, mi] = time.value.split(':').map(Number);
    const ms = toMs(y, mo, d, h, mi, from.value), base = Date.UTC(y, mo - 1, d);
    const fromOff = offset(ms, from.value);
    list.replaceChildren(...CITY.filter(c => c[1] !== from.value).map(([k, z]) => {
      // 시차는 분 단위로 반올림해 '+5시간 30분'처럼 (인도·네팔 같은 30·45분 시차, 옛 날짜의 지방시도 깔끔하게)
      const gap = h => { const m = Math.round(h * 60); if (!m) return '같은 시각'; const a = Math.abs(m); return (m > 0 ? '+' : '−') + (a >= 60 ? Math.floor(a / 60) + '시간' : '') + (a % 60 ? (a >= 60 ? ' ' : '') + a % 60 + '분' : ''); };
      const p = parts(ms, z), day = Math.round((Date.UTC(p.year, p.month - 1, p.day) - base) / 864e5), diff = (offset(ms, z) - fromOff) / 36e5;
      const li = document.createElement('li'), h12 = p.hour % 24;
      const night = h12 < 7 || h12 >= 22;
      li.innerHTML = '<span class="wc"></span><span class="wt"><b></b><small></small></span>';
      li.querySelector('.wc').textContent = k;
      li.querySelector('b').textContent = `${h12 < 12 ? '오전' : '오후'} ${(h12 % 12) || 12}:${pad(p.minute)}`;
      const wd = WD[new Date(Date.UTC(p.year, p.month - 1, p.day)).getUTCDay()];
      li.querySelector('small').textContent = `${p.month}월 ${p.day}일 (${wd})${day ? (day > 0 ? ' · 다음 날' : ' · 전날') : ''} · ${gap(diff)}${night ? ' · 밤' : ''}`;
      if (night) li.className = 'night';
      return li;
    }));
    try { localStorage.setItem('maeiltool.wt', from.value); } catch (e) {}
  }
  from.addEventListener('change', () => { setNow(); run(); });
  [date, time].forEach(x => x.addEventListener('input', run));
  $('#wnow').addEventListener('click', () => { setNow(); run(); });
  setNow(); run();
})();
