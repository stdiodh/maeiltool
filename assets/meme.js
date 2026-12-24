// 밈 짤 만들기: 사진(또는 단색 배경) + 글자를 캔버스에 그려 PNG로 저장. 사진은 서버로 보내지 않음
(function(){
  const {$, $$, seg, L, toast, download} = T;
  const cv = $('#mcv'), drop = $('#drop'), pick = $('#pick'), msg = $('#mmsg');
  const top = $('#top'), bot = $('#bot'), MAX = 1600;
  const FONT = 'Pretendard, "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", system-ui, sans-serif';
  let cx = cv.getContext('2d'), img = null, bg = null, raf = 0, cur = -1;
  // 예시: 매일툴이 직접 그린 그림(/assets/meme-ex/)에 글자를 얹은 짤. 누르면 편집 칸으로 그대로 불러옴
  const EX = [
    {s: 'classic', t: L('이번 주말 계획: 운동, 독서, 대청소', 'Weekend plan: gym, reading, deep clean'), b: L('현재 상태: 충전 중인 감자', 'Current status: potato, charging')},
    {s: 'caption', t: L("알람 다섯 개를 전부 끄고 '딱 5분만' 한 사람의 현재 시각", "Me after snoozing all five alarms for 'just five more minutes'"), b: ''},
    {s: 'caption', t: L("팀플 단톡방에 '다들 의견 주세요' 보낸 지 3시간째", "Three hours after asking the group chat 'any thoughts, everyone?'"), b: ''},
    {s: 'classic', t: L('월급 들어왔다!', 'Payday!'), b: L('카드값: 잘 받아 갑니다', 'Credit card bill: got it, thanks')}];
  const exImg = [];
  function exLoad(i) {
    if (!exImg[i]) { const im = new Image(); im.src = `/assets/meme-ex/${i + 1}.svg`; exImg[i] = im.decode().then(() => im); exImg[i].catch(() => { exImg[i] = null; }); }
    return exImg[i];
  }
  const style = seg($('#mstyle'), () => { syncStyle(); draw(); });
  $('#msize').dataset.value = 'm';
  const size = seg($('#msize'), draw);
  function syncStyle() {
    const cap = style.get() === 'caption';
    $('#f-bot').hidden = cap;
    $('#top-lbl').textContent = cap ? L('캡션 글자', 'Caption') : L('위 글자', 'Top text');
  }
  function ready() { return !!(img || bg); }
  function wrap(text, maxW) {
    const out = [];
    for (const para of text.split('\n')) {
      let line = '';
      for (const w of para.split(' ')) {
        const t = line ? line + ' ' + w : w;
        if (cx.measureText(t).width <= maxW || !line) line = t; else { out.push(line); line = w; }
        while (cx.measureText(line).width > maxW && line.length > 1) {   // 띄어쓰기 없는 긴 글은 글자 단위로 자름
          let k = line.length - 1; while (k > 1 && cx.measureText(line.slice(0, k)).width > maxW) k--;
          out.push(line.slice(0, k)); line = line.slice(k);
        }
      }
      out.push(line);
    }
    return out.filter((l, i, a) => l || a.length === 1);
  }
  // 글자가 maxLines 줄 안에 들어가도록 크기를 줄여 가며 맞춤
  function fit(text, W, base, maxLines) {
    let fs = base, lines;
    for (; fs > 12; fs = Math.floor(fs * 0.9)) {
      cx.font = `800 ${fs}px ${FONT}`; lines = wrap(text, W);
      if (lines.length <= maxLines) break;
    }
    return {fs, lines};
  }
  function draw() { cancelAnimationFrame(raf); raf = requestAnimationFrame(render); }
  function render() {
    if (!ready()) return;
    const cap = style.get() === 'caption';
    paint(cv, {img, bg, cap, mul: {s: .065, m: .085, l: .11}[size.get()] || .085, t1: top.value.trim(), t2: cap ? '' : bot.value.trim()});
    $('#msave').disabled = $('#mshare').disabled = false;
  }
  // 캔버스 c에 짤 하나를 그림 (편집 미리보기와 예시 미리보기가 같은 함수를 씀)
  function paint(c, {img, bg, cap, mul, t1, t2}) {
    const keep = cx; cx = c.getContext('2d');
    let iw = 1080, ih = 1080;
    if (img) { const r = Math.min(1, MAX / Math.max(img.naturalWidth, img.naturalHeight)); iw = Math.round(img.naturalWidth * r); ih = Math.round(img.naturalHeight * r); }
    const W = iw, base = Math.max(18, Math.round(W * mul)), pad = Math.round(W * 0.04), cv = c;
    if (cap) {
      const {fs, lines} = t1 ? fit(t1, W - pad * 2, Math.round(base * 0.8), 5) : {fs: 0, lines: []};
      const lh = Math.round(fs * 1.3), band = lines.length ? lines.length * lh + pad * 2 : 0;
      cv.width = W; cv.height = ih + band;
      cx.fillStyle = '#FFFFFF'; cx.fillRect(0, 0, W, band);
      paintBase(img, bg, 0, band, iw, ih);
      cx.font = `800 ${fs}px ${FONT}`; cx.fillStyle = '#0F172A'; cx.textAlign = 'left'; cx.textBaseline = 'top';
      lines.forEach((l, i) => cx.fillText(l, pad, pad + i * lh + fs * 0.08));
    } else {
      cv.width = W; cv.height = ih;
      paintBase(img, bg, 0, 0, iw, ih);
      const light = !img && bg === '#FFFFFF';
      const put = (text, atTop) => {
        if (!text) return;
        const {fs, lines} = fit(text, W - pad * 2, base, 3), lh = Math.round(fs * 1.15);
        cx.font = `800 ${fs}px ${FONT}`; cx.textAlign = 'center'; cx.textBaseline = 'top'; cx.lineJoin = 'round';
        cx.lineWidth = Math.max(2, fs / 7); cx.strokeStyle = light ? '#FFFFFF' : '#000000'; cx.fillStyle = light ? '#0F172A' : '#FFFFFF';
        const y0 = atTop ? pad : ih - pad - lines.length * lh;
        if (!light) lines.forEach((l, i) => cx.strokeText(l, W / 2, y0 + i * lh));   // 테두리를 먼저 다 그리고 글자를 얹어 줄끼리 겹쳐도 또렷하게
        lines.forEach((l, i) => cx.fillText(l, W / 2, y0 + i * lh));
      };
      put(t1, true); put(t2, false);
    }
    cx = keep;
  }
  function paintBase(img, bg, x, y, w, h) {
    if (img) cx.drawImage(img, x, y, w, h);
    else { cx.fillStyle = bg; cx.fillRect(x, y, w, h); }
  }
  function show() {
    $('#mbox').hidden = false; drop.hidden = true; $('#bgs').hidden = true; $('#mnew').hidden = false; $('#mback').hidden = false;
    if ($('#mex')) $('#mex').hidden = true;
    $('#mnext').hidden = cur < 0;
    msg.textContent = ''; draw();
    // 휴대폰 뒤로 가기를 누르면 페이지를 떠나지 않고 처음(사진·예시 고르기) 화면으로 돌아감
    if (!(history.state && history.state.memeEdit)) history.pushState(Object.assign({}, history.state, {memeEdit: 1}), '');
  }
  function reset() {
    if (img) URL.revokeObjectURL(img.src);
    if (cur >= 0) { top.value = ''; bot.value = ''; }   // 예시 글자는 지우고, 직접 쓴 글자는 남김
    img = null; bg = null; cur = -1;
    $('#mbox').hidden = true; $('#mback').hidden = true; $('#mnew').hidden = true; $('#mnext').hidden = true;
    drop.hidden = false; $('#bgs').hidden = false; if ($('#mex')) $('#mex').hidden = false;
    $('#msave').disabled = $('#mshare').disabled = true; msg.textContent = '';
    if (drop.getBoundingClientRect().top < 70) drop.scrollIntoView({block: 'start'});
    drop.focus({preventScroll: true});
  }
  addEventListener('popstate', () => { if (!$('#mbox').hidden && !(history.state && history.state.memeEdit)) reset(); });
  $('#mback').addEventListener('click', () => { if (history.state && history.state.memeEdit) history.back(); else reset(); });
  async function useEx(i) {
    let im;
    try { im = await exLoad(i); } catch (e) { msg.textContent = L('예시 그림을 불러오지 못했습니다. 잠시 뒤 다시 눌러 주세요.', 'Could not load the example. Please try again.'); return; }
    if (img) URL.revokeObjectURL(img.src);
    const e = EX[i];
    img = im; bg = null; cur = i;
    style.set(e.s); syncStyle(); top.value = e.t; bot.value = e.b;
    show();
    const box = $('#mback');
    if (box.getBoundingClientRect().top < 70) box.scrollIntoView({block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  }
  // 예시 미리보기: 실제 편집기와 같은 방식으로 글자를 얹어 작은 그림으로 만듦
  async function thumbs() {
    const big = document.createElement('canvas');
    for (let i = 0; i < EX.length; i++) {
      const els = $$(`[data-ex-img="${i}"]`);
      if (!els.length) continue;
      let im; try { im = await exLoad(i); } catch (e) { continue; }
      const e = EX[i];
      paint(big, {img: im, bg: null, cap: e.s === 'caption', mul: .085, t1: e.t, t2: e.b});
      const sm = document.createElement('canvas'), k = 540 / big.width;
      sm.width = 540; sm.height = Math.round(big.height * k);
      sm.getContext('2d').drawImage(big, 0, 0, sm.width, sm.height);
      const b = await new Promise(r => sm.toBlob(r, 'image/jpeg', .9));
      if (!b) continue;
      const u = URL.createObjectURL(b);
      els.forEach(el => { el.src = u; el.width = sm.width; el.height = sm.height; });
    }
  }
  async function load(file) {
    if (!file || !/^image\//.test(file.type)) { msg.textContent = L('사진 파일만 쓸 수 있습니다.', 'Please choose an image file.'); return; }
    const url = URL.createObjectURL(file), im = new Image();
    im.src = url;
    try { await im.decode(); } catch (e) { URL.revokeObjectURL(url); msg.textContent = L('이 사진은 열 수 없습니다. JPG나 PNG로 바꿔 다시 시도하세요.', 'Cannot open this image. Try a JPG or PNG.'); return; }
    if (img) URL.revokeObjectURL(img.src);
    img = im; bg = null; cur = -1; show();
  }
  drop.addEventListener('click', () => pick.click());
  drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick.click(); } });
  pick.addEventListener('change', () => { load(pick.files[0]); pick.value = ''; });
  ['dragenter', 'dragover'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => load(e.dataTransfer.files[0]));
  document.addEventListener('paste', e => { const f = [...(e.clipboardData?.files || [])].find(f => /^image\//.test(f.type)); if (f) { e.preventDefault(); load(f); } });
  $$('[data-bg]').forEach(b => b.addEventListener('click', () => { img = null; bg = b.dataset.bg; cur = -1; show(); top.focus({preventScroll: true}); }));
  $('#mnew').addEventListener('click', () => pick.click());
  $$('[data-ex]').forEach(b => b.addEventListener('click', () => useEx(+b.dataset.ex)));
  $('#mnext').addEventListener('click', () => useEx((cur + 1) % EX.length));
  [top, bot].forEach(el => el.addEventListener('input', () => { if (!ready()) msg.textContent = L('먼저 사진이나 배경을 고르세요.', 'Choose a photo or background first.'); draw(); }));
  const blob = () => new Promise(r => { render(); cv.toBlob(r, 'image/png'); });
  $('#msave').addEventListener('click', async () => { download(await blob(), 'maeiltool-meme.png'); toast(L('저장했습니다', 'Saved')); });
  $('#mshare').addEventListener('click', async () => {
    const file = new File([await blob()], 'maeiltool-meme.png', {type: 'image/png'});
    if (navigator.canShare && navigator.canShare({files: [file]})) {
      try { await navigator.share({files: [file]}); } catch (e) { if (e.name !== 'AbortError') toast(L('공유하지 못했습니다. 저장한 뒤 사진첩에서 보내 주세요', 'Could not share. Save it, then send it from your photos')); }
    } else { download(file, file.name); toast(L('이 브라우저는 바로 공유를 지원하지 않아 저장했습니다', 'Sharing is not supported here, so it was saved')); }
  });
  syncStyle();
  if (history.state && history.state.memeEdit) { const st = Object.assign({}, history.state); delete st.memeEdit; history.replaceState(st, ''); }   // 새로 고침하면 처음 화면이므로 남은 표시를 지움
  (window.requestIdleCallback || setTimeout)(thumbs);
})();
