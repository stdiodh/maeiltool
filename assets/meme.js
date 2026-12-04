// 밈 짤 만들기: 사진(또는 단색 배경) + 글자를 캔버스에 그려 PNG로 저장. 사진은 서버로 보내지 않음
(function(){
  const {$, $$, seg, L, toast, download} = T;
  const cv = $('#mcv'), cx = cv.getContext('2d'), drop = $('#drop'), pick = $('#pick'), msg = $('#mmsg');
  const top = $('#top'), bot = $('#bot'), MAX = 1600;
  const FONT = 'Pretendard, "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", system-ui, sans-serif';
  let img = null, bg = null, raf = 0;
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
    const cap = style.get() === 'caption', mul = {s: .065, m: .085, l: .11}[size.get()] || .085;
    let iw = 1080, ih = 1080;
    if (img) { const r = Math.min(1, MAX / Math.max(img.naturalWidth, img.naturalHeight)); iw = Math.round(img.naturalWidth * r); ih = Math.round(img.naturalHeight * r); }
    const W = iw, base = Math.max(18, Math.round(W * mul)), pad = Math.round(W * 0.04);
    const t1 = top.value.trim(), t2 = cap ? '' : bot.value.trim();
    if (cap) {
      const {fs, lines} = t1 ? fit(t1, W - pad * 2, Math.round(base * 0.8), 5) : {fs: 0, lines: []};
      const lh = Math.round(fs * 1.3), band = lines.length ? lines.length * lh + pad * 2 : 0;
      cv.width = W; cv.height = ih + band;
      cx.fillStyle = '#FFFFFF'; cx.fillRect(0, 0, W, band);
      paintBase(0, band, iw, ih);
      cx.font = `800 ${fs}px ${FONT}`; cx.fillStyle = '#0F172A'; cx.textAlign = 'left'; cx.textBaseline = 'top';
      lines.forEach((l, i) => cx.fillText(l, pad, pad + i * lh + fs * 0.08));
    } else {
      cv.width = W; cv.height = ih;
      paintBase(0, 0, iw, ih);
      const light = !img && bg === '#FFFFFF';
      const put = (text, atTop) => {
        if (!text) return;
        const {fs, lines} = fit(text, W - pad * 2, base, 3), lh = Math.round(fs * 1.15);
        cx.font = `800 ${fs}px ${FONT}`; cx.textAlign = 'center'; cx.textBaseline = 'top'; cx.lineJoin = 'round';
        cx.lineWidth = Math.max(2, fs / 7); cx.strokeStyle = light ? '#FFFFFF' : '#000000'; cx.fillStyle = light ? '#0F172A' : '#FFFFFF';
        const y0 = atTop ? pad : ih - pad - lines.length * lh;
        lines.forEach((l, i) => { const y = y0 + i * lh; if (!light) cx.strokeText(l, W / 2, y); cx.fillText(l, W / 2, y); });
      };
      put(t1, true); put(t2, false);
    }
    $('#msave').disabled = $('#mshare').disabled = false;
  }
  function paintBase(x, y, w, h) {
    if (img) cx.drawImage(img, x, y, w, h);
    else { cx.fillStyle = bg; cx.fillRect(x, y, w, h); }
  }
  function show() {
    $('#mbox').hidden = false; drop.hidden = true; $('#bgs').hidden = true; $('#mnew').hidden = false;
    msg.textContent = ''; draw();
  }
  async function load(file) {
    if (!file || !/^image\//.test(file.type)) { msg.textContent = L('사진 파일만 쓸 수 있습니다.', 'Please choose an image file.'); return; }
    const url = URL.createObjectURL(file), im = new Image();
    im.src = url;
    try { await im.decode(); } catch (e) { URL.revokeObjectURL(url); msg.textContent = L('이 사진은 열 수 없습니다. JPG나 PNG로 바꿔 다시 시도하세요.', 'Cannot open this image. Try a JPG or PNG.'); return; }
    if (img) URL.revokeObjectURL(img.src);
    img = im; bg = null; show();
  }
  drop.addEventListener('click', () => pick.click());
  drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick.click(); } });
  pick.addEventListener('change', () => { load(pick.files[0]); pick.value = ''; });
  ['dragenter', 'dragover'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => load(e.dataTransfer.files[0]));
  document.addEventListener('paste', e => { const f = [...(e.clipboardData?.files || [])].find(f => /^image\//.test(f.type)); if (f) { e.preventDefault(); load(f); } });
  $$('[data-bg]').forEach(b => b.addEventListener('click', () => { img = null; bg = b.dataset.bg; show(); top.focus({preventScroll: true}); }));
  $('#mnew').addEventListener('click', () => pick.click());
  [top, bot].forEach(el => el.addEventListener('input', () => { if (!ready()) msg.textContent = L('먼저 사진이나 배경을 고르세요.', 'Choose a photo or background first.'); draw(); }));
  const blob = () => new Promise(r => { render(); cv.toBlob(r, 'image/png'); });
  $('#msave').addEventListener('click', async () => { download(await blob(), 'maeiltool-meme.png'); toast(L('저장했습니다', 'Saved')); });
  $('#mshare').addEventListener('click', async () => {
    const file = new File([await blob()], 'maeiltool-meme.png', {type: 'image/png'});
    if (navigator.canShare && navigator.canShare({files: [file]})) {
      try { await navigator.share({files: [file]}); } catch (e) { if (e.name !== 'AbortError') toast(L('공유하지 못했습니다', 'Could not share')); }
    } else { download(file, file.name); toast(L('이 브라우저는 바로 공유를 지원하지 않아 저장했습니다', 'Sharing is not supported here, so it was saved')); }
  });
  syncStyle();
})();
