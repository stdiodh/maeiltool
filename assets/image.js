// 이미지 압축·변환: 브라우저 안에서 처리 (파일이 서버로 가지 않음)
(function(){
  const {$, bytes, download, seg, L} = T;
  const drop = $('#drop'), pick = $('#pick'), list = $('#list'), q = $('#q'), qv = $('#qv'), maxw = $('#maxw');
  const fmt = seg($('#fmt'), redo);
  const webpOk = document.createElement('canvas').toDataURL('image/webp').startsWith('data:image/webp');
  if (!webpOk) { fmt.set('jpeg'); $('#fmt [data-v=webp]').disabled = true; }
  let items = [];
  q.addEventListener('input', () => { qv.textContent = q.value + '%'; });
  q.addEventListener('change', redo); maxw.addEventListener('change', redo);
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
      const bmp = await createImageBitmap(it.file);
      const lim = +maxw.value || Infinity, sc = Math.min(1, lim / bmp.width);
      const w = Math.round(bmp.width * sc), h = Math.round(bmp.height * sc);
      const c = document.createElement('canvas'); c.width = w; c.height = h;
      const ctx = c.getContext('2d');
      const type = 'image/' + fmt.get();
      if (type === 'image/jpeg') { ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, w, h); }  // 투명 배경은 흰색으로
      ctx.drawImage(bmp, 0, 0, w, h);
      let blob = await new Promise(r => c.toBlob(r, type, type === 'image/png' ? undefined : q.value / 100));
      // 압축 결과가 원본보다 크고 크기·형식이 그대로면 원본 유지
      if (blob.size >= it.file.size && sc === 1 && it.file.type === type) blob = it.file;
      it.out = blob; it.dim = `${w}×${h}`;
      it.name = it.file.name.replace(/\.[^.]+$/, '') + '.' + (fmt.get() === 'jpeg' ? 'jpg' : fmt.get());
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
      sz.textContent = it.err ? it.err : it.out ? `${bytes(it.file.size)} → ${bytes(it.out.size)}` : '…';
      li.appendChild(sz);
      if (it.out) { const a = document.createElement('a'); a.className = 'dl'; a.textContent = L('저장', 'Save'); a.href = '#'; a.onclick = e => { e.preventDefault(); download(it.out, it.name); }; li.appendChild(a); }
      const x = document.createElement('button'); x.textContent = '✕'; x.setAttribute('aria-label', L('목록에서 빼기', 'Remove'));
      x.onclick = () => { items.splice(i, 1); render(); }; li.appendChild(x);
      list.appendChild(li);
    });
  }
})();
