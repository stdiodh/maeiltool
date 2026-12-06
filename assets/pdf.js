// PDF 합치기: 브라우저 안에서 pdf-lib로 처리 (파일이 서버로 가지 않음)
(function(){
  const {$, bytes, download, L} = T;
  const drop = $('#drop'), pick = $('#pick'), list = $('#list'), go = $('#go');
  let files = [], lib = null;
  const loadLib = () => lib || (lib = new Promise((ok, no) => {
    const s = document.createElement('script'); s.src = '/assets/vendor/pdf-lib.min.js';
    s.onload = () => ok(window.PDFLib); s.onerror = no; document.head.appendChild(s);
  }));
  drop.addEventListener('click', () => pick.click());
  drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick.click(); } });
  pick.addEventListener('change', () => { add(pick.files); pick.value = ''; });
  ['dragenter', 'dragover'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => add(e.dataTransfer.files));
  function add(fs) {
    for (const f of fs) if (f.type === 'application/pdf' || /\.pdf$/i.test(f.name) || f.type.startsWith('image/') || /\.(jpe?g|png|webp|heic|heif)$/i.test(f.name)) files.push(f);
    loadLib(); render();
  }
  const isImg = f => !(f.type === 'application/pdf' || /\.pdf$/i.test(f.name));
  // 사진 한 장을 A4 한 쪽에 여백 24pt로 가운데 맞춤 (가로 사진은 가로 A4). JPG·PNG가 아니면 JPG로 바꿔 넣음
  // JPG의 EXIF 회전 값(1~8). 1이 아니면 그대로 넣으면 옆으로 누운 채 들어감
  function orient(buf) {
    const v = new DataView(buf); if (v.byteLength < 4 || v.getUint16(0) !== 0xFFD8) return 1;
    for (let o = 2; o + 4 < v.byteLength;) {
      const mk = v.getUint16(o), len = v.getUint16(o + 2);
      if (mk === 0xFFE1 && v.getUint32(o + 4) === 0x45786966) {
        const t = o + 10, le = v.getUint16(t) === 0x4949, n = v.getUint16(t + v.getUint32(t + 4, le), le);
        for (let i = 0; i < n; i++) { const e = t + v.getUint32(t + 4, le) + 2 + i * 12; if (e + 10 > v.byteLength) break; if (v.getUint16(e, le) === 0x0112) return v.getUint16(e + 8, le); }
        return 1;
      }
      if ((mk & 0xFF00) !== 0xFF00 || mk === 0xFFDA) break;
      o += 2 + len;
    }
    return 1;
  }
  async function addImage(out, f) {
    const PDFLib = await loadLib();
    let buf = await f.arrayBuffer(), img;
    try {
      if (f.type === 'image/png' || /\.png$/i.test(f.name)) img = await out.embedPng(buf);
      else if ((f.type === 'image/jpeg' || /\.jpe?g$/i.test(f.name)) && orient(buf) === 1) img = await out.embedJpg(buf);   // 세로로 찍은 휴대폰 사진(회전 정보 있음)은 아래에서 바로 세워 넣음
    } catch (e) { img = null; }
    if (!img) {
      // A4에 넣기에는 긴 변 4000px(약 340dpi)이면 충분해 그보다 큰 사진은 줄여 메모리를 아낌
      const bmp = await T.decodeImage(f), k = Math.min(1, 4000 / Math.max(bmp.width, bmp.height));
      const {c, x: g} = T.bigCanvas(Math.round(bmp.width * k), Math.round(bmp.height * k));
      g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(bmp, 0, 0, c.width, c.height);
      const b = await new Promise(r => c.toBlob(r, 'image/jpeg', 0.92)); T.freeCanvas(c); if (bmp.close) bmp.close();
      img = await out.embedJpg(await b.arrayBuffer());
    }
    const land = img.width > img.height, W = land ? 841.89 : 595.28, H = land ? 595.28 : 841.89, M = 24;
    const sc = Math.min((W - 2 * M) / img.width, (H - 2 * M) / img.height), w = img.width * sc, h = img.height * sc;
    const page = out.addPage([W, H]); page.drawImage(img, {x: (W - w) / 2, y: (H - h) / 2, width: w, height: h});
  }
  function render() {
    list.innerHTML = '';
    files.forEach((f, i) => {
      const li = document.createElement('li');
      li.innerHTML = `<span class="sz">${i + 1}</span><div class="nm"></div><span class="sz">${bytes(f.size)}</span>`;
      li.querySelector('.nm').textContent = f.name;
      [['↑', L('위로', 'Move up'), -1], ['↓', L('아래로', 'Move down'), 1]].forEach(([t, l, d]) => {
        const b = document.createElement('button'); b.textContent = t; b.setAttribute('aria-label', l);
        b.disabled = !files[i + d]; b.onclick = () => { [files[i], files[i + d]] = [files[i + d], files[i]]; render(); };
        li.appendChild(b);
      });
      const x = document.createElement('button'); x.textContent = '✕'; x.setAttribute('aria-label', L('빼기', 'Remove'));
      x.onclick = () => { files.splice(i, 1); render(); }; li.appendChild(x);
      list.appendChild(li);
    });
    const ok = files.length >= 2 || files.some(isImg);   // 사진은 한 장만 있어도 PDF로 만들 수 있음
    go.disabled = !ok;
    go.textContent = !ok ? L('PDF나 사진을 2개 이상 추가하세요', 'Add 2 or more files') : files.length === 1 ? L('PDF로 만들기', 'Make a PDF') : L(`${files.length}개 합치기`, `Merge ${files.length} files`);
    $('#msg').textContent = '';
  }
  go.addEventListener('click', async () => {
    go.disabled = true; const msg = $('#msg'); msg.textContent = L('합치는 중…', 'Merging…');
    try {
      const {PDFDocument} = await loadLib();
      const out = await PDFDocument.create();
      for (const [i, f] of files.entries()) {
        msg.textContent = L(`합치는 중… (${i + 1}/${files.length})`, `Merging… (${i + 1}/${files.length})`);
        if (isImg(f)) {
          try { await addImage(out, f); } catch (e) { throw new Error(L(`"${f.name}" 사진을 열 수 없습니다. 이 브라우저에서 지원하지 않는 형식일 수 있습니다.`, `Cannot open "${f.name}". This browser may not support that image format.`)); }
          continue;
        }
        let src;
        try { src = await PDFDocument.load(await f.arrayBuffer(), {ignoreEncryption: true}); }
        catch (e) { throw new Error(L(`"${f.name}" 파일을 열 수 없습니다. 손상되었거나 PDF가 아닌 파일일 수 있습니다.`, `Cannot open "${f.name}". It may be damaged or not a PDF.`)); }
        if (src.isEncrypted) throw new Error(L(`"${f.name}" 파일은 보호(암호)가 걸린 PDF라 합칠 수 없습니다. 이 PDF를 열고 인쇄 메뉴에서 'PDF로 저장'을 고르면 보호가 풀린 사본이 생기니, 그 파일을 넣어 주세요.`,
          `"${f.name}" is protected (encrypted), so it cannot be merged. Open it, choose Print and then "Save as PDF" to make an unprotected copy, and add that file instead.`));
        const pages = await out.copyPages(src, src.getPageIndices());
        pages.forEach(p => out.addPage(p));
      }
      const blob = new Blob([await out.save()], {type: 'application/pdf'});
      download(blob, 'merged.pdf');
      msg.textContent = L(`완료! ${out.getPageCount()}쪽, ${bytes(blob.size)} 파일을 저장했습니다.`, `Done! Saved ${out.getPageCount()} pages (${bytes(blob.size)}).`);
    } catch (e) { msg.textContent = e.message || L('합치지 못했습니다.', 'Could not merge the files.'); }
    go.disabled = !(files.length >= 2 || files.some(isImg));
  });
  render();
})();
