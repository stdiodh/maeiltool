// 이미지 압축·변환: 브라우저 안에서 처리 (파일이 서버로 가지 않음)
(function(){
  const {$, bytes, download, seg, L} = T;
  const drop = $('#drop'), pick = $('#pick'), list = $('#list'), maxw = $('#maxw'), cap = $('#cap');
  // 화질은 숫자 끌기 대신 세 가지 중 고르기. PNG는 화질 손실이 없는 형식이라 화질 고르기를 숨기고 그 이유를 알려 줌
  const qs = seg($('#q'), redo);
  qs.set('80');
  const q = {get value() { return +qs.get() || 80; }};
  const syncQ = () => {
    const png = fmt.get() === 'png';
    $('#q').closest('.field').hidden = png;
    $('#q-hint').textContent = png ? L('PNG는 화질 손실 없이 저장하므로 화질을 고르지 않습니다. 용량을 많이 줄이려면 WebP나 JPG를 고르세요.', 'PNG is lossless, so there is no quality setting. Choose WebP or JPG to make files much smaller.')
      : L('보통은 눈으로 보기에 차이가 거의 없으면서 용량이 크게 줄어듭니다.', 'Balanced looks almost the same and makes files much smaller.');
  };
  const fmt = seg($('#fmt'), () => { syncQ(); redo(); });
  const webpOk = document.createElement('canvas').toDataURL('image/webp').startsWith('data:image/webp');
  if (!webpOk) { fmt.set('jpeg'); $('#fmt [data-v=webp]').disabled = true; }
  let items = [];
  syncQ();
  maxw.addEventListener('change', redo); if (cap) cap.addEventListener('change', redo);
  drop.addEventListener('click', () => pick.click());
  drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick.click(); } });
  pick.addEventListener('change', () => { add(pick.files); pick.value = ''; });
  ['dragenter', 'dragover'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => add(e.dataTransfer.files));
  document.addEventListener('paste', e => add(e.clipboardData.files));
  $('#all').addEventListener('click', async () => {
    for (const it of items) if (it.out) { download(it.out, it.name); await new Promise(r => setTimeout(r, 300)); }
  });
  $('#clear').addEventListener('click', () => { items = []; render(); });

  function add(files) {
    for (const f of files) if (f.type.startsWith('image/') || /\.(heic|heif)$/i.test(f.name)) items.push({file: f});
    render(); pending();
  }
  let busy = false;
  async function pending() {
    if (busy) return; busy = true;
    for (let it; (it = items.find(i => !i.out && !i.err));) { await convert(it); render(); }
    busy = false;
  }
  function redo() { items.forEach(it => { it.out = null; it.err = null; }); render(); pending(); }
  async function convert(it) {
    try {
      const bmp = await T.decodeImage(it.file);   // 아이폰 HEIC도 (필요할 때만 변환 프로그램을 내려받음)
      const lim = +maxw.value || Infinity, sc = Math.min(1, lim / bmp.width);
      const w = Math.round(bmp.width * sc), h = Math.round(bmp.height * sc);
      const c = document.createElement('canvas'); c.width = w; c.height = h;
      const ctx = c.getContext('2d');
      const type = 'image/' + fmt.get();
      if (type === 'image/jpeg') { ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, w, h); }  // 투명 배경은 흰색으로
      ctx.drawImage(bmp, 0, 0, w, h);
      const enc = (cv, qq) => new Promise(r => cv.toBlob(r, type, type === 'image/png' ? undefined : qq));
      let blob = await enc(c, q.value / 100);
      // 목표 용량: 넘으면 품질을 반씩 좁혀 찾고(최저 35%), 그래도 크면 가로세로를 0.8배씩 줄여 다시 맞춤
      const lim2 = cap ? +cap.value : 0; let cw = w, ch = h, src = c;
      for (let round = 0; lim2 && blob.size > lim2 && round < 12; round++) {
        if (type !== 'image/png') {
          let lo = 0.35, hi = q.value / 100, best = null;
          for (let k = 0; k < 6; k++) { const mid = (lo + hi) / 2, b2 = await enc(src, mid); if (b2.size <= lim2) { best = b2; lo = mid; } else hi = mid; }
          if (!best) { const b2 = await enc(src, 0.35); if (b2.size <= lim2) best = b2; }
          if (best) { blob = best; break; }
        }
        cw = Math.max(1, Math.round(cw * 0.8)); ch = Math.max(1, Math.round(ch * 0.8));
        const c2 = document.createElement('canvas'); c2.width = cw; c2.height = ch;
        const x2 = c2.getContext('2d'); if (type === 'image/jpeg') { x2.fillStyle = '#fff'; x2.fillRect(0, 0, cw, ch); }
        x2.drawImage(bmp, 0, 0, cw, ch); src = c2;
        blob = await enc(src, q.value / 100);
      }
      // 압축 결과가 원본보다 크고 크기·형식이 그대로면 원본 유지
      if (blob.size >= it.file.size && sc === 1 && cw === w && it.file.type === type) blob = it.file;
      it.out = blob; it.dim = `${cw}×${ch}`;
      it.over = lim2 && blob.size > lim2;
      it.name = T.outName(items, it, fmt.get() === 'jpeg' ? 'jpg' : fmt.get());
      it.err = null;
    } catch (e) { it.err = L('이 브라우저에서 열 수 없는 형식입니다', 'This browser cannot open this format'); }
  }
  function render() {
    $('#res').hidden = !items.length;
    const done = items.filter(i => i.out), before = done.reduce((a, i) => a + i.file.size, 0), after = done.reduce((a, i) => a + i.out.size, 0);
    $('#sum').textContent = done.length ? L(`${done.length}개 · ${bytes(before)} → ${bytes(after)} (${Math.round((1 - after / before) * 100)}% 줄임)`, `${done.length} files · ${bytes(before)} → ${bytes(after)} (${Math.round((1 - after / before) * 100)}% smaller)`) : L('처리 중…', 'Working…');
    list.innerHTML = '';
    items.forEach((it, i) => {
      const li = document.createElement('li');
      if (!it.thumb) it.thumb = URL.createObjectURL(it.file);
      li.innerHTML = `<img class="th" alt="" src="${it.thumb}"><div class="nm"></div>`;
      li.querySelector('.nm').textContent = it.file.name;
      const sz = document.createElement('span'); sz.className = 'sz';
      sz.textContent = it.err ? it.err : it.out ? `${bytes(it.file.size)} → ${bytes(it.out.size)}` + (it.over ? L(' (목표보다 큼)', ' (over target)') : '') + (it.dim && cap && cap.value ? ` · ${it.dim}` : '') : '…';
      li.appendChild(sz);
      if (it.out) { const a = document.createElement('a'); a.className = 'dl'; a.textContent = L('저장', 'Save'); a.href = '#'; a.onclick = e => { e.preventDefault(); download(it.out, it.name); }; li.appendChild(a); }
      const x = document.createElement('button'); x.textContent = '✕'; x.setAttribute('aria-label', L('목록에서 빼기', 'Remove'));
      x.onclick = () => { items.splice(i, 1); render(); }; li.appendChild(x);
      list.appendChild(li);
    });
  }
})();
