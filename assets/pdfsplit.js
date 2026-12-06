// PDF 나누기·쪽 빼기: 고른 쪽만 새 PDF로, 또는 한 쪽씩 따로. pdf-lib로 브라우저 안에서 처리 (파일이 서버로 가지 않음)
(function(){
  const {$, seg, bytes, download, toast} = T;
  const drop = $('#drop'), pick = $('#pick'), work = $('#work'), grid = $('#pgrid'), rng = $('#prange'), go = $('#pgo'), msg = $('#pmsg');
  let lib = null, src = null, doc = null, n = 0, name = 'document', sel = new Set();
  const loadLib = () => lib || (lib = new Promise((ok, no) => {
    const s = document.createElement('script'); s.src = '/assets/vendor/pdf-lib.min.js';
    s.onload = () => ok(window.PDFLib); s.onerror = () => { lib = null; no(); }; document.head.appendChild(s);
  }));
  const mode = seg($('#pmode'), () => sync());
  drop.addEventListener('click', () => pick.click());
  drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick.click(); } });
  pick.addEventListener('change', () => { if (pick.files[0]) open(pick.files[0]); pick.value = ''; });
  ['dragenter', 'dragover'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => { const f = [...e.dataTransfer.files].find(f => f.type === 'application/pdf' || /\.pdf$/i.test(f.name)); if (f) open(f); });
  async function open(f) {
    msg.textContent = 'PDF를 여는 중입니다';
    try {
      const L = await loadLib();
      src = await f.arrayBuffer();
      doc = await L.PDFDocument.load(src, {ignoreEncryption: false});
      n = doc.getPageCount(); name = (f.name.replace(/\.pdf$/i, '').replace(/[\\/:*?"<>|]+/g, '_').slice(0, 60)) || 'document'; sel = new Set();
      work.hidden = false; drop.querySelector('b').textContent = '다른 PDF 고르기';
      $('#pinfo').textContent = `${f.name} · ${n}쪽 · ${bytes(f.size)}`;
      msg.textContent = '';
      drawGrid(); rng.value = ''; sync();
    } catch (e) {
      msg.textContent = /encrypt/i.test(e && e.message) ? "보호(암호)가 걸린 PDF라 나눌 수 없습니다. 이 PDF를 열고 인쇄 메뉴에서 'PDF로 저장'을 고르면 보호가 풀린 사본이 생기니, 그 파일을 넣어 주세요." : 'PDF를 열 수 없습니다. 파일이 손상되었거나 PDF가 아닌 파일일 수 있습니다.';
    }
  }
  function drawGrid() {
    grid.replaceChildren(...Array.from({length: n}, (_, i) => {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'pg'; b.textContent = i + 1; b.dataset.p = i + 1;
      b.setAttribute('aria-label', `${i + 1}쪽`);
      b.addEventListener('click', () => { sel.has(i + 1) ? sel.delete(i + 1) : sel.add(i + 1); rng.value = toRange(sel); sync(); });
      return b;
    }));
  }
  // '1-3, 5' 같은 글을 쪽 번호 모음으로. 범위를 벗어나거나 잘못 쓴 부분은 알려 줌
  function parse(t) {
    const s = new Set(), bad = [];
    for (const part of t.replace(/[~–—]/g, '-').replace(/\s*-\s*/g, '-').split(/[,\s]+/).filter(Boolean)) {   // '5 ~ 7'처럼 띄어 써도, '-5'(처음부터 5쪽까지)도 알아들음
      const m = part.match(/^(\d*)(?:-(\d*))?$/);
      if (!m || part === '-' || (m[1] === '' && m[2] === undefined)) { bad.push(part); continue; }
      const a = m[1] === '' ? 1 : +m[1], b = m[2] === undefined ? a : m[2] === '' ? n : +m[2];
      if (a < 1 || b < 1 || a > n || b > n) { bad.push(part); continue; }
      for (let i = Math.min(a, b); i <= Math.max(a, b); i++) s.add(i);
    }
    return {s, bad};
  }
  function toRange(s) {
    const a = [...s].sort((x, y) => x - y), out = [];
    for (let i = 0; i < a.length; i++) { let j = i; while (a[j + 1] === a[j] + 1) j++; out.push(j > i ? `${a[i]}-${a[j]}` : `${a[i]}`); i = j; }
    return out.join(', ');
  }
  rng.addEventListener('input', () => { sel = parse(rng.value).s; sync(); });
  document.querySelectorAll('[data-pq]').forEach(b => b.addEventListener('click', () => {
    const q = b.dataset.pq;
    sel = new Set(Array.from({length: n}, (_, i) => i + 1).filter(p => q === 'odd' ? p % 2 : q === 'even' ? !(p % 2) : q === 'first' ? p === 1 : q === 'last' ? p === n : false));
    rng.value = toRange(sel); sync();
  }));
  // 저장될 쪽: 고른 쪽만 / 고른 쪽 빼고
  const pages = () => mode.get() === 'drop' ? Array.from({length: n}, (_, i) => i + 1).filter(p => !sel.has(p)) : [...sel].sort((a, b) => a - b);
  function sync() {
    const m = mode.get(), each = m === 'each', {bad} = parse(rng.value);
    $('#psel').hidden = each;
    grid.querySelectorAll('.pg').forEach(b => { const on = sel.has(+b.dataset.p); b.setAttribute('aria-pressed', on); b.classList.toggle('x', on && m === 'drop'); });
    const ps = pages(), hint = $('#phint');
    hint.textContent = bad.length ? `알아볼 수 없는 쪽 번호(${bad.slice(0, 4).join(', ')}${bad.length > 4 ? ' 등' : ''})는 뺐습니다. 1부터 ${n}까지의 쪽 번호로 적어 주세요.` : '';
    if (each) { go.textContent = `${n}쪽을 한 쪽씩 나눠 저장`; go.disabled = !n; $('#pnote').textContent = n > 1 ? `한 쪽짜리 PDF ${n}개를 ZIP 파일 하나에 담아 저장합니다.` : ''; return; }
    $('#pnote').textContent = '';
    go.textContent = !sel.size ? (m === 'drop' ? '뺄 쪽을 골라 주세요' : '저장할 쪽을 골라 주세요') : !ps.length ? '모든 쪽을 빼면 저장할 수 없습니다' : `${ps.length}쪽짜리 PDF 저장`;
    go.disabled = !sel.size || !ps.length;
  }
  go.addEventListener('click', async () => {
    if (!doc) return;
    const L = await loadLib(); go.disabled = true;
    try {
      if (mode.get() === 'each') {
        const files = [];
        for (let i = 0; i < n; i++) {
          const out = await L.PDFDocument.create(), [p] = await out.copyPages(doc, [i]); out.addPage(p);
          files.push({name: `${name}_${String(i + 1).padStart(String(n).length, '0')}.pdf`, blob: new Blob([await out.save()], {type: 'application/pdf'})});
          if (i % 10 === 9) { msg.textContent = `${i + 1} / ${n}쪽 나누는 중`; await new Promise(r => setTimeout(r, 0)); }
        }
        if (n === 1) download(files[0].blob, files[0].name);
        else download(await T.zip(files), `${name}_한쪽씩_${n}개.zip`);
        msg.textContent = n === 1 ? '1쪽짜리 PDF를 저장했습니다' : `${n}개 파일로 나눠 ZIP 하나에 담아 저장했습니다`;
      } else {
        const ps = pages(), out = await L.PDFDocument.create();
        (await out.copyPages(doc, ps.map(p => p - 1))).forEach(p => out.addPage(p));
        const blob = new Blob([await out.save()], {type: 'application/pdf'});
        download(blob, `${name}_${mode.get() === 'drop' ? 'edited' : 'p' + toRange(new Set(ps)).replace(/, /g, '_')}.pdf`.slice(0, 120));
        msg.textContent = `${ps.length}쪽 · ${bytes(blob.size)} PDF를 저장했습니다`;
      }
    } catch (e) { toast('저장하지 못했습니다. 다시 시도해 주세요'); }
    sync();
  });
})();
