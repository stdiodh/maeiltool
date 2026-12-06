// 수면 시간 계산: 잠드는 데 약 15분 + 수면 주기 90분 단위로, 개운하게 깰 만한 시각을 어림
(function(){
  const {$, seg} = T;
  const CYCLE = 90, FALL = 15;
  const mode = seg($('#smode'), () => { sync(); run(); }), tm = $('#stime'), list = $('#slist');
  try { const v = localStorage.getItem('maeiltool.sleep'); if (v) tm.value = v; } catch (e) {}
  const pad = n => String(n).padStart(2, '0');
  const fmt = m => { m = ((m % 1440) + 1440) % 1440; const h = Math.floor(m / 60), mi = m % 60; return `${h < 12 ? '오전' : '오후'} ${(h % 12) || 12}:${pad(mi)}`; };
  const now = () => { const d = new Date(); return d.getHours() * 60 + d.getMinutes(); };
  function sync() { const w = mode.get() === 'wake'; $('#stime-f').hidden = !w; }
  function run() {
    const w = mode.get() === 'wake', items = [];
    let t;
    if (w) { if (!tm.value) { list.replaceChildren(); return; } const [h, m] = tm.value.split(':').map(Number); t = h * 60 + m; }
    else t = now();
    for (const c of w ? [6, 5, 4, 3] : [4, 5, 6]) {
      const sleep = c * CYCLE, at = w ? t - sleep - FALL : t + FALL + sleep;
      items.push([fmt(at), `${c}번 주기 · ${sleep / 60}시간 잠`, c === 5 || c === 6]);
    }
    $('#shead').textContent = w ? `${fmt(t)}에 일어나려면 이때 누우세요` : `지금(${fmt(t)}) 누우면 이때 일어나면 개운합니다`;
    list.replaceChildren(...items.map(([a, b, good]) => {
      const li = document.createElement('li'); if (good) li.className = 'good';
      li.innerHTML = '<b></b><span></span>'; li.querySelector('b').textContent = a; li.querySelector('span').textContent = b + (good ? ' (권장)' : '');
      return li;
    }));
    if (w) try { localStorage.setItem('maeiltool.sleep', tm.value); } catch (e) {}
  }
  tm.addEventListener('input', run);
  sync(); run();
})();
