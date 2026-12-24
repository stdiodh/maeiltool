// 동영상 → GIF: 영상 구간을 서버(ffmpeg)로 보내 변환
(function(){
  const {$, bytes, download, L} = T;
  const MAX = 50 * 1024 * 1024;
  const drop = $('#drop'), pick = $('#pick'), vid = $('#vid'), st = $('#st'), du = $('#du'), wd = $('#wd'), fps = $('#fps'), go = $('#go'), msg = $('#msg');
  let file = null;
  drop.addEventListener('click', () => pick.click());
  drop.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick.click(); } });
  pick.addEventListener('change', () => { pick.files[0] && use(pick.files[0]); pick.value = ''; });
  ['dragenter', 'dragover'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => e.dataTransfer.files[0] && use(e.dataTransfer.files[0]));
  function use(f) {
    $('#out').hidden = true;
    if (!f.type.startsWith('video/') && !/\.(mp4|mov|webm|m4v|avi|mkv)$/i.test(f.name)) { msg.textContent = L('동영상 파일만 넣을 수 있습니다.', 'Please choose a video file.'); return; }
    if (f.size > MAX) { msg.textContent = L(`파일이 너무 큽니다 (${bytes(f.size)}). 50MB 이하만 변환할 수 있습니다.`, `File too large (${bytes(f.size)}). Max 50MB.`); return; }
    file = f; msg.textContent = '';
    vid.src = URL.createObjectURL(f); $('#opts').hidden = false;
    $('#fname').textContent = `${f.name} · ${bytes(f.size)}`;
    st.value = 0; go.disabled = false;
  }
  vid.addEventListener('loadedmetadata', () => { $('#len').textContent = isFinite(vid.duration) ? L(`영상 길이 ${vid.duration.toFixed(1)}초`, `Length ${vid.duration.toFixed(1)}s`) : ''; });
  $('#here').addEventListener('click', () => { st.value = vid.currentTime.toFixed(1); });
  go.addEventListener('click', async () => {
    if (!file) return;
    go.disabled = true; $('#out').hidden = true;
    const bar = $('#prog i'); $('#prog').hidden = false; bar.style.width = '0';
    const q = new URLSearchParams({start: st.value || 0, dur: du.value, width: wd.value, fps: fps.value, lang: document.documentElement.lang});
    try {
      const blob = await new Promise((ok, no) => {
        const x = new XMLHttpRequest();
        x.open('POST', '/api/gif?' + q); x.responseType = 'blob';
        x.upload.onprogress = e => { if (e.lengthComputable) { bar.style.width = (e.loaded / e.total * 70) + '%'; msg.textContent = L(`올리는 중… ${Math.round(e.loaded / e.total * 100)}%`, `Uploading… ${Math.round(e.loaded / e.total * 100)}%`); } };
        x.upload.onload = () => { bar.style.width = '80%'; msg.textContent = L('GIF로 바꾸는 중…', 'Converting to GIF…'); };
        x.onload = async () => x.status === 200 ? ok(x.response) : no(new Error(/^text\/plain/.test(x.getResponseHeader('Content-Type')) ? await x.response.text()   // 우리 서버의 안내만 그대로 보여 줌 (중간 서버의 오류 화면은 HTML이라 뺌)
          : L('변환하지 못했습니다. 잠시 뒤 다시 눌러 주세요.', 'Conversion failed. Please try again shortly.')));
        x.onerror = () => no(new Error(L('서버에 연결하지 못했습니다. 잠시 후 다시 시도하세요.', 'Could not reach the server. Please try again.')));
        x.send(file);
      });
      bar.style.width = '100%';
      const url = URL.createObjectURL(blob);
      $('#gif').src = url; $('#out').hidden = false;
      $('#gsize').textContent = bytes(blob.size);
      $('#save').onclick = () => download(blob, file.name.replace(/\.[^.]+$/, '') + '.gif');
      msg.textContent = '';
    } catch (e) { msg.textContent = e.message; }
    $('#prog').hidden = true; go.disabled = false;
  });
})();
