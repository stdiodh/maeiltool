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
    for (const f of fs) if (f.type === 'application/pdf' || /\.pdf$/i.test(f.name)) files.push(f);
    loadLib(); render();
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
    go.disabled = files.length < 2;
    go.textContent = files.length < 2 ? L('PDF를 2개 이상 추가하세요', 'Add 2 or more PDFs') : L(`${files.length}개 합치기`, `Merge ${files.length} files`);
    $('#msg').textContent = '';
  }
  go.addEventListener('click', async () => {
    go.disabled = true; const msg = $('#msg'); msg.textContent = L('합치는 중…', 'Merging…');
    try {
      const {PDFDocument} = await loadLib();
      const out = await PDFDocument.create();
      for (const [i, f] of files.entries()) {
        msg.textContent = L(`합치는 중… (${i + 1}/${files.length})`, `Merging… (${i + 1}/${files.length})`);
        let src;
        try { src = await PDFDocument.load(await f.arrayBuffer(), {ignoreEncryption: true}); }
        catch (e) { throw new Error(L(`"${f.name}" 파일을 열 수 없습니다. 암호가 걸렸거나 손상된 PDF일 수 있습니다.`, `Cannot open "${f.name}". It may be password-protected or damaged.`)); }
        const pages = await out.copyPages(src, src.getPageIndices());
        pages.forEach(p => out.addPage(p));
      }
      const blob = new Blob([await out.save()], {type: 'application/pdf'});
      download(blob, 'merged.pdf');
      msg.textContent = L(`완료! ${out.getPageCount()}쪽, ${bytes(blob.size)} 파일을 저장했습니다.`, `Done! Saved ${out.getPageCount()} pages (${bytes(blob.size)}).`);
    } catch (e) { msg.textContent = e.message || L('합치지 못했습니다.', 'Could not merge the files.'); }
    go.disabled = files.length < 2;
  });
  render();
})();
