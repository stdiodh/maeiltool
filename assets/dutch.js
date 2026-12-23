// 더치페이(N빵) 계산, 1차·2차 따로 정산. 확인: node scripts/check_dutch.js

// rounds: [{amt, by: 낸 사람 번호, who: [간 사람 번호]}] → 사람마다 자기 몫·낸 돈, 그리고 가장 큰 빚부터 갚는 송금 목록 (사람 수 - 1번 이하)
function settle(n, rounds, unit) {
  const share = Array(n).fill(0), paid = Array(n).fill(0);
  rounds.forEach(r => { paid[r.by] += r.amt; r.who.forEach(i => { share[i] += r.amt / r.who.length; }); });
  const bal = share.map((s, i) => paid[i] - s), sends = [];
  for (let k = 0; k < n; k++) {
    const from = bal.indexOf(Math.min(...bal)), to = bal.indexOf(Math.max(...bal)), v = Math.min(-bal[from], bal[to]);
    if (v < .5) break;
    bal[from] += v; bal[to] -= v;
    sends.push({from, to, amt: Math.ceil((v - 1e-6) / unit) * unit});   // 단위로 올려 보냄
  }
  return {share, paid, sends};
}

(function(){
  if (typeof document === 'undefined') return;
  const {$, num, money, won, seg, stepper, saveState, loadState, comma} = T;
  const s = loadState(), total = $('#total');
  if (s.m) $('#mode').dataset.value = s.m;
  const mode = seg($('#mode'), v => { if (v === 'many' && !crew.length) crewIn.focus({preventScroll: true}); run(); });
  let ready = false;   // 아래 값들이 준비되기 전에 stepper·seg가 run을 부르는 것 막기
  if (s.a) total.value = s.a;
  money(total);
  const ppl = stepper($('#ppl'), 2, 50, run);
  if (s.p) ppl.set(+s.p);
  $('#unit').dataset.value = '100';
  const unit = seg($('#unit'), run);
  if (s.u) unit.set(s.u);
  total.addEventListener('input', run);
  function run() {
    if (!ready) return;
    const many = mode.get() === 'many', t = num(total), n = ppl.get(), u = +unit.get(), out = $('#out');
    $('#f-one').hidden = $('#ppl-box').hidden = many; $('#f-many').hidden = !many; T.chk('');
    if (many) return runMany(u);
    if (!t) { out.hidden = true; return; }
    out.hidden = false; $('#k').textContent = '1인당 금액';
    const each = Math.ceil(t / n / u) * u;                 // 단위로 올림
    const extra = each * n - t;
    $('#big').textContent = won(each);
    $('#sub').textContent = `${comma(n)}명 · 총 ${won(t)}`;
    $('#lines').innerHTML = (extra ? `<div class="line"><span>정확히 나누면</span><span>${won(Math.round(t / n * 100) / 100)}</span></div>` +
      `<div class="line"><span>모두 ${won(each)}씩 내면 남는 돈</span><span>${won(extra)}</span></div>` : '') +
      `<div class="line total"><span>결제한 사람이 받을 돈</span><span>${won(each * (n - 1))}</span></div>`;
    showMsgs(messages(t, n, each, extra, u));
    saveState({a: t, p: n, u: u === 100 ? '' : u});
    $('#share').dataset.share = msgs[0][1];
  }
  function showMsgs(list) {
    msgs = list;
    $('#msgs').replaceChildren(...msgs.map(([title, text], i) => {
      const box = document.createElement('div'); box.className = 'dm';
      const h = document.createElement('div'); h.className = 'dm-h';
      const b = document.createElement('button'); b.type = 'button'; b.className = 'btn' + (i ? ' ghost' : ''); b.dataset.i = i; b.textContent = '복사';
      b.setAttribute('aria-label', title + ' 메시지 복사');
      h.append(Object.assign(document.createElement('b'), {textContent: title}), b);
      const pre = document.createElement('p'); pre.className = 'dm-t'; pre.textContent = text;
      box.append(h, pre); return box;
    }));
  }

  // ---------- 1차·2차 따로: 사람·차수는 이 기기에만 저장 (이름이 주소에 실리지 않게) ----------
  const RK = 'maeiltool.dutch.rounds', crewIn = $('#crew'), box = $('#rounds');
  let crew = [], rounds = [];
  try { const v = JSON.parse(localStorage.getItem(RK)); if (v && Array.isArray(v.crew) && Array.isArray(v.rounds)) { crew = v.crew.map(String); rounds = v.rounds; } } catch (e) {}
  // 차수의 사람은 이름으로 적어 둠 → 명단을 고쳐도 남은 사람은 그대로
  const blank = () => ({amt: 0, by: crew[0] || '', out: []});
  if (!rounds.length) rounds = [blank(), blank()];
  crewIn.value = crew.join(', ');
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  function drawRounds() {
    box.replaceChildren(...rounds.map((r, i) => {
      const sec = el('section', 'dr'), h = el('div', 'dr-h'); h.append(el('b', '', `${i + 1}차`));
      if (rounds.length > 1) { const x = el('button', 'linkbtn', '빼기'); x.type = 'button'; x.setAttribute('aria-label', `${i + 1}차 빼기`); x.onclick = () => { rounds.splice(i, 1); drawRounds(); run(); }; h.append(x); }
      const f = el('div', 'inp'), inp = el('input', 'has-unit'); inp.id = 'amt' + i; inp.inputMode = 'numeric'; inp.placeholder = '0'; inp.autocomplete = 'off'; inp.value = r.amt || ''; inp.setAttribute('aria-label', `${i + 1}차 금액`);
      f.append(inp, el('span', 'unit', '원')); money(inp); inp.addEventListener('input', () => { r.amt = num(inp); run(); });
      sec.append(h, f);
      if (crew.length > 1) {
        const row = (label, on, tap) => { const g = el('div', 'chips'); g.setAttribute('role', 'group'); g.setAttribute('aria-label', `${i + 1}차 ${label}`);
          crew.forEach(p => { const b = el('button', 'chip', p); b.type = 'button'; b.setAttribute('aria-pressed', on(p)); b.onclick = () => { tap(p); [...g.children].forEach((c, k) => c.setAttribute('aria-pressed', on(crew[k]))); run(); }; g.append(b); });
          sec.append(el('span', 'dr-l', label), g); };
        row('낸 사람', p => r.by === p, p => { r.by = p; });
        row('같이 간 사람', p => !r.out.includes(p), p => { r.out = r.out.includes(p) ? r.out.filter(x => x !== p) : [...r.out, p]; });
      }
      return sec;
    }));
  }
  crewIn.addEventListener('input', () => {
    crew = [...new Set(crewIn.value.split(/[\n,]/).map(x => x.trim().slice(0, 12)).filter(Boolean))].slice(0, 20);
    rounds.forEach(r => { if (!crew.includes(r.by)) r.by = crew[0] || ''; });
    drawRounds(); run();
  });
  $('#dr-add').addEventListener('click', () => { rounds.push(blank()); drawRounds(); run(); $('#amt' + (rounds.length - 1)).focus(); });
  function runMany(u) {
    try { crewIn.value.trim() ? localStorage.setItem(RK, JSON.stringify({crew, rounds})) : localStorage.removeItem(RK); } catch (e) {}
    saveState({m: 'many', u: u === 100 ? '' : u});
    const used = rounds.map((r, i) => ({no: i + 1, amt: r.amt, by: crew.indexOf(r.by), who: crew.map((p, k) => k).filter(k => !r.out.includes(crew[k]))})).filter(r => r.amt);
    const none = used.find(r => !r.who.length), out = $('#out');
    T.chk(crew.length > 1 && none ? `${none.no}차에 같이 간 사람을 한 명 이상 골라 주세요.` : '');
    if (crew.length < 2 || !used.length || none) { out.hidden = true; showMsgs([]); $('#share').dataset.share = ''; return; }
    out.hidden = false;
    const {share, paid, sends} = settle(crew.length, used, u), sum = used.reduce((a, r) => a + r.amt, 0);
    const row = (a, b, cls) => { const d = el('div', cls || 'line'); d.append(el('span', '', a), el('span', '', b)); return d; };
    $('#k').textContent = '모임에서 쓴 돈'; $('#big').textContent = won(sum);
    $('#sub').textContent = sends.length ? `송금 ${sends.length}번이면 정산이 끝납니다` : '더 보낼 돈이 없습니다';
    $('#lines').replaceChildren(...sends.map(x => row(`${crew[x.from]} → ${crew[x.to]}`, won(x.amt), 'line dr-send')),
      ...crew.map((p, i) => row(`${p}의 몫`, won(share[i]) + (paid[i] ? ` · 낸 돈 ${won(paid[i])}` : ''), 'line sub')));
    const w = what.value.trim(), a = acct.value.trim(), d = DUE[due.get()], one = new Set(sends.map(x => x.to)).size === 1;   // 계좌는 받을 사람이 한 명일 때만
    const list = used.map(r => `${r.no}차 ${won(r.amt)} ÷ ${r.who.length}명 = ${won(r.amt / r.who.length)}`), go = sends.map(x => `${crew[x.from]} → ${crew[x.to]} ${won(x.amt)}`);
    showMsgs(sends.length ? [
      ['친구 단톡방', [w ? `${w} 정산할게!` : '정산할게!', ...list, '', ...go, '', d ? `${d[0]} 보내줘 🙏` : '편할 때 보내줘 🙏', one ? a : ''].filter((x, i, all) => x || (i < all.length - 1 && x === '')).join('\n').trim()],
      ['회사·팀', [`[${w ? w + ' ' : ''}정산 안내]`, ...list, '', ...go, '', one && a ? `입금 계좌: ${a}` : '', `${d ? d[1] + ' ' : '확인하시고 '}송금 부탁드립니다. 감사합니다.`].join('\n').replace(/\n{3,}/g, '\n\n')],
    ] : []);
    $('#share').dataset.share = msgs.length ? msgs[0][1] : '';
  }
  // 실제 단톡방·업무 메신저에 그대로 붙여 넣을 수 있는 말투 세 가지
  let msgs = [];
  const what = $('#what'), acct = $('#acct');
  const DUE = {today: ['오늘 안에', '오늘 중으로'], tomorrow: ['내일까지', '내일까지'], week: ['이번 주 안에', '이번 주 안에']};
  const due = seg($('#due'), () => { run(); });
  function messages(t, n, each, extra, u) {
    const w = what.value.trim(), a = acct.value.trim(), d = DUE[due.get()], ut = `${comma(u)}원 단위`, big = extra >= 1000;
    const friend = [
      w ? `${w} 정산할게!` : '정산할게!',
      `총 ${won(t)} ÷ ${n}명 = 1인 ${won(each)}`,
      extra ? (big ? `(${ut}로 맞췄고 남는 ${won(extra)}은 다음 모임 때 쓸게)` : `(${ut}로 맞췄어)`) : '',
      d ? `${d[0]} 보내줘 🙏` : '편할 때 보내줘 🙏',
      a].filter(Boolean).join('\n');
    const work = [
      `[${w ? w + ' ' : ''}정산 안내]`,
      `총 금액: ${won(t)} (${n}명)`,
      `1인 금액: ${won(each)}`,
      a ? `입금 계좌: ${a}` : '',
      `${d ? d[1] + ' ' : '확인하시고 '}${a ? '입금' : '송금'} 부탁드립니다. 감사합니다.`,
      extra ? `※ ${ut}로 올려 계산했습니다.${big ? ` 남는 ${won(extra)}은 다음 모임 비용에 보태겠습니다.` : ''}` : ''].filter(Boolean).join('\n');
    const notice = [
      `안녕하세요. ${w || '모임'} 비용 정산 안내드립니다.`,
      `총 ${won(t)}을 ${n}명이 나누어 1인당 ${won(each)}입니다.`,
      `${a ? '아래 계좌로 ' : ''}${d ? d[1] + ' ' : ''}입금 부탁드립니다.`,
      a,
      extra ? `(${ut}로 올려 계산했습니다.${big ? ` 남는 ${won(extra)}은 다음 모임 비용에 보태겠습니다.` : ''})` : '',
      '감사합니다.'].filter(Boolean).join('\n');
    return [['친구 단톡방', friend], ['회사·팀', work], ['모임 공지', notice]];
  }
  $('#msgs').addEventListener('click', async e => {
    const b = e.target.closest('button[data-i]'); if (!b) return;
    const text = msgs[+b.dataset.i][1];
    try { await navigator.clipboard.writeText(text); T.toast('메시지를 복사했습니다. 단톡방에 붙여 넣으세요'); }
    catch (err) { const r = document.createRange(); r.selectNodeContents(b.closest('.dm').querySelector('.dm-t')); const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); T.toast('글자가 선택됐습니다. 길게 눌러 복사하세요'); }
  });
  // 계좌는 URL에 넣지 않고 이 기기에만 저장
  const AK = 'maeiltool.dutch.acct';
  try { acct.value = localStorage.getItem(AK) || ''; } catch (e) {}
  acct.addEventListener('input', () => { try { acct.value.trim() ? localStorage.setItem(AK, acct.value.trim()) : localStorage.removeItem(AK); } catch (e) {} run(); });
  what.addEventListener('input', run);
  drawRounds(); ready = true; run();
})();
