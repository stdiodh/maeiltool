// 학점 계산기: 과목별 학점 × 평점의 가중 평균. 성적은 이 기기(localStorage)에만 저장하고 주소에는 넣지 않음
(function(){
  const {$, seg, comma} = T;
  const KEY = 'maeiltool.gpa';
  const SCALE = {
    '4.5': [['A+', 4.5], ['A0', 4], ['B+', 3.5], ['B0', 3], ['C+', 2.5], ['C0', 2], ['D+', 1.5], ['D0', 1], ['F', 0]],
    '4.3': [['A+', 4.3], ['A0', 4], ['A-', 3.7], ['B+', 3.3], ['B0', 3], ['B-', 2.7], ['C+', 2.3], ['C0', 2], ['C-', 1.7], ['D+', 1.3], ['D0', 1], ['D-', 0.7], ['F', 0]],
    '4.0': [['A', 4], ['A-', 3.7], ['B+', 3.3], ['B', 3], ['B-', 2.7], ['C+', 2.3], ['C', 2], ['C-', 1.7], ['D+', 1.3], ['D', 1], ['F', 0]],
  };
  const PASS = [['P', 'P (통과)'], ['NP', 'NP (미통과)']];
  const rows = $('#rows'), tmpl = () => ({n: '', c: '3', g: ''});
  let st = {s: '4.5', f: 1, r: [tmpl(), tmpl(), tmpl(), tmpl()], prev: '', pc: '', goal: '', nc: ''};
  try { const v = JSON.parse(localStorage.getItem(KEY) || 'null'); if (v && Array.isArray(v.r)) st = Object.assign(st, v); } catch (e) {}
  const scale = seg($('#scale'), v => { st.s = v; draw(); run(); });
  scale.set ? scale.set(st.s) : 0;
  $('#incf').checked = !!st.f;
  ['prev', 'pc', 'goal', 'nc'].forEach(k => { $('#' + k).value = st[k] || ''; });
  const f2 = v => (Math.round(v * 100) / 100).toFixed(2);
  const opt = (v, t, sel) => { const o = document.createElement('option'); o.value = v; o.textContent = t; if (v === sel) o.selected = true; return o; };
  function draw() {
    rows.replaceChildren(...st.r.map((r, i) => {
      const li = document.createElement('li'); li.className = 'gpa-row';
      const nm = Object.assign(document.createElement('input'), {value: r.n, placeholder: `과목 ${i + 1} 이름 (선택)`, maxLength: 30, autocomplete: 'off'});
      nm.setAttribute('aria-label', `과목 ${i + 1} 이름 (선택)`);
      nm.addEventListener('input', () => { r.n = nm.value; save(); });
      const cr = document.createElement('select'); cr.setAttribute('aria-label', `과목 ${i + 1} 학점`);
      ['0.5', '1', '1.5', '2', '3', '4', '5', '6'].forEach(v => cr.append(opt(v, v + '학점', r.c)));
      cr.addEventListener('change', () => { r.c = cr.value; run(); });
      const gr = document.createElement('select'); gr.setAttribute('aria-label', `과목 ${i + 1} 성적`);
      gr.append(opt('', '성적', r.g)); SCALE[st.s].forEach(([g]) => gr.append(opt(g, g, r.g))); PASS.forEach(([v, t]) => gr.append(opt(v, t, r.g)));
      if (r.g && !gr.value) r.g = '';   // 만점 기준을 바꿔 없는 성적이 된 경우
      gr.addEventListener('change', () => { r.g = gr.value; run(); });
      const del = document.createElement('button'); del.type = 'button'; del.className = 'gpa-del'; del.textContent = '×';
      del.setAttribute('aria-label', `과목 ${i + 1} 지우기`);
      del.addEventListener('click', () => { st.r.splice(i, 1); if (!st.r.length) st.r.push(tmpl()); draw(); run(); });
      const w1 = document.createElement('div'); w1.className = 'inp gpa-n'; w1.append(nm);
      const w2 = document.createElement('div'); w2.className = 'inp'; w2.append(cr);
      const w3 = document.createElement('div'); w3.className = 'inp'; w3.append(gr);
      li.append(w1, w2, w3, del); return li;
    }));
  }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} }
  const num = el => { const v = parseFloat(String(el.value).replace(/,/g, '')); return isFinite(v) ? v : NaN; };
  function run() {
    const pts = Object.fromEntries(SCALE[st.s]), max = +st.s;
    let cr = 0, sum = 0, all = 0, pass = 0, fcr = 0;
    for (const r of st.r) {
      const c = +r.c;
      if (!r.g || !c) continue;
      if (r.g === 'P') { pass += c; all += c; continue; }
      if (r.g === 'NP') continue;
      if (r.g === 'F') { fcr += c; if (!st.f) continue; }
      else all += c;
      cr += c; sum += c * pts[r.g];
    }
    const out = $('#out');
    out.hidden = false;
    if (!cr) {
      $('#big').textContent = '-'; $('#sub').textContent = '과목마다 학점과 성적을 고르면 평점이 나옵니다.'; $('#lines').innerHTML = '';
    } else {
      const g = sum / cr;
      $('#big').textContent = `${f2(g)} / ${st.s}`;
      $('#sub').textContent = `성적이 들어간 ${comma(cr)}학점 기준 평점 평균입니다.`;
      const L = [['취득 학점', `${comma(all)}학점${pass ? ` (P ${comma(pass)}학점 포함)` : ''}`], ['평점 반영 학점', `${comma(cr)}학점`], ['평점 합계', f2(sum)]];
      if (fcr) L.push(['F 학점', `${comma(fcr)}학점 · ${st.f ? '평점에 포함' : '평점에서 뺌'}`]);
      $('#lines').innerHTML = L.map(([k, v]) => `<div class="line"><span>${k}</span><span>${v}</span></div>`).join('');
      $('#share').dataset.share = `이번 학기 평점 ${f2(g)} / ${st.s} (${comma(cr)}학점)`;
    }
    // 목표 평점까지: (목표 × 전체 학점 − 지금까지 합) ÷ 다음 학기 학점
    const o2 = $('#need-out'); o2.textContent = '';
    const pg = num($('#prev')), pc = num($('#pc')), goal = num($('#goal')), nc = num($('#nc'));
    if (pg >= 0 && pc > 0 && goal > 0 && nc > 0) {
      if (pg > max || goal > max) o2.textContent = `평점은 ${st.s} 이하로 넣어 주세요.`;
      else {
        const need = (goal * (pc + nc) - pg * pc) / nc;
        const b = document.createElement('b'); b.textContent = need <= 0 ? '이미 목표를 넘었습니다' : need > max ? `${f2(need)}점이 필요해 이번 학기만으로는 어렵습니다` : `평균 ${f2(need)}점`;
        o2.append(`다음 학기 ${comma(nc)}학점에서 `, b, need > 0 && need <= max ? '을 받으면 전체 평점이 ' + f2(goal) + '이 됩니다.' : '.');
      }
    }
    st.prev = $('#prev').value; st.pc = $('#pc').value; st.goal = $('#goal').value; st.nc = $('#nc').value;
    save();
  }
  $('#add').addEventListener('click', () => { st.r.push(tmpl()); draw(); run(); rows.lastChild.querySelector('input').focus(); });
  $('#incf').addEventListener('change', () => { st.f = $('#incf').checked ? 1 : 0; run(); });
  $('#reset').addEventListener('click', async () => {
    if (!(await T.ask('입력한 과목을 모두 지울까요?', '지우기', '취소'))) return;
    st.r = [tmpl(), tmpl(), tmpl(), tmpl()]; draw(); run();
  });
  ['prev', 'pc', 'goal', 'nc'].forEach(k => $('#' + k).addEventListener('input', run));
  draw(); run();
})();
