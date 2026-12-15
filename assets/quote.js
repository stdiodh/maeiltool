// 견적서·거래명세서: 입력 → 합계 계산 → A4 종이를 캔버스에 그려 미리보기·PDF·인쇄에 같은 그림을 씀.
// 입력값(사업자번호·상호·금액)은 이 기기(localStorage)에만 두고, 주소·서버로 보내지 않음.
// 캔버스는 기기 글꼴로 한글을 그리므로 글꼴 파일을 받지 않아도 되고, PDF는 pdf-lib로 그림을 쪽마다 넣음 (글자 선택은 안 됨).
(function(){
  const {$, seg, comma, won, kor, download, toast} = T;
  const KEY = 'maeiltool.quote';
  const blank = () => ({n: '', s: '', q: '1', p: ''});
  const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
  const FIELDS = ['no', 'date', 'valid', 'to-n', 'to-p', 'to-t', 'to-b', 'me-b', 'me-n', 'me-p', 'me-a', 'me-c', 'me-t', 'memo'];
  let st = {k: 'q', tax: 'ex', f: {date: today(), valid: '견적일로부터 30일'}, r: [blank(), blank(), blank()]};
  try { const v = JSON.parse(localStorage.getItem(KEY) || 'null'); if (v && Array.isArray(v.r) && v.f) st = Object.assign(st, v); } catch (e) {}
  if (!st.r.length) st.r.push(blank());
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} };

  // ---------- 계산 ----------
  const toNum = v => { const x = parseFloat(String(v).replace(/[^\d.]/g, '')); return isFinite(x) ? x : 0; };
  // 한 줄: 수량 × 단가 (원 단위 반올림). 별도 = 공급가액의 10%(원 미만 버림), 포함 = 금액 ÷ 1.1을 공급가액으로(반올림), 없음 = 세액 0
  function line(r, tax) {
    const amt = Math.round(toNum(r.q) * toNum(r.p));
    if (tax === 'in') { const sup = Math.round(amt / 1.1); return {sup, vat: amt - sup}; }
    return {sup: amt, vat: tax === 'ex' ? Math.floor(amt / 10) : 0};
  }
  function totals() {
    let sup = 0, vat = 0;
    const rows = st.r.map(r => { const x = line(r, st.tax); sup += x.sup; vat += x.vat; return x; });
    return {rows, sup, vat, sum: sup + vat};
  }
  // 1375000 → '일백삼십칠만오천' (금액 위·변조를 막으려고 '일십·일백·일천'처럼 1도 씀)
  function hangul(n) {
    n = Math.floor(n);
    if (!n) return '영';
    const D = '영일이삼사오육칠팔구', S = ['', '십', '백', '천'], B = ['', '만', '억', '조', '경'];
    let out = '';
    for (let g = 0; n > 0; g++, n = Math.floor(n / 10000)) {
      const k = n % 10000; if (!k) continue;
      let part = '';
      for (let i = 3; i >= 0; i--) { const d = Math.floor(k / 10 ** i) % 10; if (d) part += D[d] + S[i]; }
      out = part + B[g] + out;
    }
    return out;
  }
  // 사업자등록번호 10자리 검증 (국세청 공개 검증식: 가중치 1,3,7,1,3,7,1,3,5)
  function bizOk(s) {
    const d = s.replace(/\D/g, ''); if (d.length !== 10) return false;
    const w = [1, 3, 7, 1, 3, 7, 1, 3, 5]; let t = 0;
    for (let i = 0; i < 9; i++) t += +d[i] * w[i];
    t += Math.floor(+d[8] * 5 / 10);
    return (10 - t % 10) % 10 === +d[9];
  }
  const bizFmt = v => { const d = v.replace(/\D/g, '').slice(0, 10); return d.length > 5 ? `${d.slice(0, 3)}-${d.slice(3, 5)}-${d.slice(5)}` : d.length > 3 ? `${d.slice(0, 3)}-${d.slice(3)}` : d; };
  const qtyTxt = v => { const x = toNum(v); return x ? x.toLocaleString('ko-KR', {maximumFractionDigits: 2}) : ''; };
  const dateTxt = v => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); return m ? `${m[1]}년 ${+m[2]}월 ${+m[3]}일` : ''; };
  if (window.QT_TEST) { window.QT_TEST({line, hangul, bizOk, bizFmt}); return; }   // 계산 함수 따로 시험할 때

  // ---------- 입력 ----------
  const kind = seg($('#q-kind'), v => { st.k = v; sync(); update(); });
  kind.set(st.k);
  const taxSeg = seg($('#q-tax'), v => { st.tax = v; update(); });
  taxSeg.set(st.tax);
  FIELDS.forEach(id => {
    const el = $('#q-' + id); if (!el) return;
    el.value = st.f[id] || '';
    el.addEventListener('input', () => {
      if (/-b$/.test(id)) { el.value = bizFmt(el.value); bizHint(id); }
      st.f[id] = el.value; update();
    });
  });
  function bizHint(id) {
    const v = st.f[id] || $('#q-' + id).value, h = $('#q-' + id + '-h');
    h.textContent = v.replace(/\D/g, '').length === 10 && !bizOk(v) ? '번호가 맞는지 한 번 더 확인해 주세요 (검증 숫자가 맞지 않습니다).' : '';
  }
  ['to-b', 'me-b'].forEach(bizHint);
  function sync() {
    const q = st.k === 'q';
    $('#q-date-lbl').textContent = q ? '견적일' : '거래일';
    $('#f-valid').hidden = !q;
    $('#q-to-h').textContent = q ? '받는 곳 (견적 받을 분)' : '공급받는자 (물건·서비스를 받는 곳)';
    $('#q-go').textContent = q ? '견적서 PDF 저장' : '거래명세서 PDF 저장';
  }

  const rows = $('#q-rows');
  const mk = (tag, props) => Object.assign(document.createElement(tag), props);
  function field(r, k, i, label, props) {
    const box = mk('div', {className: 'inp qt-' + k});
    const el = mk('input', Object.assign({value: r[k], autocomplete: 'off', placeholder: label}, props));
    el.setAttribute('aria-label', `${i + 1}번 ${label}`);
    el.addEventListener('input', () => {
      if (k === 'p') { const d = el.value.replace(/\D/g, '').replace(/^0+(?=\d)/, '').slice(0, 13); el.value = d ? Number(d).toLocaleString('ko-KR') : ''; }
      if (k === 'q') el.value = el.value.replace(/[^\d.]/g, '').slice(0, 9);
      r[k] = el.value; update();
    });
    box.append(el);
    if (k === 'p' || k === 'q') box.append(mk('span', {className: 'unit', textContent: k === 'p' ? '원' : '수량'}));
    return box;
  }
  function draw() {
    rows.replaceChildren(...st.r.map((r, i) => {
      const li = mk('li', {className: 'qt-row'});
      const del = mk('button', {type: 'button', className: 'qt-del', textContent: '×'});
      del.setAttribute('aria-label', `${i + 1}번 품목 지우기`);
      del.addEventListener('click', () => { st.r.splice(i, 1); if (!st.r.length) st.r.push(blank()); draw(); update(); });
      li.append(mk('span', {className: 'qt-no', textContent: i + 1}),
        field(r, 'n', i, '품명', {maxLength: 60}), field(r, 's', i, '규격 (선택)', {maxLength: 30}),
        field(r, 'q', i, '수량', {inputMode: 'decimal', className: 'has-unit'}), field(r, 'p', i, '단가', {inputMode: 'numeric', className: 'has-unit'}),
        mk('output', {className: 'qt-amt'}), del);
      return li;
    }));
  }
  $('#q-add').addEventListener('click', () => {
    if (st.r.length >= 100) return toast('품목은 100개까지 넣을 수 있습니다.');
    st.r.push(blank()); draw(); update();
    rows.lastElementChild.querySelector('input').focus();
  });
  $('#q-new').addEventListener('click', () => {
    if (!confirm('받는 곳·품목·비고를 비우고 새 문서를 씁니다. 내 정보(공급자)는 남겨 둡니다.')) return;
    ['no', 'to-n', 'to-p', 'to-t', 'to-b', 'memo'].forEach(id => { st.f[id] = ''; $('#q-' + id).value = ''; });
    st.f.date = $('#q-date').value = today(); st.r = [blank(), blank(), blank()]; draw(); update(); bizHint('to-b');
  });
  $('#q-wipe').addEventListener('click', () => {
    if (!confirm('이 기기에 저장된 견적서·거래명세서 입력을 모두 지웁니다. 되돌릴 수 없습니다.')) return;
    try { localStorage.removeItem(KEY); } catch (e) {}
    location.reload();
  });

  // ---------- A4 종이 그리기 (단위 pt, 595×842) ----------
  const PW = 595.28, PH = 841.89, M = 36, CW = PW - M * 2;
  const FONT = '"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR","Noto Sans CJK KR",system-ui,sans-serif';
  const INK = '#1a1a1a', SOFT = '#f1f1ee', LINE = '#444';
  const font = (c, size, bold) => { c.font = `${bold ? 700 : 400} ${size}px ${FONT}`; };
  // 폭을 넘으면 줄바꿈 (한글은 글자 단위, 공백에서 먼저 끊음)
  function wrap(c, text, w) {
    const out = [];
    for (const para of String(text || '').split('\n')) {
      let cur = '';
      for (const ch of para) {
        if (c.measureText(cur + ch).width > w && cur) {
          const sp = cur.lastIndexOf(' ');
          if (sp > 0 && ch !== ' ') { out.push(cur.slice(0, sp)); cur = cur.slice(sp + 1) + ch; } else { out.push(cur); cur = ch === ' ' ? '' : ch; }
        } else cur += ch;
      }
      out.push(cur);
    }
    return out;
  }
  // 한 칸에 맞추기: 글자를 줄이다가(최소 min) 그래도 길면 …으로 자름
  function fit(c, text, x, y, w, size, bold, align, min = 6.5) {
    text = String(text || ''); let s = size; font(c, s, bold);
    while (s > min && c.measureText(text).width > w) { s -= .5; font(c, s, bold); }
    if (c.measureText(text).width > w) { while (text && c.measureText(text + '…').width > w) text = text.slice(0, -1); text += '…'; }
    c.textAlign = align || 'left'; c.fillText(text, align === 'right' ? x + w : align === 'center' ? x + w / 2 : x, y);
  }
  const rect = (c, x, y, w, h, fill) => { if (fill) { c.fillStyle = fill; c.fillRect(x, y, w, h); c.fillStyle = INK; } c.strokeRect(x, y, w, h); };
  const hl = (c, x1, x2, y, lw) => { c.beginPath(); c.lineWidth = lw || .6; c.moveTo(x1, y); c.lineTo(x2, y); c.stroke(); c.lineWidth = .6; };
  const vl = (c, x, y1, y2) => { c.beginPath(); c.moveTo(x, y1); c.lineTo(x, y2); c.stroke(); };

  // 공급자·공급받는자 칸: 왼쪽 세로 이름표 + 이름·값 6줄
  function party(c, x, y, w, title, rowsKV) {
    const RH = 19, h = RH * rowsKV.length, TW = 18, LW = 52;
    rect(c, x, y, w, h); c.fillStyle = SOFT; c.fillRect(x, y, TW, h); c.fillRect(x + TW, y, LW, h); c.fillStyle = INK;
    rect(c, x, y, w, h); vl(c, x + TW, y, y + h); vl(c, x + TW + LW, y, y + h);
    font(c, 9.5, true); c.textAlign = 'center';
    const chars = [...title], gap = Math.min(15, (h - 10) / chars.length);
    chars.forEach((ch, i) => c.fillText(ch, x + TW / 2, y + h / 2 - (chars.length - 1) * gap / 2 + i * gap + 3.5));
    rowsKV.forEach(([k, v, extra], i) => {
      const ry = y + i * RH;
      if (i) hl(c, x + TW, x + w, ry);
      fit(c, k, x + TW + 4, ry + 13, LW - 8, 8.5, true, 'center');
      const vw = w - TW - LW - 8 - (extra ? 22 : 0);
      const bold = i === 0 || /상호/.test(k);
      font(c, 8, bold); const two = c.measureText(v || '').width > vw * 1.15 ? wrap(c, v, vw) : null;   // 긴 주소는 두 줄로
      if (two && two.length > 1) { c.textAlign = 'left'; c.fillText(two[0], x + TW + LW + 5, ry + 8.5); fit(c, two.slice(1).join(' '), x + TW + LW + 5, ry + 16.5, vw, 8, bold); }
      else fit(c, v, x + TW + LW + 5, ry + 13, vw, 9.5, bold);
      if (extra) { font(c, 8.5); c.textAlign = 'right'; c.fillStyle = '#777'; c.fillText(extra, x + w - 5, ry + 13); c.fillStyle = INK; }
    });
    return h;
  }

  function cols(tax) {
    const c = [['No', 22, 'center'], ['품명', 0, 'left'], ['규격', 62, 'left'], ['수량', 42, 'right'], ['단가', 70, 'right'], ['공급가액', 80, 'right']];
    if (tax !== 'none') c.push(['세액', 64, 'right']);
    const fixed = c.reduce((a, x) => a + x[1], 0); c[1][1] = CW - fixed;
    let x = M; return c.map(([t, w, a]) => { const o = {t, w, a, x}; x += w; return o; });
  }

  // 모든 쪽을 그림: scale = 1pt당 픽셀 수. 반환: canvas 배열
  function render(scale) {
    const q = st.k === 'q', f = st.f, T0 = totals(), C = cols(st.tax);
    const title = q ? '견 적 서' : '거 래 명 세 서';
    const pages = []; let c, y;
    const page = () => {
      const cv = document.createElement('canvas'); cv.width = Math.round(PW * scale); cv.height = Math.round(PH * scale);
      c = cv.getContext('2d'); c.scale(scale, scale); c.fillStyle = '#fff'; c.fillRect(0, 0, PW, PH);
      c.fillStyle = INK; c.strokeStyle = LINE; c.lineWidth = .6; c.textBaseline = 'alphabetic';
      pages.push(cv);
    };
    const head = () => {   // 표 머리줄
      rect(c, M, y, CW, 20, SOFT); font(c, 8.5, true);
      C.forEach((k, i) => { if (i) vl(c, k.x, y, y + 20); c.textAlign = 'center'; c.fillText(k.t, k.x + k.w / 2, y + 13.5); });
      y += 20;
    };
    const BOTTOM = PH - M - 14;

    page();
    // 제목
    font(c, 26, true); c.textAlign = 'center'; c.fillText(title, PW / 2, M + 30);
    hl(c, PW / 2 - 90, PW / 2 + 90, M + 38, 1.6); hl(c, PW / 2 - 90, PW / 2 + 90, M + 41.5, .6);
    if (f.no) fit(c, 'No. ' + f.no, M + CW - 160, M + 12, 160, 8.5, false, 'right');
    y = M + 60;
    const half = (CW - 10) / 2, toName = f['to-n'] ? f['to-n'] + (q ? '  귀하' : '') : '';
    const L = [['상호(이름)', toName], ['담당자', f['to-p']], ['연락처', f['to-t']], ['등록번호', f['to-b']], [q ? '견적일' : '거래일', dateTxt(f.date)],
      q ? ['유효기간', f.valid] : ['인수자', '', '(인)']];
    const R = [['등록번호', f['me-b']], ['상호', f['me-n']], ['대표자', f['me-p'], '(인)'], ['주소', f['me-a']], ['업태·종목', f['me-c']], ['연락처', f['me-t']]];
    const ph = Math.max(party(c, M, y, half, q ? '받는곳' : '공급받는자', L), party(c, M + half + 10, y, half, '공급자', R));
    y += ph + 16;
    font(c, 9.5); c.textAlign = 'left'; c.fillText(q ? '아래와 같이 견적합니다.' : '아래와 같이 거래합니다.', M, y); y += 8;
    // 합계 금액 띠
    rect(c, M, y, CW, 30, SOFT); rect(c, M, y, CW, 30);
    font(c, 10, true); c.textAlign = 'left'; c.fillText('합계 금액', M + 10, y + 19);
    font(c, 7.5); c.fillStyle = '#555';
    c.fillText(st.tax === 'none' ? '(부가세 없음)' : '(부가세 포함)', M + 62, y + 19); c.fillStyle = INK;
    fit(c, T0.sum ? `일금 ${hangul(T0.sum)}원정` : '', M + 120, y + 19.5, CW - 250, 11.5, true);
    fit(c, '₩' + comma(T0.sum), M + CW - 130, y + 19.5, 120, 12, true, 'right');
    y += 42;
    head();
    // 품목 줄 (비어 있는 줄은 빼고, 첫 쪽은 표가 너무 짧지 않게 빈 줄을 채움)
    const items = st.r.map((r, i) => [r, T0.rows[i]]).filter(([r]) => r.n || toNum(r.p) || r.s);
    const fill = Math.max(0, 8 - items.length);
    const all = items.concat(Array(fill).fill(null));
    let no = 0;
    for (const it of all) {
      font(c, 9);
      const nl = it ? wrap(c, it[0].n, C[1].w - 8) : [''], sl = it ? wrap(c, it[0].s, C[2].w - 8) : [''];
      const h = Math.max(20, Math.max(nl.length, sl.length) * 11.5 + 8.5);
      if (y + h > BOTTOM - 20) {   // 다음 쪽
        page(); y = M; font(c, 11, true); c.textAlign = 'left'; c.fillText(title.replace(/ /g, '') + ' (이어서)', M, y + 10); y += 20; head();
      }
      rect(c, M, y, CW, h); C.forEach((k, i) => { if (i) vl(c, k.x, y, y + h); });
      if (it) {
        const [r, x] = it; no++;
        font(c, 9); c.textAlign = 'center'; c.fillText(no, C[0].x + C[0].w / 2, y + 13.5);
        c.textAlign = 'left'; nl.forEach((t, j) => c.fillText(t, C[1].x + 4, y + 13.5 + j * 11.5)); sl.forEach((t, j) => c.fillText(t, C[2].x + 4, y + 13.5 + j * 11.5));
        fit(c, qtyTxt(r.q), C[3].x + 3, y + 13.5, C[3].w - 6, 9, false, 'right');
        fit(c, toNum(r.p) ? comma(toNum(r.p)) : '', C[4].x + 3, y + 13.5, C[4].w - 6, 9, false, 'right');
        fit(c, comma(x.sup), C[5].x + 3, y + 13.5, C[5].w - 6, 9, false, 'right');
        if (C[6]) fit(c, comma(x.vat), C[6].x + 3, y + 13.5, C[6].w - 6, 9, false, 'right');
      }
      y += h;
    }
    // 합계 줄 + 비고
    font(c, 9);
    const memo = wrap(c, f.memo, CW - 70), mh = Math.max(34, memo.length * 12 + 12);
    if (y + 22 + 10 + mh > BOTTOM) { page(); y = M; head(); }
    rect(c, M, y, CW, 22, SOFT); rect(c, M, y, CW, 22); hl(c, M, M + CW, y, 1.4);
    vl(c, C[5].x, y, y + 22); if (C[6]) vl(c, C[6].x, y, y + 22);
    font(c, 9.5, true); c.textAlign = 'center'; c.fillText('합 계', (M + C[5].x) / 2, y + 14.5);
    fit(c, comma(T0.sup), C[5].x + 3, y + 14.5, C[5].w - 6, 9.5, true, 'right');
    if (C[6]) fit(c, comma(T0.vat), C[6].x + 3, y + 14.5, C[6].w - 6, 9.5, true, 'right');
    y += 32;
    rect(c, M, y, CW, mh); c.fillStyle = SOFT; c.fillRect(M, y, 58, mh); c.fillStyle = INK; rect(c, M, y, CW, mh); vl(c, M + 58, y, y + mh);
    font(c, 9, true); c.textAlign = 'center'; c.fillText('비 고', M + 29, y + mh / 2 + 3);
    font(c, 9); c.textAlign = 'left'; memo.forEach((t, j) => c.fillText(t, M + 66, y + 15 + j * 12));
    // 쪽 번호
    if (pages.length > 1) pages.forEach((cv, i) => { const g = cv.getContext('2d'); font(g, 8); g.fillStyle = '#777'; g.textAlign = 'center'; g.fillText(`${i + 1} / ${pages.length}`, PW / 2, PH - M + 10); });
    return pages;
  }

  // ---------- 결과·미리보기 ----------
  const pv = $('#q-pv');
  let timer = 0;
  function update() {
    const t = totals(), any = t.sum > 0;
    st.r.forEach((r, i) => { const o = rows.children[i] && rows.children[i].querySelector('.qt-amt'); const a = t.rows[i].sup + (st.tax === 'in' ? t.rows[i].vat : 0); if (o) o.textContent = a ? '수량 × 단가 = ' + won(a) : ''; });
    const out = $('#out'); out.hidden = !any; $('#share').parentElement.hidden = !any;   // 결과가 없을 때 '결과 공유'만 떠 있지 않게
    if (any) {
      $('#k').textContent = st.tax === 'none' ? '합계 금액 (부가세 없음)' : '합계 금액 (부가세 포함)';
      $('#big').textContent = won(t.sum);
      $('#sub').textContent = `일금 ${hangul(t.sum)}원정`;
      $('#lines').innerHTML = [['공급가액', t.sup], ['부가세', t.vat], ['합계', t.sum]]
        .map(([k, x], i) => `<div class="line${i === 2 ? ' total' : ''}"><span>${k}</span><span>${won(x)}</span></div>`).join('');
      $('#share').dataset.share = `${st.k === 'q' ? '견적' : '거래'} 합계 ${kor(t.sum)} (공급가액 ${kor(t.sup)} + 부가세 ${kor(t.vat)})`;
    }
    save();
    clearTimeout(timer); timer = setTimeout(preview, 250);
  }
  function preview() {
    const w = pv.clientWidth || 340, scale = Math.min(3, Math.max(1, w * (window.devicePixelRatio || 1) / PW));
    const pages = render(scale);
    pv.replaceChildren(...pages.map((cv, i) => {
      cv.className = 'qt-paper'; cv.setAttribute('role', 'img');
      cv.setAttribute('aria-label', `${st.k === 'q' ? '견적서' : '거래명세서'} 미리보기 ${i + 1}쪽 / ${pages.length}쪽`);
      return cv;
    }));
    $('#q-pages').textContent = pages.length > 1 ? `A4 ${pages.length}쪽` : 'A4 1쪽';
  }
  window.addEventListener('resize', () => { clearTimeout(timer); timer = setTimeout(preview, 250); });

  // ---------- 저장·인쇄 ----------
  let lib = null;
  const loadLib = () => lib || (lib = new Promise((ok, no) => {
    const s = document.createElement('script'); s.src = '/assets/vendor/pdf-lib.min.js';
    s.onload = () => ok(window.PDFLib); s.onerror = () => { lib = null; no(new Error('lib')); }; document.head.appendChild(s);
  }));
  const fname = ext => `${st.k === 'q' ? '견적서' : '거래명세서'}_${(st.f['to-n'] || '').replace(/[\\/:*?"<>|\s]+/g, '') || '문서'}_${(st.f.date || today()).replace(/-/g, '')}.${ext}`;
  const ready = () => { if (totals().sum > 0) return true; toast('품목의 단가를 넣으면 저장할 수 있습니다.'); return false; };
  const go = $('#q-go'), msg = $('#q-msg');
  go.addEventListener('click', async () => {
    if (!ready()) return;
    go.disabled = true; msg.textContent = 'PDF를 만드는 중입니다…';
    try {
      const {PDFDocument} = await loadLib(), doc = await PDFDocument.create();
      doc.setTitle(fname('pdf').replace(/\.pdf$/, '')); doc.setCreator('maeiltool.com');
      for (const cv of render(3)) {
        const png = await new Promise(r => cv.toBlob(r, 'image/png'));
        const img = await doc.embedPng(await png.arrayBuffer());
        doc.addPage([PW, PH]).drawImage(img, {x: 0, y: 0, width: PW, height: PH});
      }
      download(new Blob([await doc.save()], {type: 'application/pdf'}), fname('pdf'));
      msg.textContent = `${fname('pdf')} 파일을 저장했습니다. 다운로드 폴더나 '파일' 앱에서 열 수 있습니다.`;
    } catch (e) { msg.textContent = 'PDF를 만들지 못했습니다. 인터넷 연결을 확인하고 다시 눌러 주세요.'; }
    go.disabled = false;
  });
  $('#q-print').addEventListener('click', async () => {
    if (!ready()) return;
    const box = $('#qt-print') || document.body.appendChild(mk('div', {id: 'qt-print'}));
    const imgs = render(3).map(cv => mk('img', {src: cv.toDataURL('image/png'), alt: ''}));
    box.replaceChildren(...imgs);
    await Promise.all(imgs.map(i => i.decode ? i.decode().catch(() => {}) : 0));
    // 여백 없는 A4는 이 인쇄에만 (site.css에 두면 다른 페이지 인쇄까지 바뀜)
    const pg = document.head.appendChild(mk('style', {textContent: '@page{size:A4;margin:0}'}));
    const end = () => { document.body.classList.remove('qt-printing'); pg.remove(); };
    document.body.classList.add('qt-printing');
    window.addEventListener('afterprint', end, {once: true});
    window.print();
    if (!('onafterprint' in window)) setTimeout(end, 1000);   // afterprint가 없는 브라우저
  });

  sync(); draw(); update();
})();
