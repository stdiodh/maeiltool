// QR 코드 만들기 (qrcode-generator, MIT). 입력은 서버로 가지 않음
(function(){
  const {$, seg, download, L} = T;
  qrcode.stringToBytes = qrcode.stringToBytesFuncs['UTF-8'];
  const txt = $('#qtxt'), cv = $('#qcv'), size = $('#qsize'), msg = $('#qmsg');
  const kind = seg($('#qkind'), () => { sync(); run(); });
  function sync() {
    const k = kind.get();
    $('#f-text').hidden = k === 'wifi'; $('#f-wifi').hidden = k !== 'wifi';
    $('#qtxt-lbl').textContent = k === 'url' ? L('주소 (URL)', 'Link (URL)') : L('내용', 'Text');
    txt.placeholder = k === 'url' ? 'https://' : L('QR에 담을 글', 'Text to encode');
    txt.inputMode = k === 'url' ? 'url' : 'text';
  }
  sync();
  const esc = v => v.replace(/([\\;,:"])/g, '\\$1');
  function data() {
    const k = kind.get();
    if (k === 'wifi') {
      const ss = $('#ssid').value, pw = $('#wpw').value;
      return ss ? `WIFI:T:${pw ? 'WPA' : 'nopass'};S:${esc(ss)};${pw ? `P:${esc(pw)};` : ''};` : '';
    }
    let v = txt.value.trim();
    if (k === 'url' && v && !/^[a-z][a-z0-9+.-]*:/i.test(v)) v = 'https://' + v;
    return v;
  }
  function run() {
    const d = data();
    $('#qsave').disabled = !d;
    $('#qempty').hidden = !!d;
    if (!d) { cv.hidden = true; msg.textContent = ''; return; }
    let q;
    try { q = qrcode(0, 'M'); q.addData(d); q.make(); }
    catch (e) { cv.hidden = true; $('#qempty').hidden = false; msg.textContent = L('내용이 너무 깁니다. 줄여 주세요.', 'Too long. Please shorten it.'); return; }
    const m = q.getModuleCount(), px = +size.value, cell = Math.max(1, Math.floor(px / (m + 8))), side = cell * (m + 8);
    cv.width = cv.height = side;
    const g = cv.getContext('2d');
    g.fillStyle = '#fff'; g.fillRect(0, 0, side, side); g.fillStyle = '#000';
    for (let r = 0; r < m; r++) for (let c = 0; c < m; c++) if (q.isDark(r, c)) g.fillRect((c + 4) * cell, (r + 4) * cell, cell, cell);
    cv.hidden = false; cv.style.width = Math.min(side, 280) + 'px';
    msg.textContent = L(`${side}×${side}px · 휴대폰 카메라로 비춰 확인해 보세요`, `${side}×${side}px · scan it with your phone camera to check`);
  }
  [txt, size, $('#ssid'), $('#wpw')].forEach(e => e.addEventListener('input', run));
  $('#qsave').addEventListener('click', () => cv.toBlob(b => download(b, 'qrcode.png')));
  run();
})();
