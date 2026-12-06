// 사진 형식 바꾸기: HEIC·PNG·WebP 등을 JPG·PNG·WebP로. 크기는 그대로, 사진은 이 기기 안에서만 처리
(function(){
  const {$, seg, bytes, download} = T;
  const drop = $('#drop'), pick = $('#pick'), list = $('#list'), res = $('#res');
  let items = [], run = 0;
  const fmt = seg($('#cfmt'), () => convertAll());
  // 사파리 등 WebP로 저장하지 못하는 브라우저는 WebP 단추를 미리 막고 이유를 붙임
  if (!document.createElement('canvas').toDataURL('image/webp').startsWith('data:image/webp')) {
    const wb = $('#cfmt [data-v=webp]'); wb.disabled = true; wb.title = '이 브라우저는 WebP로 저장할 수 없습니다'; wb.textContent = 'WebP (미지원)';
  }
  drop.addEventListener('click', () => pick.click());
  drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick.click(); } });
  pick.addEventListener('change', () => { add(pick.files); pick.value = ''; });
  ['dragenter', 'dragover'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => add(e.dataTransfer.files));
  document.addEventListener('paste', e => { if (e.clipboardData?.files.length) add(e.clipboardData.files); });
  function add(fs) {
    const n = items.length;
    for (const f of fs) if (f.type.startsWith('image/') || T.isHeic(f)) items.push({file: f});
    if (items.length > n) { res.hidden = false; convertAll(); }
  }
  const ext = t => ({'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp'})[t];
  async function convertAll() {
    const my = ++run, type = 'image/' + fmt.get();
    items.forEach(it => { it.out = null; it.err = ''; });
    render();
    for (const it of items) {
      if (my !== run) return;
      try {
        const bmp = await T.decodeImage(it.file, () => { it.err = 'HEIC 여는 중…'; render(); });
        const {c, x, s} = T.bigCanvas(bmp.width, bmp.height);
        if (type === 'image/jpeg') { x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); }   // JPG는 투명 배경 대신 흰색
        x.drawImage(bmp, 0, 0, c.width, c.height);
        const out = await T.canvasBlob(c, type, 0.92);
        it.wh = `${c.width}×${c.height}`; it.small = s < 1;
        T.freeCanvas(c); if (bmp.close) bmp.close();
        if (!out || (type === 'image/webp' && out.type !== 'image/webp')) throw 0;   // WebP 저장을 못 하는 옛 브라우저
        it.out = out; it.err = '';
        it.name = T.outName(items, it, ext(type));
      } catch (e) { it.err = type === 'image/webp' ? '이 브라우저는 WebP 저장을 지원하지 않습니다' : '열 수 없는 파일입니다'; }
      if (my === run) render();
    }
  }
  function render() {
    list.replaceChildren(...items.map((it, i) => {
      const li = document.createElement('li');
      const fi = Object.assign(document.createElement('div'), {className: 'fi'}); li.append(fi);   // 이름 아래에 크기·상태
      fi.append(Object.assign(document.createElement('span'), {className: 'nm', textContent: it.out ? it.name : it.file.name}));
      fi.append(Object.assign(document.createElement('span'), {className: 'sz', textContent: it.out ? `${bytes(it.file.size)} → ${bytes(it.out.size)}` + (it.small ? ` · 이 기기 한도에 맞춰 ${it.wh}로 줄임` : '') : it.err || '바꾸는 중…'}));
      if (it.out) { const a = document.createElement('a'); a.className = 'dl'; a.href = '#'; a.textContent = '저장'; a.setAttribute('aria-label', it.name + ' 저장'); a.onclick = e => { e.preventDefault(); download(it.out, it.name); }; li.append(a); }
      const x = document.createElement('button'); x.type = 'button'; x.textContent = '×'; x.setAttribute('aria-label', '목록에서 빼기');
      x.onclick = () => { items.splice(i, 1); res.hidden = !items.length; render(); }; li.append(x);
      return li;
    }));
    const done = items.filter(x => x.out).length;
    $('#csum').textContent = items.length ? `${items.length}장 중 ${done}장 완료` : '';
    $('#call').disabled = !done;
    $('#call').textContent = done > 1 ? `모두 저장 (ZIP ${done}장)` : '저장';
  }
  $('#call').addEventListener('click', async () => {
    const done = items.filter(i => i.out);
    if (done.length === 1) return download(done[0].out, done[0].name);
    if (!done.length) return;
    const b = $('#call'); b.disabled = true;
    try { download(await T.zip(done.map(i => ({name: i.name, blob: i.out}))), `바꾼 사진 ${done.length}장.zip`); }
    finally { b.disabled = false; }
  });
  $('#cclear').addEventListener('click', () => { run++; items = []; res.hidden = true; render(); });
})();
