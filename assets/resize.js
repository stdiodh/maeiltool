// 이미지 크기 바꾸기·자르기: 정해진 픽셀이나 비율에 맞춰 자르고 줄임. 사진은 이 기기 안에서만 처리
(function(){
  const {$, $$, seg, bytes, download, toast} = T;
  const drop = $('#drop'), pick = $('#pick'), work = $('#work'), cv = $('#pv'), ctx = cv.getContext('2d');
  const wIn = $('#rw'), hIn = $('#rh'), zoom = $('#zoom'), msg = $('#rmsg');
  let img = null, name = 'image', preset = 'id', ox = 0, oy = 0, busy = false;
  const P = {   // [가로, 세로] 픽셀. orig는 원본 비율로 가로만 정함
    id: [413, 531], half: [354, 472], sq: [1080, 1080], wide: [1920, 1080], story: [1080, 1920], orig: [1280, 0], custom: [800, 600]};
  const fmt = seg($('#rfmt'));
  drop.addEventListener('click', () => pick.click());
  drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick.click(); } });
  pick.addEventListener('change', () => { if (pick.files[0]) open(pick.files[0]); pick.value = ''; });
  ['dragenter', 'dragover'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => { const f = [...e.dataTransfer.files].find(f => f.type.startsWith('image/') || T.isHeic(f)); if (f) open(f); });
  document.addEventListener('paste', e => { const f = [...(e.clipboardData?.files || [])].find(f => f.type.startsWith('image/')); if (f) open(f); });
  async function open(f) {
    if (busy) return; busy = true;
    msg.textContent = '사진을 여는 중입니다';
    try {
      img = await T.decodeImage(f, () => { msg.textContent = '아이폰 사진(HEIC)을 여는 중입니다. 처음 한 번은 몇 초 걸립니다'; });
      name = T.baseName(f.name); ox = oy = 0; zoom.value = 1;
      work.hidden = false; drop.querySelector('b').textContent = '다른 사진 고르기';
      msg.textContent = `원본 ${img.width} × ${img.height}px · ${bytes(f.size)}`;
      setPreset(preset); work.scrollIntoView({block: 'nearest', behavior: 'smooth'});
    } catch (e) { msg.textContent = img ? `"${f.name}"은 열 수 없어 앞의 사진을 그대로 두었습니다. JPG·PNG·WebP·HEIC 사진인지 확인해 주세요.` : '이 파일은 열 수 없습니다. JPG·PNG·WebP·HEIC 사진인지 확인해 주세요.'; }
    busy = false;
  }
  // 내보낼 크기
  const size = () => {
    let w = Math.round(+wIn.value || 0), h = Math.round(+hIn.value || 0);
    if (preset === 'orig' && img) h = Math.max(1, Math.round(w * img.height / img.width));
    return [w, h];
  };
  const valid = ([w, h]) => w >= 16 && h >= 16 && w <= 8000 && h <= 8000;
  function setPreset(k) {
    preset = k;
    $$('[data-rp]').forEach(b => b.setAttribute('aria-pressed', b.dataset.rp === k));
    const [w, h] = P[k];
    if (k !== 'custom') { wIn.value = w; hIn.value = h || ''; }
    hIn.disabled = k === 'orig'; $('#rh-f').classList.toggle('off', k === 'orig');
    $('#zoom-f').hidden = k === 'orig';
    ox = oy = 0; draw();
  }
  $$('[data-rp]').forEach(b => b.addEventListener('click', () => setPreset(b.dataset.rp)));
  [wIn, hIn].forEach(e => e.addEventListener('input', () => {
    if (preset !== 'orig' && preset !== 'custom') { preset = 'custom'; $$('[data-rp]').forEach(b => b.setAttribute('aria-pressed', b.dataset.rp === 'custom')); }
    draw();
  }));
  zoom.addEventListener('input', draw);
  // 자를 때: 틀을 꽉 채우게 놓고(cover) 확대·이동. 틀 밖으로 빈 곳이 생기지 않게 제한
  function place(W, H) {
    if (preset === 'orig') return {x: 0, y: 0, w: W, h: H};
    const s = Math.max(W / img.width, H / img.height) * (+zoom.value || 1), w = img.width * s, h = img.height * s;
    ox = Math.min((w - W) / 2, Math.max(-(w - W) / 2, ox)); oy = Math.min((h - H) / 2, Math.max(-(h - H) / 2, oy));
    return {x: (W - w) / 2 + ox, y: (H - h) / 2 + oy, w, h};
  }
  function draw() {
    if (!img) return;
    const sz = size(), out = $('#rout'), save = $('#rsave');
    if (!valid(sz)) { out.textContent = '가로·세로는 16~8000px 사이로 넣어 주세요.'; save.disabled = true; cv.width = cv.height = 1; return; }
    save.disabled = false;
    const [W, H] = sz, k = Math.min(1, 640 / Math.max(W, H)), cw = Math.round(W * k), ch = Math.round(H * k);
    cv.width = cw; cv.height = ch;
    const p = place(W, H);
    ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, cw, ch);
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(img, p.x * k, p.y * k, p.w * k, p.h * k);
    cv.classList.toggle('drag', preset !== 'orig');
    out.textContent = `${W} × ${H}px로 저장합니다` + (preset === 'orig' ? ' (원본 비율 그대로)' : ' · 사진을 끌어 위치를 맞추세요');
  }
  // 끌어서 위치 맞추기 (마우스·손가락 모두)
  let drag = null;
  cv.addEventListener('pointerdown', e => { if (preset === 'orig' || !img) return; drag = {x: e.clientX, y: e.clientY, ox, oy}; cv.setPointerCapture(e.pointerId); });
  cv.addEventListener('pointermove', e => {
    if (!drag) return;
    const r = size()[0] / cv.getBoundingClientRect().width;
    ox = drag.ox + (e.clientX - drag.x) * r; oy = drag.oy + (e.clientY - drag.y) * r; draw();
  });
  ['pointerup', 'pointercancel'].forEach(t => cv.addEventListener(t, () => { drag = null; }));
  cv.addEventListener('keydown', e => {   // 키보드: 화살표로 10px씩
    const d = {ArrowLeft: [-10, 0], ArrowRight: [10, 0], ArrowUp: [0, -10], ArrowDown: [0, 10]}[e.key];
    if (!d || preset === 'orig') return; e.preventDefault(); ox += d[0]; oy += d[1]; draw();
  });
  $('#rsave').addEventListener('click', async () => {
    const [W, H] = size(); if (!img || !valid([W, H])) return;
    let cc; try { cc = T.bigCanvas(W, H); } catch (e) { return toast('이 기기에서는 이 크기로 만들 수 없습니다. 크기를 줄여 주세요'); }
    if (cc.s < 1) { T.freeCanvas(cc.c); msg.textContent = `이 기기에서는 ${W} × ${H}px 그림을 만들 수 없습니다. 가로·세로를 ${Math.floor(W * cc.s)} × ${Math.floor(H * cc.s)}px 이하로 줄여 주세요.`; return; }
    const {c, x} = cc, p = place(W, H), type = fmt.get() === 'png' ? 'image/png' : 'image/jpeg';
    if (type === 'image/jpeg') { x.fillStyle = '#fff'; x.fillRect(0, 0, W, H); }
    x.imageSmoothingQuality = 'high'; x.drawImage(img, p.x, p.y, p.w, p.h);
    const blob = await T.canvasBlob(c, type, 0.92); T.freeCanvas(c);
    if (!blob) return toast('저장하지 못했습니다. 크기를 줄여 다시 해 보세요');
    download(blob, `${name}_${W}x${H}.${type === 'image/png' ? 'png' : 'jpg'}`);
    msg.textContent = `${W} × ${H}px · ${bytes(blob.size)}로 저장했습니다`;
  });
})();
