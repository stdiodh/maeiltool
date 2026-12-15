// 마감 플래너: 마감일까지 남은 분량을 하루치로 나누고, 날마다 한 만큼을 이 기기에 기록
(function(){
  const {$, comma, seg, saveState, loadState} = T;
  const s = loadState();
  const D = 864e5, today = new Date(); today.setHours(0, 0, 0, 0);
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const parse = v => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); return m ? new Date(+m[1], m[2] - 1, +m[3]) : null; };
  const WD = '일월화수목금토', fmt = d => `${d.getMonth() + 1}월 ${d.getDate()}일(${WD[d.getDay()]})`;
  const n = el => Math.max(0, +String(el.value).replace(/[^\d.]/g, '') || 0);
  const due = $('#due'), goal = $('#goal'), wdone = $('#wdone'), txt = $('#txt'), total = $('#total'), sdone = $('#sdone'), hours = $('#hours'), rev = $('#rev');
  // 기록은 서버가 아니라 이 기기에만 (글 내용은 저장하지 않고 글자수만)
  const LK = 'maeiltool.deadline', lr = () => { try { return JSON.parse(localStorage.getItem(LK)) || {}; } catch (e) { return {}; } };
  const lw = o => { try { localStorage.setItem(LK, JSON.stringify(o)); } catch (e) {} };
  const saved = lr();
  const mode = seg($('#mode'), () => { sync(); run(); });
  if (s.m || saved.m) mode.set(s.m || saved.m);
  due.value = s.d || saved.d || iso(new Date(today.getTime() + 14 * D));
  if (s.g || saved.g) goal.value = s.g || saved.g; if (s.t || saved.t) total.value = s.t || saved.t;
  if (s.h) hours.value = s.h; if (s.r) rev.value = s.r;
  const last = h => { const k = Object.keys(h || {}).sort().pop(); return k ? h[k] : ''; };
  wdone.value = s.w || last(saved.hw) || '0'; sdone.value = s.s || last(saved.hs) || '0';
  // 글자수: 글자수 세기와 같은 방식 (이모지·결합 문자도 1자, 공백 포함)
  const sg = window.Intl && Intl.Segmenter ? new Intl.Segmenter('ko', {granularity: 'grapheme'}) : null;
  const chars = t => sg ? [...sg.segment(t)].length : [...t].length;
  txt.addEventListener('input', () => {
    const c = chars(txt.value), ns = chars(txt.value.replace(/\s/g, ''));
    $('#tc').textContent = txt.value ? `${comma(c)}자 (공백 제외 ${comma(ns)}자) · 아래 칸에 넣었습니다` : '';
    if (txt.value) wdone.value = c;
    run(true);
  });
  let touched = false;
  [due, goal, wdone, total, sdone, hours, rev].forEach(e => e.addEventListener('input', () => run(true)));
  function sync() {
    const w = mode.get() === 'write';
    $('#w-box').hidden = !w; $('#s-box').hidden = w;
    $('#due-lbl').textContent = w ? '마감일' : '시험일';
    $('#rev-lbl').textContent = w ? '마지막에 남겨 둘 퇴고 날' : '마지막에 남겨 둘 복습 날';
  }
  function run(user) {
    if (user) touched = true;
    const w = mode.get() === 'write', d = parse(due.value);
    const all = w ? n(goal) : n(total), done = Math.min(w ? n(wdone) : n(sdone), all || Infinity), unit = w ? '자' : '쪽';
    T.chk(d && d < today ? '마감일이 이미 지났습니다. 날짜를 확인해 주세요.' : all && (w ? n(wdone) : n(sdone)) > all ? `이미 목표(${comma(all)}${unit})보다 많이 했습니다. 다 끝났다면 축하합니다!` : '');
    const out = $('#out');
    if (!d || d < today || !all) { out.hidden = true; $('#focus-box').hidden = true; return; }
    out.hidden = false; $('#focus-box').hidden = false;
    const left = Math.round((d - today) / D), rem = all - done;
    // 오늘부터 마감 전날까지 일하고, 마지막 며칠은 퇴고·복습으로 남김. 마감 당일이면 오늘 하루뿐
    const work = Math.max(1, left - Math.min(Math.round(n(rev)), Math.max(0, left - 1)));
    const per = Math.ceil(rem / work), h = n(hours), pomo = Math.max(1, Math.round(h * 60 / 30));
    $('#k').textContent = w ? '마감까지' : '시험까지';
    $('#big').textContent = left ? `D-${left}` : '오늘 마감';
    $('#sub').textContent = rem ? `오늘부터 하루 ${comma(per)}${unit}씩 하면 됩니다` : '목표를 다 채웠습니다. 남은 날은 다듬는 데 쓰세요';
    const pct = Math.round(done / all * 100);
    $('#lines').innerHTML = [
      [w ? '마감일' : '시험일', fmt(d)], ['진행', `${comma(done)} / ${comma(all)}${unit} (${pct}%)`], ['남은 분량', comma(rem) + unit],
      ['하루 분량', rem ? `${comma(per)}${unit} × ${work}일` : '-'], [w ? '퇴고 날' : '복습 날', `${left - work >= 0 ? left - work : 0}일`],
      h ? ['집중 시간', `하루 ${h}시간 · 25분×${pomo}번`] : null,
    ].filter(Boolean).map(([k, v]) => `<div class="line"><span>${k}</span><span>${v}</span></div>`).join('') +
      `<div class="bar" role="progressbar" aria-label="진행률" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"><i class="net" style="width:${pct}%"></i></div>`;
    saveState({m: w ? '' : 'study', d: due.value, g: w ? n(goal) : '', t: w ? '' : n(total), w: w ? n(wdone) : '', s: w ? '' : n(sdone), h: h === 2 ? '' : h, r: n(rev) === 1 ? '' : n(rev)});
    $('#share').dataset.share = `${w ? '마감' : '시험'}까지 ${$('#big').textContent} · 하루 ${comma(per)}${unit}씩`;
    if (touched && done > 0) {   // 사람이 값을 넣었을 때만 오늘 기록을 남김 (그냥 열어 보거나 탭만 바꾼 것은 기록하지 않음)
      const o = lr(), key = w ? 'hw' : 'hs';
      o.m = w ? '' : 'study'; o.d = due.value; if (w) o.g = n(goal); else o.t = n(total);
      o[key] = o[key] || {}; o[key][iso(today)] = done;
      Object.keys(o[key]).sort().slice(0, -30).forEach(k => delete o[key][k]);   // 최근 30일만
      lw(o);
    }
    log();
  }
  function log() {
    const w = mode.get() === 'write', h = lr()[w ? 'hw' : 'hs'] || {}, ks = Object.keys(h).sort(), unit = w ? '자' : '쪽';
    $('#log').hidden = !ks.length;
    if (!ks.length) return;
    $('#loglines').innerHTML = ks.slice(-7).reverse().map(k => {
      const i = ks.indexOf(k), diff = i ? h[k] - h[ks[i - 1]] : null, d = parse(k);
      return `<div class="line"><span>${fmt(d)}${k === iso(today) ? ' · 오늘' : ''}</span><span>${comma(h[k])}${unit}${diff ? ` <small class="dl-diff">${diff > 0 ? '+' : ''}${comma(diff)}</small>` : ''}</span></div>`;
    }).join('');
  }
  $('#logclr').addEventListener('click', () => { const o = lr(); delete o[mode.get() === 'write' ? 'hw' : 'hs']; lw(o); log(); });
  sync(); run();
  T.opts(() => `하루 ${n(hours)}시간 · 마지막 ${n(rev)}일은 ${mode.get() === 'write' ? '퇴고' : '복습'}`);
})();
