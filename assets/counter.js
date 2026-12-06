// 글자수 세기: 입력은 이 기기(localStorage)에만 임시 저장
(function(){
  const {$, comma, L} = T;
  const ta = $('#txt'), lim = $('#lim'), KEY = 'maeiltool.counter';
  try { ta.value = localStorage.getItem(KEY) || ''; } catch (e) {}
  const seg = window.Intl && Intl.Segmenter ? new Intl.Segmenter('ko', {granularity: 'grapheme'}) : null;
  const chars = s => seg ? [...seg.segment(s)].length : [...s].length;   // 이모지·결합 문자도 1자로
  function run() {
    const s = ta.value;
    const all = chars(s), noSpace = chars(s.replace(/\s/g, ''));
    let b2 = 0; for (const ch of s) b2 += ch === '\n' ? 2 : ch.charCodeAt(0) > 127 ? 2 : 1;   // 한글 2바이트, 줄바꿈 2바이트
    const b3 = new TextEncoder().encode(s).length;
    const words = (s.trim().match(/\S+/g) || []).length;
    const lines = s ? s.split('\n').length : 0;
    const paras = s.split(/\n\s*\n/).filter(p => p.trim()).length;
    $('#c-all').textContent = $('#l-all').textContent = comma(all); $('#c-ns').textContent = $('#l-ns').textContent = comma(noSpace);
    $('#c-b2').textContent = comma(b2); $('#c-b3').textContent = comma(b3);
    $('#c-w').textContent = comma(words); $('#c-l').textContent = comma(lines) + ' / ' + comma(paras);
    // 원고지 매수(200자 원고지, 글자수 기준 어림)와 읽기·말하기 시간 어림: 한국어 분당 약 500자 읽기·300자 말하기, 영어 분당 230·150단어
    const more = $('#c-more'), mins = x => x < 1 ? L('1분 안', 'under a minute') : L(`약 ${Math.round(x)}분`, `about ${Math.round(x)} min`);
    if (more) {
      more.hidden = !noSpace;
      more.textContent = !noSpace ? '' : L(`원고지(200자) 약 ${comma(Math.ceil(all / 200))}매 · 눈으로 읽기 ${mins(noSpace / 500)} · 소리 내어 읽기 ${mins(noSpace / 300)}`,
        `Reading time ${mins(words / 230)} · speaking time ${mins(words / 150)}`);
    }
    const limit = +String(lim.value).replace(/[^\d]/g, '');
    const m = $('#meter'), lf = $('#left');
    if (limit) {
      m.hidden = false; m.classList.toggle('over', all > limit);
      $('#meter i').style.width = Math.min(100, all / limit * 100) + '%';
      lf.className = all > limit ? 'over-msg' : ''; lf.textContent = all > limit ? L(`${comma(all - limit)}자 초과`, `${comma(all - limit)} over`) : L(`${comma(limit - all)}자 남음`, `${comma(limit - all)} left`);
    } else { m.hidden = true; lf.textContent = ''; }
    document.querySelectorAll('[data-lim]').forEach(b => b.setAttribute('aria-pressed', b.dataset.lim === String(limit || '') ? 'true' : 'false'));   // 고른 목표 표시
    try { localStorage.setItem(KEY, s); } catch (e) {}
  }
  ta.addEventListener('input', run); lim.addEventListener('input', run);
  document.querySelectorAll('[data-lim]').forEach(b => b.addEventListener('click', () => { lim.value = b.dataset.lim; run(); }));
  $('#copy').addEventListener('click', async () => { try { await navigator.clipboard.writeText(ta.value); T.toast(L('복사했습니다', 'Copied')); } catch (e) { ta.select(); } });
  $('#trim').addEventListener('click', () => { ta.value = ta.value.replace(/[ \t]+/g, ' ').replace(/ *\n */g, '\n').replace(/\n{3,}/g, '\n\n').trim(); run(); });
  $('#clear').addEventListener('click', async () => { if (!ta.value || await T.ask(L('입력한 글을 모두 지울까요?', 'Clear all text?'))) { ta.value = ''; run(); ta.focus(); } });
  run();
})();
