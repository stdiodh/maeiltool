// 더치페이(N빵) 계산
(function(){
  const {$, num, money, won, seg, stepper, saveState, loadState, comma} = T;
  const s = loadState(), total = $('#total');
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
    const t = num(total), n = ppl.get(), u = +unit.get(), out = $('#out');
    if (!t) { out.hidden = true; return; }
    out.hidden = false;
    const each = Math.ceil(t / n / u) * u;                 // 단위로 올림
    const extra = each * n - t;
    $('#big').textContent = won(each);
    $('#sub').textContent = `${comma(n)}명 · 총 ${won(t)}`;
    $('#lines').innerHTML = (extra ? `<div class="line"><span>정확히 나누면</span><span>${won(Math.round(t / n * 100) / 100)}</span></div>` +
      `<div class="line"><span>모두 ${won(each)}씩 내면 남는 돈</span><span>${won(extra)}</span></div>` : '') +
      `<div class="line total"><span>결제한 사람이 받을 돈</span><span>${won(each * (n - 1))}</span></div>`;
    msgs = messages(t, n, each, extra, u);
    $('#msgs').replaceChildren(...msgs.map(([title, text], i) => {
      const box = document.createElement('div'); box.className = 'dm';
      const h = document.createElement('div'); h.className = 'dm-h';
      const b = document.createElement('button'); b.type = 'button'; b.className = 'btn' + (i ? ' ghost' : ''); b.dataset.i = i; b.textContent = '복사';
      b.setAttribute('aria-label', title + ' 메시지 복사');
      h.append(Object.assign(document.createElement('b'), {textContent: title}), b);
      const pre = document.createElement('p'); pre.className = 'dm-t'; pre.textContent = text;
      box.append(h, pre); return box;
    }));
    saveState({a: t, p: n, u: u === 100 ? '' : u});
    $('#share').dataset.share = msgs[0][1];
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
  ready = true; run();
})();
