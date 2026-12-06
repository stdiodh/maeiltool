// 사진 읽기 공통: 브라우저가 바로 못 여는 아이폰 HEIC는 그때만 변환 도구(heic-to, 약 3MB)를 내려받아 기기 안에서 풂
(function(){
  const isHeic = f => /\.(heic|heif)$/i.test(f.name) || /image\/hei[cf]/.test(f.type);
  let lib = null;
  const loadHeic = () => lib || (lib = new Promise((ok, no) => {
    const s = document.createElement('script'); s.src = '/assets/vendor/heic-to.js';
    s.onload = () => window.HeicTo ? ok(window.HeicTo) : no(new Error('heic')); s.onerror = () => { lib = null; no(new Error('heic')); };
    document.head.appendChild(s);
  }));
  T.isHeic = isHeic;
  // 사진 하나를 그릴 수 있는 그림(ImageBitmap)으로. 사진의 회전 정보(EXIF)는 반영
  T.decodeImage = async (file, onSlow) => {
    try { return await createImageBitmap(file, {imageOrientation: 'from-image'}); } catch (e) {}
    try { return await createImageBitmap(file); } catch (e) {}
    if (isHeic(file)) {
      onSlow && onSlow();
      const H = await loadHeic(), fn = typeof H === 'function' ? H : H.heicTo;
      return await fn({blob: file, type: 'bitmap'});
    }
    // 마지막 방법: img 요소로 읽기
    const url = URL.createObjectURL(file);
    try {
      const img = new Image(); img.src = url; await img.decode();
      return img;
    } finally { setTimeout(() => URL.revokeObjectURL(url), 1000); }
  };
  T.baseName = name => (name || 'image').replace(/\.[^.]+$/, '').replace(/[\\/:*?"<>|]+/g, '_').slice(0, 60) || 'image';
  // 여러 장을 한꺼번에 저장할 때 a.heic·a.png가 모두 a.jpg가 되어 덮어쓰이지 않게: 겹치면 원래 확장자(또는 순번)를 붙임
  T.outName = (list, it, ext) => {
    const base = T.baseName(it.file.name), same = list.filter(o => T.baseName(o.file.name) === base);
    if (same.length < 2) return `${base}.${ext}`;
    const own = (it.file.name.match(/\.([^.]+)$/) || [])[1] || '', dupExt = same.filter(o => o.file.name === it.file.name).length > 1;
    return `${base}_${own && !dupExt ? own.toLowerCase() : same.indexOf(it) + 1}.${ext}`;
  };
  T.canvasBlob = (cv, type, q) => new Promise(r => cv.toBlob(r, type, q));
})();
