// 공통 도우미: 숫자 입력 포맷, 금액 표기, URL 상태 저장, 공유
(function(){
  const W = window.T = {};
  W.$ = (s, r) => (r || document).querySelector(s);
  W.$$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  W.L = (ko, en) => document.documentElement.lang === 'en' ? en : ko;
  W.comma = n => (Math.round(n) || 0).toLocaleString('ko-KR');   // -0·NaN은 0으로
  W.won = n => W.comma(n) + '원';
  // 1억 2,345만 6,789원 형태
  W.kor = n => {
    n = Math.round(n);
    if (!n) return '0원';
    const neg = n < 0; n = Math.abs(n);
    const eok = Math.floor(n / 1e8), man = Math.floor(n % 1e8 / 1e4), rest = n % 1e4;
    const p = [];
    if (eok) p.push(W.comma(eok) + '억');
    if (man) p.push(W.comma(man) + '만');
    if (rest && !eok) p.push(W.comma(rest));
    return (neg ? '-' : '') + p.join(' ') + '원';
  };
  W.num = el => {
    if (typeof el === 'string') el = W.$(el);
    const v = parseFloat(String(el.value).replace(/[^\d.]/g, ''));
    return isFinite(v) ? v : 0;
  };
  // 금액 입력칸: 쉼표 자동, 아래에 한글 금액 표시
  W.money = el => {
    const hint = W.$('[data-hint-for="' + el.id + '"]');
    const fmt = () => {
      const pos = el.value.length - el.selectionStart;
      const digits = el.value.replace(/[^\d]/g, '').replace(/^0+(?=\d)/, '');
      el.value = digits ? Number(digits).toLocaleString('ko-KR') : '';
      try { const p = Math.max(0, el.value.length - pos); el.setSelectionRange(p, p); } catch (e) {}
      if (hint) hint.textContent = digits && Number(digits) >= 1e4 ? W.kor(Number(digits)) : '';
    };
    el.addEventListener('input', fmt);
    fmt();
  };
  W.setMoney = (el, v) => { el.value = Math.round(v).toLocaleString('ko-KR'); el.dispatchEvent(new Event('input', {bubbles: true})); };
  // 폼 상태를 주소에 담아 결과 링크를 공유할 수 있게
  // 계산기 입력은 이 기기에도 기억해 두었다가, 주소에 값 없이 다시 들어오면 불러옴 (직접 값을 바꾼 뒤에만 저장)
  const IK = 'maeiltool.in', inRead = () => { try { return JSON.parse(localStorage.getItem(IK)) || {}; } catch (e) { return {}; } };
  const inWrite = all => { try { localStorage.setItem(IK, JSON.stringify(all)); } catch (e) {} };
  let touched = false;
  document.addEventListener('input', e => { if (e.isTrusted && e.target.closest('.page')) touched = true; }, true);
  document.addEventListener('click', e => { if (e.isTrusted && e.target.closest('.page .seg, .page .chip, .page .chips')) touched = true; }, true);
  W.saveState = (obj) => {
    const q = new URLSearchParams();
    for (const [k, v] of Object.entries(obj)) if (v !== '' && v != null) q.set(k, v);
    history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q : ''));
    if (!touched) return;
    const all = inRead(); delete all[location.pathname];
    if (q.toString()) all[location.pathname] = q.toString();
    const keys = Object.keys(all); keys.slice(0, Math.max(0, keys.length - 30)).forEach(k => delete all[k]);
    inWrite(all);
  };
  W.loadState = () => {
    const q = new URLSearchParams(location.search);
    [...q.keys()].filter(k => /^utm_/.test(k)).forEach(k => q.delete(k));
    if (q.toString()) return Object.fromEntries(q);
    const saved = inRead()[location.pathname];
    if (!saved) return {};
    // 불러왔다는 것과 처음 값으로 되돌리는 버튼을 입력 칸 위에 작게 보여 줌
    const card = W.$('.page .card');
    if (card && !W.$('.restored', card)) {
      const p = document.createElement('p'); p.className = 'hint restored';
      p.innerHTML = '<span></span> <button type="button" class="linkbtn"></button>';
      p.firstChild.textContent = W.L('지난번에 넣은 값을 불러왔습니다.', 'Your last inputs were restored.');
      const btn = p.querySelector('button'); btn.textContent = W.L('처음 값으로', 'Start over');
      btn.onclick = () => { const all = inRead(); delete all[location.pathname]; inWrite(all); location.replace(location.pathname); };
      card.prepend(p);
    }
    return Object.fromEntries(new URLSearchParams(saved));
  };
  // 링크 # 뒤에 담는 상태(사다리, 자리표): JSON → base64url. 깨진 값이면 unpack은 null
  W.pack = v => btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify(v)))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  W.unpack = code => { try { return JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(code.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0)))); } catch (e) { return null; } };
  // 마지막 근무일까지 석 달의 총 일수 (평균임금 분모, 89~92일). 석 달 전에 같은 날이 없으면(5월 31일 → 2월 31일) 그달 말일로
  W.last3 = last => {
    const quit = new Date(last.getTime() + 864e5), from = new Date(quit); from.setUTCDate(1); from.setUTCMonth(from.getUTCMonth() - 3);
    from.setUTCDate(Math.min(quit.getUTCDate(), new Date(Date.UTC(from.getUTCFullYear(), from.getUTCMonth() + 1, 0)).getUTCDate()));
    return {from, quit, days: Math.round((quit - from) / 864e5)};
  };
  // 확인 창: 브라우저 기본 confirm 대신 사이트 모양으로. await T.ask('…', '지우기') → true/false
  W.ask = (msg, ok, cancel) => new Promise(res => {
    const d = document.createElement('dialog'); d.className = 'ask';
    d.innerHTML = '<p></p><div class="btns"><button type="button" class="btn ghost" value="0"></button><button type="button" class="btn" value="1"></button></div>';
    d.querySelector('p').textContent = msg;
    const [no, yes] = d.querySelectorAll('button');
    no.textContent = cancel || W.L('취소', 'Cancel'); yes.textContent = ok || W.L('확인', 'OK');
    const back = document.activeElement;
    const done = v => { d.close(); d.remove(); if (back && back.focus) back.focus({preventScroll: true}); res(v); };
    no.onclick = () => done(false); yes.onclick = () => done(true);
    d.addEventListener('cancel', e => { e.preventDefault(); done(false); });
    d.addEventListener('click', e => { if (e.target === d) done(false); });   // 바깥을 누르면 취소
    document.body.append(d); d.showModal(); yes.focus();
  });
  // 게임 기록판(왼쪽)에 내 기록을 채움: T.rec([['최고 점수', '1,240점'], ...])
  // 랭킹 이름 칸: 닉네임 + (도장 3개부터) 칭호 배지 하나. 배지는 서버가 센 도장으로만 붙음
  W.rkName = x => { const s = document.createElement('span'); s.textContent = x.n;
    const ts = [x.b && W.badge && W.badge(x.b), ...String(x.r || '').split('').map(k => W.rareOf && W.rareOf(k))].filter(Boolean);
    if (ts.length) { const em = document.createElement('em'); em.className = 'rk-b';
      ts.forEach(t => em.append(W.bdg(t, 18, W.L(`칭호 ${t.ko}`, `Title: ${t.en}`)))); s.append(em); }
    return s; };
  W.rec = rows => { const box = document.getElementById('gb-rec'); if (!box) return;
    box.replaceChildren(...rows.flatMap(([k, v]) => [Object.assign(document.createElement('dt'), {textContent: k}), Object.assign(document.createElement('dd'), {textContent: v})])); };
  // 게임 랭킹 공용: 기기 번호, 닉네임, 랭킹판 (아이디 앞머리 p: 'sd-rank' 등)
  W.dev = () => { let d = ''; try { d = localStorage.getItem('maeiltool.dev') || ''; if (!/^[0-9a-f]{16}$/.test(d)) { d = [...crypto.getRandomValues(new Uint8Array(8))].map(x => x.toString(16).padStart(2, '0')).join(''); localStorage.setItem('maeiltool.dev', d); } } catch (e) {} return d; };
  // 게임: 판·점수·버튼이 한 화면에 다 보이도록 한 번 내려 줌. 손가락을 뗀 뒤(pointerup)나 시작 버튼 뒤에만 불러, 끄는 중에는 화면이 움직이지 않음
  W.fitGame = now => {
    const card = document.querySelector('.page.gp>.col>.card'); if (!card) return;
    const vis = e => e && !e.closest('[hidden]') && e.getClientRects().length;
    const t = ['.g-top', '.mk-top'].map(s => card.querySelector(s)).find(vis), b = ['#mk-ctl', '.sd-pad', '.nn-tools', '.os-tools', '.g-tools'].map(s => card.querySelector(s)).find(vis);
    if (!t || !b) return;
    const head = document.querySelector('.top'), h = head && getComputedStyle(head).position === 'sticky' ? head.offsetHeight : 0;
    const side = b.closest('.ws-main'), top = t.getBoundingClientRect().top, bot = Math.max(b.getBoundingClientRect().bottom, side ? side.getBoundingClientRect().bottom : 0);
    const dy = bot > innerHeight ? Math.min(bot - innerHeight + 10, top - h - 8) : top < h ? top - h - 8 : 0;
    if (Math.abs(dy) > 4) scrollBy({top: dy, behavior: now || matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  };
  W.nick = () => { try { return localStorage.getItem('maeiltool.name') || ''; } catch (e) { return ''; } };
  // 랭킹 닉네임이 거절됐을 때 이유별 안내 (서버 namefilter.check의 why)
  W.nameErr = why => why === 'word' ? W.L('욕설·비하·운영자 사칭으로 보이는 말이 있어 쓸 수 없습니다. 다른 닉네임을 써 주세요', 'That name looks rude or like staff. Please pick another')
    : why === 'contact' ? W.L('연락처나 광고로 보이는 닉네임은 쓸 수 없습니다', "Names that look like contact info or ads aren't allowed")
    : W.L('2~10자 한글·영문·숫자로 써 주세요', 'Use 2–10 letters or numbers');
  // 연속 참여: 오늘의 판을 하루라도 거르지 않고 한 날 수 (이 기기에만 저장)
  const SK = 'maeiltool.streak', dnum = d => Date.UTC(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6, 8)) / 864e5;
  const sRead = () => { try { return JSON.parse(localStorage.getItem(SK)) || {}; } catch (e) { return {}; } };
  W.kday = () => new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10).replace(/-/g, '');   // 한국 시간 날짜
  W.streakOf = name => { const r = sRead()[name]; if (!r || !/^\d{8}$/.test(r.last)) return {n: 0, best: 0}; const gap = dnum(W.kday()) - dnum(r.last); return {n: gap <= 1 ? r.n : 0, best: r.best || r.n, today: gap === 0}; };
  W.streak = (name, day) => {
    if (!/^\d{8}$/.test(day || '')) return W.streakOf(name);
    const all = sRead(), r = all[name] || {last: '', n: 0, best: 0};
    if (r.last !== day) { r.n = /^\d{8}$/.test(r.last) && dnum(day) - dnum(r.last) === 1 ? r.n + 1 : 1; r.last = day; r.best = Math.max(r.best || 0, r.n); }
    all[name] = r; try { localStorage.setItem(SK, JSON.stringify(all)); } catch (e) {}
    if (day === W.kday()) { if (W.dcRefresh) W.dcRefresh(true); setTimeout(() => W.dcNext && W.dcNext(), 0); }   // 오늘의 도전 표시를 바로 고치고, 3개를 다 끝냈으면 도장. 남았으면 결과 아래에 다음 게임
    return {n: r.n, best: r.best, today: true};
  };
  W.streakText = n => n >= 2 ? W.L(`🔥 ${n}일 연속`, `🔥 ${n}-day streak`) : '';
  // 랭킹 위 한 줄: 어제 1등과 내 연속 참여. 내 순위가 지난번에 본 것보다 오르내렸으면 화살표로 알려 줌
  W.rankStrip = (el, d, fmt, sname) => {
    if (!el) return;
    const bits = [];
    if (d.yday) bits.push(W.L(`어제 1등 ${d.yday.n} · ${fmt(d.yday.s)}`, `Yesterday's #1: ${d.yday.n} · ${fmt(d.yday.s)}`));
    const k = W.streakOf(sname);   // 아직 오늘 안 했으면 '오늘 하면 n일째'로 이어 가기를 권함
    if (k.n && !k.today) bits.push(W.L(`🔥 오늘 하면 ${k.n + 1}일 연속`, `🔥 Play today for a ${k.n + 1}-day streak`));
    else if (k.n >= 2) bits.push(W.streakText(k.n));
    el.textContent = bits.join('  ·  '); el.hidden = !bits.length;
  };
  W.rankMove = (g, d) => {   // 같은 날 지난번에 본 내 순위와 비교: '↑2' 같은 글자, 처음이면 ''
    if (!d || !d.me) return '';
    let all = {}; try { all = JSON.parse(localStorage.getItem('maeiltool.rk')) || {}; } catch (e) {}
    const was = all[g] && all[g].day === d.day ? all[g].rank : 0;
    all[g] = {day: d.day, rank: d.me.rank}; try { localStorage.setItem('maeiltool.rk', JSON.stringify(all)); } catch (e) {}
    return !was || was === d.me.rank ? '' : was > d.me.rank ? W.L(` (${was - d.me.rank}계단 올라감 ↑)`, ` (up ${was - d.me.rank} ↑)`) : W.L(` (${d.me.rank - was}계단 내려감 ↓)`, ` (down ${d.me.rank - was} ↓)`);
  };
  // 친구 도전장: 결과에 서버 서명을 받아 링크(?c=서명&ck=종류)로 보내면, 받은 사람은 먼저 친구 기록을 보고 시작함.
  // 주소의 숫자를 고치면 서명이 맞지 않아 기록을 보여 주지 않음 (반응속도 테스트와 같은 방식)
  // o: {kind(): 지금 종류, fmt(v), low: 작을수록 좋은 기록, box: 안내 줄, banner(v, k): 안내 글, onRival(v, k)}
  W.challenge = o => {
    const L = W.L, qs = new URLSearchParams(location.search), c = qs.get('c'), ck = qs.get('ck');
    let rival = null, token = null;
    if (c && ck && /^[a-z0-9-]{2,20}$/.test(ck)) {
      fetch(`/api/challenge?k=${ck}&c=${encodeURIComponent(c.slice(0, 64))}`).then(r => r.ok ? r.json() : null).then(d => {
        if (!o.box) return;
        o.box.hidden = false;
        if (!d || !d.v) { o.box.textContent = L('기록을 확인할 수 없는 도전 링크입니다. 직접 해 보세요!', "This challenge link can't be verified. Give it a try yourself!"); return; }
        rival = {v: d.v, k: ck}; o.box.textContent = o.banner(d.v, ck);
        if (o.onRival) o.onRival(d.v, ck);
      }).catch(() => {});
    }
    return {
      get rival() { return rival; },
      sign(v) {   // 결과가 나오면 바로 서명을 받아 둠 (공유를 누르는 순간 공유 창이 뜨게)
        token = null; const k = o.kind();
        fetch('/api/challenge', {method: 'POST', body: JSON.stringify({k, v})}).then(r => r.ok ? r.json() : null)
          .then(d => { if (d && d.c && parseInt(d.c) === v) token = {c: d.c, k, v}; }).catch(() => {});
      },
      vs(v) {   // 친구 기록과 비교한 한 줄 ('' = 친구 링크로 오지 않았거나 종류가 다름)
        if (!rival || rival.k !== o.kind()) return '';
        const d = o.low ? rival.v - v : v - rival.v;
        return d > 0 ? L(`친구를 이겼습니다! 🎉 (친구 ${o.fmt(rival.v)})`, `You beat your friend! 🎉 (friend: ${o.fmt(rival.v)})`)
          : d === 0 ? L(`친구와 똑같습니다 (${o.fmt(rival.v)})`, `Tied with your friend (${o.fmt(rival.v)})`)
          : L(`친구 기록 ${o.fmt(rival.v)}까지 조금 더!`, `So close to your friend's ${o.fmt(rival.v)}!`);
      },
      share(text, v) {   // 서명이 있으면 도전 링크, 없으면 페이지 주소만
        const ok = token && token.v === v && token.k === o.kind();
        history.replaceState(null, '', location.pathname + (ok ? `?c=${token.c}&ck=${token.k}` : ''));
        W.share(text);
      },
    };
  };
  // 결과 이미지 카드: 점수·순위를 정사각형 그림(1080px)으로 그려 휴대폰은 공유 창, 컴퓨터는 파일로 저장
  // o: {icon: 아이콘 이름, color: 진한 색, title, when, big, sub, line, text: 공유 글, file: 파일 이름 앞부분}
  W.card = async o => {
    const L = W.L, S = 1080, cv = document.createElement('canvas'); cv.width = cv.height = S;
    const x = cv.getContext('2d'), F = '-apple-system, "Apple SD Gothic Neo", "Malgun Gothic", "Noto Sans KR", "Segoe UI", sans-serif';
    const rr = (X, Y, w, h, r) => { x.beginPath(); x.roundRect ? x.roundRect(X, Y, w, h, r) : x.rect(X, Y, w, h); };
    const fit = (t, size, max, weight) => { let n = size; do { x.font = `${weight} ${n}px ${F}`; n -= 4; } while (x.measureText(t).width > max && n > 20); };
    x.fillStyle = '#F1F5F9'; x.fillRect(0, 0, S, S);
    rr(60, 60, S - 120, S - 120, 56); x.fillStyle = '#FFFFFF'; x.fill(); x.lineWidth = 3; x.strokeStyle = '#E2E8F0'; x.stroke();
    rr(120, 120, 168, 168, 44); x.fillStyle = o.color; x.fill();
    try {   // 도구 아이콘을 그림으로 (게임 아이콘은 진한 바탕 위 흰 그림이라 바탕색을 currentColor로)
      const t = await fetch('/assets/icons.svg?d=' + W.kday()).then(r => r.text());
      const m = t.match(new RegExp(`<symbol id="i-${o.icon}"([^>]*)>([\\s\\S]*?)</symbol>`));
      if (m) {
        const line = !/stroke="none"/.test(m[1]);
        const svg = `<svg xmlns="http://www.w3.org/2000/svg"${m[1]} width="120" height="120" color="${line ? '#FFFFFF' : o.color}">${m[2]}</svg>`;
        const img = new Image(); img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); await img.decode();
        x.drawImage(img, 144, 144, 120, 120);
      }
    } catch (e) {}
    x.textBaseline = 'alphabetic'; x.textAlign = 'left';
    x.fillStyle = '#0F172A'; fit(o.title, 60, 620, 800); x.fillText(o.title, 324, 196);
    x.fillStyle = '#5B6B82'; fit(o.when || '', 36, 620, 600); x.fillText(o.when || '', 324, 252);
    x.textAlign = 'center';
    x.fillStyle = o.color; fit(o.big, 180, 820, 800); x.fillText(o.big, S / 2, 590);
    if (o.sub) { x.fillStyle = '#0F172A'; fit(o.sub, 50, 820, 700); x.fillText(o.sub, S / 2, 690); }
    if (o.line) { x.fillStyle = '#5B6B82'; fit(o.line, 40, 820, 600); x.fillText(o.line, S / 2, 760); }
    x.fillStyle = '#E2E8F0'; x.fillRect(120, 846, S - 240, 3);
    x.textAlign = 'left'; x.fillStyle = '#0F172A'; x.font = `800 40px ${F}`; x.fillText(L('매일툴', 'MaeilTool'), 120, 926);
    x.fillStyle = '#5B6B82'; x.font = `600 32px ${F}`; x.fillText('maeiltool.com', 120, 972);
    x.textAlign = 'right'; x.fillStyle = o.color; x.font = `800 40px ${F}`; x.fillText(L('나를 이길 수 있나요?', 'Can you beat me?'), S - 120, 950);
    const blob = await new Promise(r => cv.toBlob(r, 'image/png'));
    if (!blob) return W.toast(L('이미지를 만들지 못했습니다. 다시 눌러 주세요', 'Could not make the image. Please try again'));
    const name = `maeiltool-${o.file || 'result'}-${W.kday()}.png`, file = new File([blob], name, {type: 'image/png'});
    if (matchMedia('(pointer: coarse)').matches && navigator.canShare && navigator.canShare({files: [file]})) {
      try { await navigator.share({files: [file], text: o.text || ''}); return; } catch (e) { if (e.name === 'AbortError') return; }
    }
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    W.toast(L('결과 이미지를 저장했습니다', 'Result image saved'));
  };
  // 올해 최고 기록 (상위 5명과 내 순위). p: 랭킹판 id 앞글자
  W.yearBoard = (p, d, fmt) => {
    const $ = s => document.getElementById(p + '-' + s), L = W.L, y = d && d.year, yb = $('yr');
    if (!yb) return;
    yb.hidden = !y || !y.top.length;
    if (!y || !y.top.length) return;
    if (y.lv) fmt = v => L(`${v}단계`, `Level ${v}`);   // 색 정렬: 올해 가장 높이 깬 단계
    $('yr-h').textContent = y.lv ? L(`${y.y}년 최고 단계`, `${y.y} highest level`) : L(`${y.y}년 최고 기록`, `${y.y} best`);
    $('yr-list').replaceChildren(...y.top.slice(0, 5).map((x, i) => { const li = document.createElement('li');
      li.append(Object.assign(document.createElement('i'), {textContent: i + 1}), W.rkName(x), Object.assign(document.createElement('b'), {textContent: fmt(x.s)})); return li; }));
    $('yr-me').textContent = y.me ? L(`올해 내 순위 ${y.me.rank}위 · ${fmt(y.me.score)}`, `Your rank this year: #${y.me.rank} · ${fmt(y.me.score)}`) : '';
  };
  W.rankBoard = (p, o) => {
    const $ = s => document.getElementById(p + '-' + s), L = W.L, list = $('rank-list'), form = $('nick-form'), inp = $('nick-in'), err = $('nick-err');
    let data = null, all = false;
    const setNick = n => {
      try { n ? localStorage.setItem('maeiltool.name', n) : localStorage.removeItem('maeiltool.name'); } catch (e) {}
      const b = $('nick'); b.textContent = n || L('아직 정하지 않았습니다', 'Not set yet'); b.classList.toggle('none', !n);
      $('rename').textContent = n ? L('바꾸기', 'Change') : L('정하기', 'Set name');
    };
    const show = d => {
      data = d; const me = d.me, day = d.day ? `${+d.day.slice(4, 6)}/${+d.day.slice(6)}` : '';
      $('rank-h').textContent = o.title(d.day ? L(`${+d.day.slice(4, 6)}월 ${+d.day.slice(6)}일`, day) : '');
      $('rank-n').textContent = d.total ? L(`${d.total}명 참여 · 자정에 새로 시작합니다`, `${d.total} players · resets at midnight KST`) : o.empty();
      list.replaceChildren(...d.top.slice(0, all ? 50 : 10).map((x, i) => {
        const li = document.createElement('li'); if (me && me.rank === i + 1 && me.name === x.n) li.className = 'me';
        li.append(Object.assign(document.createElement('i'), {textContent: i + 1}), W.rkName(x), Object.assign(document.createElement('b'), {textContent: o.fmt(x.s)}));
        return li;
      }));
      $('rank-more').hidden = all || d.top.length <= 10;
      $('rank-me').textContent = me ? L(`내 순위 ${me.rank}위 · 오늘 기록 ${o.fmt(me.score)}`, `You: #${me.rank} · today ${o.fmt(me.score)}`) + W.rankMove(o.g(), d) : '';
      W.rankStrip($('rank-y'), d, o.fmt, o.streak || o.g());
      W.yearBoard(p, d, o.fmt);
    };
    const load = () => fetch(`/api/rank?g=${o.g()}&d=${W.dev()}`).then(r => r.ok ? r.json() : null).then(d => d ? show(d) : 0)
      .catch(() => { $('rank-n').textContent = L('랭킹을 불러오지 못했습니다. 잠시 뒤 새로고침해 주세요', 'Could not load the ranking. Please refresh later'); });
    const openNick = msg => { form.hidden = false; err.textContent = msg || ''; inp.value = W.nick(); inp.focus(); inp.select(); };
    $('rank-more').addEventListener('click', () => { all = true; if (data) show(data); });
    $('rename').addEventListener('click', () => form.hidden ? openNick() : (form.hidden = true));
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const v = inp.value.trim().replace(/\s+/g, ' ');
      if (v.length < 2) { err.textContent = L('두 글자 이상 써 주세요', 'At least 2 characters'); return; }
      const btn = form.querySelector('button'); btn.disabled = true;
      try {
        const r = await fetch('/api/name', {method: 'POST', body: JSON.stringify({name: v, d: W.dev()})});
        const d = await r.json().catch(() => ({}));
        if (r.status === 400 && d.e === 'name') { err.textContent = W.nameErr(d.why); return; }
        if (!r.ok) throw 0;
        setNick(v); form.hidden = true; W.toast(L(`닉네임을 '${v}'(으)로 정했습니다`, `Your name is now ${v}`));
        if (o.onName) o.onName(v); else load();
      } catch (er) { err.textContent = L('저장하지 못했습니다. 잠시 뒤 다시 눌러 주세요', 'Could not save. Please try again'); }
      finally { btn.disabled = false; }
    });
    setNick(W.nick());
    return {load, show, openNick, get: () => data};
  };
  // 오늘의 판 랭킹 (블록 채우기·숫자 합치기·색 정렬): 판 받기, 끝난 판 올리기, 닉네임이 없으면 정한 뒤 이어서 올리기
  W.playDaily = (p, g, o) => {
    const L = W.L; let pend = null;
    const rank = W.rankBoard(p, {g: () => g, fmt: o.fmt, streak: g, title: o.title, empty: o.empty, onName: () => pend ? send() : rank.load()});
    rank.load();
    const start = () => fetch('/api/pl', {method: 'POST', body: JSON.stringify({g})}).then(r => r.ok ? r.json() : Promise.reject(0));
    async function send(x) {
      if (x) { pend = x; W.streak(g, W.kday()); }   // 끝낸 날로 기록 (랭킹에 올리지 않아도 '오늘의 도전'에 표시)
      if (!pend) return;
      const name = W.nick();
      if (!name) { rank.openNick(); W.toast(L('닉네임을 정하면 오늘의 랭킹에 올라갑니다', "Set a name to join today's ranking")); return; }
      try {
        const r = await fetch('/api/pl', {method: 'POST', body: JSON.stringify({g, tok: pend.tok, moves: pend.moves, name, d: W.dev()})});
        const d = await r.json().catch(() => ({}));
        if (r.ok && d.top) {
          pend = null; rank.show(d);
          const k = W.streak(g, d.day);
          if (d.me) W.toast(L(`오늘의 랭킹 ${d.me.rank}위입니다`, `You're #${d.me.rank} today`) + (W.streakText(k.n) ? ' · ' + W.streakText(k.n) : ''));
          o.ranked && o.ranked(d);
        }
        else if (d.old) { pend = null; W.toast(L('자정이 지나 어제 판은 랭킹에 넣지 않았습니다', "Past midnight, so yesterday's board was not ranked")); }
        else if (r.status === 400 && d.e === 'name') rank.openNick(W.nameErr(d.why));
        else if (r.status === 400) { pend = null; W.toast(L('기록을 확인하지 못해 랭킹에 올리지 못했습니다', "We couldn't verify this game, so it was not ranked")); }
        else throw 0;
      } catch (e) { W.toast(L('랭킹에 올리지 못했습니다. 닉네임 저장을 다시 누르면 다시 올립니다', "Couldn't submit. Save your name again to retry")); }
    }
    return {rank, start, send};
  };
  // 게임 효과: 지울 때 튀는 점, 떠오르는 점수, 축하 종이 조각. '동작 줄이기' 설정이면 하지 않음
  const fxCalm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let fxBox = null;
  const fxLayer = () => { if (!fxBox || !fxBox.isConnected) { fxBox = document.createElement('div'); fxBox.className = 'fx-layer'; fxBox.setAttribute('aria-hidden', 'true'); document.body.append(fxBox); } return fxBox; };
  const fxEl = (cls, x, y) => { const e = document.createElement('span'); e.className = cls; e.style.left = x + 'px'; e.style.top = y + 'px'; fxLayer().append(e); return e; };
  W.burst = (x, y, colors, n = 8) => {
    if (fxCalm || !W.fxOn()) return;
    colors = [].concat(colors);
    for (let i = 0; i < n; i++) {
      const e = fxEl('fx-dot', x, y), ang = Math.PI * 2 * (i / n) + Math.random() * .6, dist = 26 + Math.random() * 30;
      e.style.background = colors[i % colors.length];
      e.animate([{transform: 'translate(0,0) scale(1)', opacity: 1}, {transform: `translate(${Math.cos(ang) * dist}px,${Math.sin(ang) * dist}px) scale(.2)`, opacity: 0}],
        {duration: 520 + Math.random() * 200, easing: 'cubic-bezier(.2,.7,.3,1)'}).onfinish = () => e.remove();
    }
  };
  W.pop = (x, y, text, big) => {
    if (fxCalm || !W.fxOn()) return;
    const e = fxEl('fx-pop' + (big ? ' big' : ''), x, y); e.textContent = text;
    e.animate([{transform: 'translate(-50%,-30%) scale(.6)', opacity: 0}, {transform: 'translate(-50%,-80%) scale(1.08)', opacity: 1, offset: .25}, {transform: 'translate(-50%,-160%) scale(1)', opacity: 0}],
      {duration: big ? 1200 : 900, easing: 'ease-out'}).onfinish = () => e.remove();
  };
  W.confetti = (n = 70) => {
    if (fxCalm || !W.fxOn()) return;
    const sty = W.fxStyle ? W.fxStyle() : 'basic';
    const C = {basic: ['#2563EB', '#60A5FA', '#F59E0B', '#22C55E', '#F43F5E', '#A855F7'], petal: ['#F9A8D4', '#F472B6', '#86EFAC', '#FBCFE8'], star: ['#FACC15', '#FDE047', '#F59E0B'],
               heart: ['#F43F5E', '#FB7185', '#EC4899'], gem: ['#22D3EE', '#818CF8', '#A78BFA', '#38BDF8'], gold: ['#F59E0B', '#FBBF24', '#FDE68A', '#D97706'],
               flame: ['#F97316', '#FDE047', '#EF4444', '#FDBA74'], peak: ['#FB7185', '#818CF8', '#A5B4FC', '#FFFFFF']}[sty] || ['#2563EB'];
    if (sty === 'gold') n = Math.round(n * 1.4);
    for (let i = 0; i < n; i++) {
      const e = fxEl('fx-conf' + (sty === 'basic' ? '' : ' fx-' + sty), Math.random() * innerWidth, -16); e.style.background = C[i % C.length];
      const dx = (Math.random() - .5) * 160, rot = (Math.random() - .5) * 900;
      e.animate([{transform: 'translate(0,0) rotate(0)', opacity: 1}, {transform: `translate(${dx}px,${innerHeight * (.7 + Math.random() * .4)}px) rotate(${rot}deg)`, opacity: .9}],
        {duration: 1600 + Math.random() * 1200, delay: Math.random() * 300, easing: 'cubic-bezier(.25,.6,.4,1)'}).onfinish = () => e.remove();
    }
  };
  W.bump = el => { if (!fxCalm && el && el.animate) el.animate([{transform: 'scale(1)'}, {transform: 'scale(1.22)'}, {transform: 'scale(1)'}], {duration: 280, easing: 'ease-out'}); };
  // 효과 끄기 설정 (게임 화면의 '효과' 버튼): 기본은 켬
  W.fxOn = () => { try { return localStorage.getItem('maeiltool.fx') !== 'off'; } catch (e) { return true; } };
  W.center = el => { const r = el.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
  W.toast = msg => {
    let t = W.$('.toast');
    if (!t) { t = document.createElement('div'); t.className = 'toast'; t.setAttribute('role', 'status'); document.body.appendChild(t); }
    t.textContent = msg; t.classList.add('show');
    clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('show'), 1800);
  };
  // 사이트가 만드는 공유 링크에는 어디서 공유됐는지 utm 꼬리표를 붙임 (방문 통계에서 공유로 온 사람을 구분).
  // 도전장(?c=, ?ck=)·룰렛 항목(?i=) 같은 기존 값은 그대로 두고, 받은 사람이 열면 주소창에서 꼬리표를 바로 지움
  const camp = () => (location.pathname.split('/').filter(x => x && !['calc', 'tools', 'games'].includes(x)).join('-') || 'home').toLowerCase().replace(/[^a-z0-9_.-]/g, '').slice(0, 40) || 'home';
  W.shareUrl = (where, hash) => {
    const u = new URL(location.href); u.hash = hash || '';
    [...u.searchParams.keys()].filter(k => k.startsWith('utm_')).forEach(k => u.searchParams.delete(k));
    u.searchParams.set('utm_source', where); u.searchParams.set('utm_medium', 'share'); u.searchParams.set('utm_campaign', camp());
    return u.toString();
  };
  // 오늘의 판 결과 글에 한 줄을 더함: 몇 번째 날인지와 오늘의 도전 3개 중 끝낸 것 (🟩 끝냄, ⬜ 아직). 글로 붙여 넣어도 한눈에 보임
  W.shareTag = text => {
    if (!text || !document.querySelector('.page.gp') || !/오늘의|today/i.test(text)) return text;
    const n = Math.round(dnum(W.kday()) - dnum('20261204')) + 1, box = document.querySelector('.dc');
    const picks = box ? W.$$('li:not([hidden]) a', box) : [];
    if (!picks.length) return text + '\n' + W.L(`매일툴 #${n}`, `MaeilTool daily #${n}`);
    return text + '\n' + `매일툴 오늘의 도전 #${n} ` + picks.map(a => a.classList.contains('done') ? '🟩' : '⬜').join('');
  };
  W.share = async (text, hash) => {   // hash: 링크에 담아 보낼 상태 (사다리 모양). # 뒤라 서버로 가지 않음
    text = W.shareTag(text);
    const data = {title: document.title, text: text || '', url: W.shareUrl('native', hash)};
    if (navigator.share) { try { await navigator.share(data); return; } catch (e) { if (e.name === 'AbortError') return; } }
    const link = W.shareUrl('copy', hash), all = text ? text + '\n' + link : link;   // 공유 창이 없으면 결과 글과 링크를 함께 복사
    try { await navigator.clipboard.writeText(all); W.toast(text ? W.L('결과와 링크를 복사했습니다', 'Result and link copied') : W.L('링크를 복사했습니다', 'Link copied')); }
    catch (e) { prompt(W.L('아래 내용을 복사하세요', 'Copy this'), all); }
  };
  // 씨앗으로 정해지는 난수 (서버 daily_games.Rng와 같은 값). r.s를 저장했다 되돌리면 같은 수가 다시 나옴
  W.rng = seed => { const r = () => { r.s = (r.s + 0x6D2B79F5) >>> 0; let t = Math.imul(r.s ^ r.s >>> 15, 1 | r.s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; r.s = seed >>> 0; return r; };
  // 고른 바탕(.seg button::before)을 앞서 고른 자리에서 새 자리로 미끄러뜨림
  const slide = (a, b) => {
    if (!b.animate || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const p = a.getBoundingClientRect(), n = b.getBoundingClientRect();
    if (!p.width || !n.width) return;
    try { b.animate([{transform: `translate(${p.left - n.left}px,${p.top - n.top}px) scale(${p.width / n.width},${p.height / n.height})`}, {transform: 'none'}],
      {duration: 220, easing: 'cubic-bezier(.2,.8,.2,1)', pseudoElement: '::before'}); } catch (e) {}
  };
  // 세그먼트 버튼
  W.seg = (box, onChange) => {
    const bs = W.$$('button', box);
    const set = v => { bs.forEach(b => b.setAttribute('aria-pressed', b.dataset.v === v)); box.dataset.value = v; };
    bs.forEach(b => b.addEventListener('click', () => {
      const from = bs.find(x => x.getAttribute('aria-pressed') === 'true');
      set(b.dataset.v); if (from && from !== b) slide(from, b);
      onChange && onChange(b.dataset.v);
    }));
    set(box.dataset.value || bs[0].dataset.v);
    return {get: () => box.dataset.value, set};
  };
  // 접힌 조건(ui.opts)의 요약 한 줄: 안의 값이 바뀔 때마다 fn()으로 다시 씀
  W.opts = (fn, id = 'opts') => {
    const box = W.$('#' + id), sum = W.$('#' + id + '-sum'); if (!box || !sum) return () => {};
    const upd = () => { sum.textContent = fn(); };
    box.addEventListener('input', upd); box.addEventListener('click', () => setTimeout(upd, 0));
    upd(); return upd;
  };
  // 결과 아래 '어떻게 계산했나' (ui.how_box): rows = [[이름, 식, 값], ...], src = 근거 법령·기준일 한 줄
  W.how = (rows, src) => {
    const ol = W.$('#how-steps'); if (!ol) return;
    ol.innerHTML = rows.map(([k, f, v]) => `<li><b>${k}</b><span class="how-f">${f}</span><span class="how-v">= ${v}</span></li>`).join('');
    W.$('#how-src').textContent = src || '';
  };
  // 입력 실수 안내 (ui.check_warn): 글이 없으면 숨김
  W.chk = (t, id = 'chk') => { const e = W.$('#' + id); if (!e) return; e.textContent = t || ''; e.hidden = !t; };
  W.stepper = (box, min, max, onChange) => {
    const out = W.$('output', box);
    const [dec, inc] = W.$$('button', box);
    const set = v => { v = Math.max(min, Math.min(max, v)); out.value = out.textContent = v; box.dataset.value = v; dec.disabled = v <= min; inc.disabled = v >= max; };
    dec.addEventListener('click', () => { set(+box.dataset.value - 1); onChange && onChange(); });
    inc.addEventListener('click', () => { set(+box.dataset.value + 1); onChange && onChange(); });
    set(+box.dataset.value || min);
    return {get: () => +box.dataset.value, set};
  };
  // 결과 비교: 지금 결과를 A로 고정해 두고 입력을 바꾸면 A와 지금(B)을 나란히 보여 줌.
  // now()는 {t: '연봉 4,000만 원', v: [{k: '월 실수령액', n: 3012340, up: true}]} 또는 null. up: 클수록 좋은 값
  W.versus = (key, now) => {
    const btn = W.$('#vs-pin'), box = W.$('#vs'); if (!btn || !box) return () => {};
    const sk = 'maeiltool.vs.' + key;
    let A = null; try { A = JSON.parse(sessionStorage.getItem(sk) || 'null'); } catch (e) {}
    const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
    const draw = () => {
      const B = now();
      btn.hidden = !B;
      btn.textContent = A ? '지금 결과를 A로 다시 고정' : '이 결과 고정하고 비교';
      if (!A || !B) { box.hidden = true; return; }
      box.hidden = false;
      const same = A.t === B.t && A.v.every((x, i) => B.v[i] && x.n === B.v[i].n);
      W.$('#vs-note').textContent = same ? '입력을 바꾸면 A와 지금 결과(B)의 차이를 보여 줍니다' : '';
      W.$('#vs-body').innerHTML = `<tr><th scope="row">조건</th><td>${esc(A.t)}</td><td>${esc(B.t)}</td></tr>` + A.v.map((a, i) => {
        const b = B.v[i]; if (!b) return '';
        const d = Math.round(b.n) - Math.round(a.n), good = d === 0 ? '' : (d > 0) === a.up ? 'up' : 'down';
        return `<tr><th scope="row">${esc(a.k)}</th><td>${W.won(a.n)}</td><td>${W.won(b.n)}${d ? `<small class="vs-d ${good}">${d > 0 ? '+' : '−'}${W.won(Math.abs(d))}</small>` : '<small class="vs-d">같음</small>'}</td></tr>`;
      }).join('');
    };
    btn.addEventListener('click', () => {
      const B = now(); if (!B) return;
      A = B; try { sessionStorage.setItem(sk, JSON.stringify(A)); } catch (e) {}
      draw(); W.toast('A로 고정했습니다. 입력을 바꿔 B와 비교해 보세요');
    });
    W.$('#vs-x').addEventListener('click', () => { A = null; try { sessionStorage.removeItem(sk); } catch (e) {} draw(); btn.focus(); });
    return draw;
  };
  W.bytes = b => b < 1024 ? b + 'B' : b < 1048576 ? (b / 1024).toFixed(0) + 'KB' : (b / 1048576).toFixed(1) + 'MB';
  // files: [{name, blob}] → ZIP(저장 방식, 이름은 UTF-8). 사진·PDF는 이미 압축된 형식이라 다시 압축하지 않음
  let crcT = null;
  W.zip = async files => {
    if (!crcT) { crcT = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; crcT[n] = c >>> 0; } }
    const enc = new TextEncoder(), parts = [], cen = [], d = new Date();
    const tm = (d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1), dt = ((d.getFullYear() - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate();
    let off = 0;
    for (const f of files) {
      const data = new Uint8Array(await f.blob.arrayBuffer()), nm = enc.encode(f.name);
      let c = 0xFFFFFFFF; for (let i = 0; i < data.length; i++) c = crcT[(c ^ data[i]) & 255] ^ (c >>> 8); c = (c ^ 0xFFFFFFFF) >>> 0;
      const h = new DataView(new ArrayBuffer(30));
      h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(6, 0x0800, true); h.setUint16(10, tm, true); h.setUint16(12, dt, true);
      h.setUint32(14, c, true); h.setUint32(18, data.length, true); h.setUint32(22, data.length, true); h.setUint16(26, nm.length, true);
      parts.push(h, nm, f.blob);
      const e = new DataView(new ArrayBuffer(46));
      e.setUint32(0, 0x02014b50, true); e.setUint16(4, 20, true); e.setUint16(6, 20, true); e.setUint16(8, 0x0800, true); e.setUint16(12, tm, true); e.setUint16(14, dt, true);
      e.setUint32(16, c, true); e.setUint32(20, data.length, true); e.setUint32(24, data.length, true); e.setUint16(28, nm.length, true); e.setUint32(42, off, true);
      cen.push(e, nm); off += 30 + nm.length + data.length;
    }
    const size = cen.reduce((a, x) => a + x.byteLength, 0), end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true); end.setUint32(12, size, true); end.setUint32(16, off, true);
    return new Blob([...parts, ...cen, end], {type: 'application/zip'});
  };
  // PDF 도구가 함께 쓰는 pdf-lib: 처음 쓸 때 한 번만 받고, 받지 못하면 다음에 누를 때 다시 받음
  let pdfLib = null;
  W.pdfLib = () => pdfLib || (pdfLib = new Promise((ok, no) => {
    const s = document.createElement('script'); s.src = '/assets/vendor/pdf-lib.min.js';
    s.onload = () => ok(window.PDFLib); s.onerror = () => { pdfLib = null; no(new Error('pdf-lib')); }; document.head.appendChild(s);
  }));
  W.download = (blob, name) => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 30000);
  };
  // 결과가 화면 아래에 있으면 하단에 요약 막대를 띄움 (모바일에서 스크롤 없이 결과 확인)
  // 결과 상자를 영수증처럼: 위에 상호·발행 시각, 아래에 바코드와 주소 (장식이라 화면 읽기에서는 숨김)
  document.addEventListener('DOMContentLoaded', () => {
    const d = new Date(), p2 = n => String(n).padStart(2, '0');
    const when = `${d.getFullYear()}.${p2(d.getMonth() + 1)}.${p2(d.getDate())} ${p2(d.getHours())}:${p2(d.getMinutes())}`;
    const en = document.documentElement.lang === 'en';
    // 처음 결과가 나올 때 한 번만 영수증이 위에서 아래로 인쇄되듯 나옴 (입력을 바꿀 때마다 다시 하지 않음)
    const print = new MutationObserver(ms => ms.forEach(m => { const r = m.target; if (!r.hidden) { print.disconnect(); r.classList.add('printing'); r.addEventListener('animationend', () => r.classList.remove('printing'), {once: true}); if (r.id === 'out') countUp(W.$('.big', r)); } }));
    document.querySelectorAll('.result[hidden]').forEach(r => print.observe(r, {attributes: true, attributeFilter: ['hidden']}));
    // 기본값으로 처음부터 보이는 결과는 처음 화면에 들어올 때 한 번만 셈
    const out = W.$('#out:not([hidden])');
    if (out && 'IntersectionObserver' in window) { const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { io.disconnect(); countUp(W.$('.big', out)); } }); io.observe(out); }
    document.querySelectorAll('.result').forEach(r => {
      if (r.querySelector('.rc-h')) return;
      r.insertAdjacentHTML('afterbegin', `<div class="rc-h" aria-hidden="true"><b>${en ? 'MaeilTool' : '매일툴'}</b><span>${when}</span></div>`);
      r.insertAdjacentHTML('beforeend', '<div class="rc-f" aria-hidden="true"><i></i><span>maeiltool.com</span></div>');
    });
  });
  // 영수증이 처음 인쇄될 때 큰 금액을 0부터 세어 올림 (쉼표 있는 숫자가 하나일 때만). 진짜 글자는 처음부터 최종값이라
  // 화면 읽기·요약 막대는 최종값만 받고, 세는 숫자는 CSS ::after(data-n)로만 그림. 그 사이 값이 바뀌면 바로 멈춤
  function countUp(b) {
    const s = b && b.textContent, m = s && s.match(/\d[\d,]*(?:\.\d+)?/g);
    if (!m || m.length !== 1 || !m[0].includes(',') || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const to = parseFloat(m[0].replace(/,/g, '')), d = (m[0].split('.')[1] || '').length, t0 = performance.now();
    const fmt = v => v.toLocaleString('en-US', {minimumFractionDigits: d, maximumFractionDigits: d});
    let on = true;
    const stop = () => { on = false; mo.disconnect(); b.classList.remove('counting'); b.removeAttribute('data-n'); };
    const mo = new MutationObserver(stop); mo.observe(b, {childList: true, characterData: true, subtree: true});
    b.classList.add('counting');
    (function step(now) {
      if (!on) return;
      const t = Math.min(1, (now - t0) / 600);
      b.dataset.n = s.replace(m[0], fmt(to * (1 - Math.pow(1 - t, 3))));
      t < 1 ? requestAnimationFrame(step) : stop();
    })(t0);
  }
  // 스크롤 등장: 처음 잴 때 화면 밖에 있던 판만 숨겼다가, 들어올 때 한 번 올라오며 나타남 (JS가 없으면 처음부터 다 보임).
  // 영수증·광고·게임 판은 건드리지 않음
  document.addEventListener('DOMContentLoaded', () => {
    if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const seen = new WeakSet();
    const io = new IntersectionObserver(es => es.forEach(e => {
      const el = e.target, first = !seen.has(el); seen.add(el);
      if (first && e.isIntersecting) return io.unobserve(el);   // 처음부터 보이던 것은 그대로
      if (first) return el.classList.add('rv');
      if (!e.isIntersecting) return;
      io.unobserve(el); el.classList.add('rv-in');
      const end = ev => { if (ev.target === el) { el.removeEventListener('transitionend', end); el.classList.remove('rv', 'rv-in'); } }; el.addEventListener('transitionend', end);   // 끝나면 누르는 반응(:active) 등을 돌려줌
    }));
    W.$$('.tile, .card, .prose > *, .side > *').forEach(el => { if (!el.closest('.gp, .ad, .result') && !el.querySelector('.ad, .result, ins')) io.observe(el); });
  });
  document.addEventListener('DOMContentLoaded', () => {
    const out = W.$('#out'); if (!out || !('IntersectionObserver' in window)) return;
    const bar = document.createElement('button'); bar.className = 'peek'; bar.type = 'button'; bar.setAttribute('aria-hidden', 'true'); bar.tabIndex = -1;
    document.body.appendChild(bar);
    let below = false, typing = false, kb = 0;
    // 휴대폰 자판 높이: 자판이 올라오면 요약 막대를 자판 바로 위에 붙여, 치는 동안에도 결과가 보이게
    const vv = window.visualViewport, bottom = () => vv.offsetTop + vv.height;
    const measure = () => {
      const h = vv && vv.scale < 1.05 ? innerHeight - bottom() : 0, was = kb;
      kb = typing && h > 100 ? h : 0;
      bar.style.bottom = kb ? kb + 8 + 'px' : '';
      upd();
      const f = document.activeElement;   // 막대가 치고 있는 칸을 가리면 그만큼 올려 줌 (자판이 막 올라왔을 때 한 번)
      if (kb && !was && bar.classList.contains('show')) { const over = f.getBoundingClientRect().bottom + 12 - (bottom() - 68); if (over > 0) scrollBy(0, over); }
    };
    if (vv) { vv.addEventListener('resize', measure); vv.addEventListener('scroll', measure); addEventListener('scroll', () => { if (kb) upd(); }, {passive: true}); }
    document.addEventListener('focusin', e => { if (e.target.matches('input:not([type=range]):not([type=checkbox]), textarea')) { typing = true; measure(); } });
    document.addEventListener('focusout', () => { typing = false; clearTimeout(dt); dt = setTimeout(settle, 350); setTimeout(measure, 0); });
    // 방금보다: 조건을 바꿔 큰 금액이 달라지면 얼마나 늘고 줄었는지 결과 제목 옆에 잠깐 보여 줌.
    // 치는 중간 값은 견주지 않고, 다 치고 칸을 나온 뒤에 처음 금액과 견줌. 제목(k)이 바뀌면 다른 결과라 견주지 않음
    const read = () => { const k = W.$('.k', out), b = W.$('.big', out), m = !out.hidden && b && b.textContent.trim().match(/^(-?[\d,]+)원$/); return m ? {k: k ? k.textContent : '', v: +m[1].replace(/,/g, '')} : null; };
    let base = read(), dt = 0, dh = 0;
    const tip = document.createElement('span'); tip.className = 'delta'; tip.setAttribute('aria-hidden', 'true'); out.append(tip);
    const settle = () => {
      if (typing) return;
      const now = read(); if (!now) return;
      const d = base && base.k === now.k ? now.v - base.v : 0;
      base = now;
      if (!d) return;
      const diff = `${d > 0 ? '+' : '−'}${W.won(Math.abs(d))}`; tip.textContent = '방금보다 ' + diff;
      const k = W.$('.k', out), r = document.createRange(); r.selectNodeContents(k);
      tip.style.top = k.getBoundingClientRect().top - out.getBoundingClientRect().top - 2 + 'px';
      const hit = () => r.getBoundingClientRect().right + 8 > tip.getBoundingClientRect().left;
      if (hit()) tip.textContent = diff;   // 좁은 화면: 금액만, 그래도 자리가 없으면 넣지 않음
      if (hit()) return;
      tip.classList.add('on'); clearTimeout(dh); dh = setTimeout(() => tip.classList.remove('on'), 4000);
    };
    const upd = () => {
      const k = W.$('.k', out), b = W.$('.big', out);
      bar.replaceChildren(Object.assign(document.createElement('span'), {textContent: k ? k.textContent : W.L('결과', 'Result')}), Object.assign(document.createElement('b'), {textContent: b ? b.textContent : ''}));
      const off = kb ? !b || b.getBoundingClientRect().bottom > bottom() - 68 : below && !typing;   // 자판이 올라와 있으면 자판에 가린 결과도 '안 보임'
      const on = off && !out.hidden && !!(b && b.textContent.trim() && b.textContent.trim() !== '-');   // 아직 결과가 없으면('-') 띄우지 않음
      bar.classList.toggle('show', on);
      bar.setAttribute('aria-hidden', !on); bar.tabIndex = on ? 0 : -1;   // 숨어 있을 땐 키보드·스크린리더가 지나치게
    };
    // 큰 숫자가 막대 위로 온전히 보이면 막대를 내림 (같은 숫자를 두 번 보여 주지 않게)
    new IntersectionObserver(es => { const e = es[es.length - 1]; below = e.intersectionRatio < 1 && e.boundingClientRect.top > innerHeight / 2; upd(); }, {rootMargin: '0px 0px -64px 0px', threshold: [0, 1]}).observe(W.$('.big', out) || out);
    new MutationObserver(ms => {
      if (ms.every(m => m.target === tip || tip.contains(m.target))) return;
      upd();
      if (ms.some(m => m.type !== 'attributes')) { tip.classList.remove('on'); clearTimeout(dt); dt = setTimeout(settle, 350); }
    }).observe(out, {subtree: true, childList: true, characterData: true, attributes: true});
    bar.addEventListener('pointerdown', e => { if (kb) e.preventDefault(); });   // 자판이 먼저 내려가 막대가 도망가지 않게
    bar.addEventListener('click', () => { if (typing) document.activeElement.blur(); (W.$('.big', out) || out).scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center'}); });
  });
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-share]');
    if (b) { e.preventDefault(); W.share(b.dataset.share, b.dataset.hash); }
  });
  // 언어 고르기 메뉴: 바깥을 누르거나 Esc를 누르면 닫힘
  const lm = document.querySelector('details.lang');
  if (lm) {
    document.addEventListener('click', e => { if (lm.open && !lm.contains(e.target)) lm.open = false; });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && lm.open) { lm.open = false; lm.querySelector('summary').focus(); } });
  }
  // 다크 모드: 처음엔 기기 설정을 따르고, 버튼을 누르면 이 기기에 기억
  const root = document.documentElement, tb = document.getElementById('theme');
  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  if (tb) tb.addEventListener('click', () => {
    const next = isDark() ? 'light' : 'dark';
    root.classList.add('theming'); setTimeout(() => root.classList.remove('theming'), 400);   // 밝기가 확 바뀌지 않게 잠깐만 색을 부드럽게
    root.dataset.theme = next;
    try { localStorage.setItem('theme', next); } catch (e) {}
    tb.setAttribute('aria-label', next === 'dark' ? W.L('라이트 모드', 'Light mode') : W.L('다크 모드', 'Dark mode'));
  });
  if (tb && isDark()) tb.setAttribute('aria-label', W.L('라이트 모드', 'Light mode'));
  // 최근 쓴 도구: 도구 페이지를 열면 이 기기에 기억하고, 홈 맨 위에 보여 줌
  const RK = 'maeiltool.recent';
  const pg = document.querySelector('.page[data-tool]');
  let rec = [];
  try { rec = JSON.parse(localStorage.getItem(RK)) || []; if (!Array.isArray(rec)) rec = []; } catch (e) {}
  if (pg) {
    rec = [{p: pg.dataset.tool, i: pg.dataset.icon, s: pg.dataset.short, t: Date.now()}, ...rec.filter(r => r.p !== pg.dataset.tool)].slice(0, 8);
    try { localStorage.setItem(RK, JSON.stringify(rec)); } catch (e) {}
  }
  // 즐겨찾기: 도구 제목 옆 별을 누르면 이 기기에 기억하고, 홈 맨 위에 보여 줌
  const FK = 'maeiltool.fav';
  let fav = [];
  try { fav = JSON.parse(localStorage.getItem(FK)) || []; } catch (e) {}
  const ok = r => r && typeof r.p === 'string' && /^\/[a-z0-9][a-z0-9\/-]*$/.test(r.p);
  // 아이콘: 도구 이름(예: salary)이면 직접 그린 선 아이콘, 예전에 저장된 이모지는 주소에서 도구 이름을 찾아 바꿈
  const ico = r => {
    // 도구 이름으로 먼저 찾고, 예전에 이모지로 저장된 기록은 같은 주소의 타일에서 아이콘을 찾음 (금액별 페이지는 원래 도구 주소로 거슬러 올라감)
    let u1 = /^[a-z0-9-]+$/.test(r.i || '') && document.querySelector(`use[href$="#i-${r.i}"]`);
    for (let p = r.p; !u1 && p.length > 1; p = p.replace(/[^/]+\/$/, '')) u1 = document.querySelector(`a[href="${p}"] use[href*="icons.svg"]`);
    if (!u1) return null;
    const hc = u1.closest('[data-c]');
    const N = 'http://www.w3.org/2000/svg', s = document.createElementNS(N, 'svg'), u = document.createElementNS(N, 'use');
    s.setAttribute('class', 'ci'); if (hc) { s.dataset.c = hc.dataset.c; if ('p' in hc.dataset) s.dataset.p = ''; } s.setAttribute('aria-hidden', 'true'); u.setAttribute('href', u1.getAttribute('href')); s.append(u); return s;
  };
  const links = list => list.filter(ok).map(r => {
    const a = document.createElement('a'); a.href = r.p; const s = ico(r);
    if (s) a.append(s, r.s || ''); else a.textContent = `${r.i || ''} ${r.s || ''}`.trim();
    return a;
  });
  const fb = document.getElementById('fav');
  if (fb && pg) {
    const on = () => fav.some(f => f.p === pg.dataset.tool);
    const paint = () => { fb.setAttribute('aria-pressed', on()); fb.querySelector('span').textContent = on() ? '즐겨찾기됨' : '즐겨찾기'; };
    paint();
    fb.addEventListener('click', () => {
      fav = on() ? fav.filter(f => f.p !== pg.dataset.tool) : [{p: pg.dataset.tool, i: pg.dataset.icon, s: pg.dataset.short}, ...fav].slice(0, 12);
      try { localStorage.setItem(FK, JSON.stringify(fav)); } catch (e) {}
      paint();
      W.toast(on() ? '즐겨찾기에 넣었습니다. 홈 맨 위에서 바로 열 수 있습니다' : '즐겨찾기에서 뺐습니다');
    });
  }
  const fbox = document.getElementById('favs');
  if (fbox && fav.length) { fbox.querySelector('div').replaceChildren(...links(fav)); fbox.hidden = false; fbox.style.minHeight = ''; }
  const box = document.getElementById('recent');
  const recShow = rec.filter(r => ok(r) && !fav.some(f => f.p === r.p)).slice(0, 3);   // 즐겨찾기에 있는 건 빼 겹치지 않게
  if (box) {   // 이어서 하기: 최근에 쓴 것 3개를 한 줄씩. 넣은 값은 다른 사람이 볼 수 있어 금액을 쓰지 않고 '남아 있다'고만 알림
    const day = t => Math.floor((t + 9 * 36e5) / 864e5), inp = inRead();
    const when = t => { const n = day(Date.now()) - day(t); return n <= 0 ? '오늘 썼습니다' : n === 1 ? '어제 썼습니다' : `${n}일 전에 썼습니다`; };
    box.querySelector('div').replaceChildren(...recShow.map(r => {
      const a = document.createElement('a'), tx = document.createElement('span'), src = document.querySelector(`.tile[href="${r.p}"] .ic`), s = src ? src.cloneNode(true) : ico(r);
      a.href = r.p; if (s) a.append(s);
      tx.append(Object.assign(document.createElement('b'), {textContent: r.s || ''}), Object.assign(document.createElement('small'), {textContent: [r.t && when(r.t), inp[r.p] && '넣은 값 그대로 열립니다'].filter(Boolean).join(' · ') || '다시 열기'}));
      a.append(tx); return a;
    }));
    box.hidden = !recShow.length; box.style.minHeight = '';
    // 휴대폰에서는 긴 묶음을 4개까지만 보여 주고 나머지는 단추로 폄 (타일은 HTML에 그대로 있어 검색·도구 찾기에는 모두 나옴)
    W.$$('#home-list>.sec-h:not(#popular)+.grid').forEach(g => {
      const n = g.children.length - 4; if (n < 3) return;
      const m = document.createElement('button'), name = g.previousElementSibling.querySelector('h2').textContent;
      m.type = 'button'; m.className = 'btn ghost block more'; m.textContent = `${name} ${n}개 더 보기`;
      g.classList.add('cut'); g.after(m);
      m.addEventListener('click', () => { g.classList.remove('cut'); m.remove(); g.children[4].focus({preventScroll: true}); });
    });
    // 오늘의 판을 한 번이라도 해 본 사람에게는 오늘의 도전을 많이 쓰는 도구 바로 아래로 올림
    const dc = W.$('#home-list>.dc'), pop = W.$('#popular+.grid');
    if (dc && pop && Object.keys(sRead()).length) pop.after(dc);
  }
  // 홈 화면에 추가 안내: 휴대폰에서 다른 날 다시 온 사람에게만, 한 번 닫으면 다시 안 띄움
  const card = document.getElementById('a2hs');
  if (card) {
    const AK = 'maeiltool.a2hs', today = new Date().toISOString().slice(0, 10);
    let st = {}; try { st = JSON.parse(localStorage.getItem(AK)) || {}; } catch (e) {}
    if (!st.first) { st.first = today; try { localStorage.setItem(AK, JSON.stringify(st)); } catch (e) {} }
    const ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) && !/CriOS|FxiOS/.test(ua);
    const inapp = /KAKAOTALK|NAVER|Instagram|FBAN|FBAV|Line\//i.test(ua);
    const standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone;
    const phone = matchMedia('(pointer: coarse)').matches && innerWidth < 900;
    let ev = null;
    const show = () => { if (!st.no && !standalone && !inapp && phone && st.first !== today && (ev || ios)) card.hidden = false; };
    addEventListener('beforeinstallprompt', e => { e.preventDefault(); ev = e; show(); });
    if (ios) { W.$('#a2hs-t').textContent = 'Safari 아래쪽 공유 버튼(네모에 화살표)을 누르고 ‘홈 화면에 추가’를 고르면 앱처럼 열립니다.'; W.$('#a2hs-add').hidden = true; show(); }
    W.$('#a2hs-add').addEventListener('click', async () => { if (!ev) return; ev.prompt(); try { await ev.userChoice; } catch (e) {} ev = null; card.hidden = true; });
    W.$('#a2hs-no').addEventListener('click', () => { st.no = 1; try { localStorage.setItem(AK, JSON.stringify(st)); } catch (e) {} card.hidden = true; });
    addEventListener('appinstalled', () => { card.hidden = true; });
  }
  // 홈 화면에 추가하면 앱처럼 열리고, 한 번 본 페이지는 인터넷이 끊겨도 열림
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost'))
    addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}));
  // 내 방문 집계 제외: 주소 끝에 #notrack 을 붙여 열면 이 기기(브라우저)의 방문을 세지 않음, #track 이면 다시 셈
  const NT = 'maeiltool.notrack';
  let noTrack = false;
  try {
    if (location.hash === '#notrack' || location.hash === '#track') {
      if (location.hash === '#notrack') localStorage.setItem(NT, '1'); else localStorage.removeItem(NT);
      history.replaceState(null, '', location.pathname + location.search);
      W.toast(localStorage.getItem(NT) ? W.L('이 기기의 방문은 이제 통계에 넣지 않습니다', 'Visits from this device are no longer counted') : W.L('이 기기의 방문을 다시 통계에 넣습니다', 'Visits from this device are counted again'));
    }
    noTrack = localStorage.getItem(NT) === '1';
  } catch (e) {}
  if (noTrack) {   // 켜져 있는지 바닥글에서 바로 보이게
    const f = document.querySelector('footer nav');
    if (f) { const a = document.createElement('a'); a.href = '#track'; a.textContent = W.L('내 방문 집계 제외 중 (해제)', 'Not counting my visits (undo)'); a.addEventListener('click', e => { e.preventDefault(); location.hash = 'track'; location.reload(); }); f.append(a); }
  }
  // 자체 방문 통계: 본 페이지, 들어온 사이트, 광고 자리 수, 홈 화면 앱 여부, 첫 페이지 여부, utm 태그만 보냄 (서버는 IP 원본을 저장하지 않음)
  try {
    if (!noTrack && !navigator.webdriver && navigator.sendBeacon) {
      const q = new URLSearchParams(location.search), d = {p: location.pathname, r: document.referrer};
      d.ad = document.querySelectorAll('.ad ins.adsbygoogle').length;
      d.a = (matchMedia('(display-mode: standalone)').matches || navigator.standalone === true) ? 1 : 0;
      let first = 1; try { first = sessionStorage.getItem('mt_l') ? 0 : 1; sessionStorage.setItem('mt_l', '1'); } catch (e) {}
      d.l = first;
      [['us', 'utm_source'], ['um', 'utm_medium'], ['uc', 'utm_campaign']].forEach(([k, n]) => { const v = q.get(n); if (v) d[k] = v.toLowerCase().slice(0, 40); });
      // 들어온 방식: n 새로 열기, r 새로 고침, b 뒤로·앞으로 (대시보드는 n만 방문으로 셈)
      const nv = performance.getEntriesByType && performance.getEntriesByType('navigation')[0], nt = nv && {navigate: 'n', reload: 'r', back_forward: 'b'}[nv.type];
      if (nt) d.nt = nt;
      navigator.sendBeacon('/api/hit', JSON.stringify(d));
    }
  } catch (e) {}
  // 통계에 넘긴 뒤 utm 꼬리표는 주소창에서 지움 (주소를 복사해 퍼뜨려도 꼬리표가 따라가지 않게)
  try {
    const u = new URL(location.href), ks = [...u.searchParams.keys()].filter(k => k.startsWith('utm_'));
    if (ks.length) { ks.forEach(k => u.searchParams.delete(k)); history.replaceState(history.state, '', u.pathname + u.search + u.hash); }
  } catch (e) {}
  // 숫자 칸: 누르면 기존 값이 선택돼 바로 새로 칠 수 있고, 키보드의 다음(엔터)을 누르면 다음 칸으로, 마지막 칸에서는 키보드를 내려 결과가 보이게
  const isNum = el => el && el.tagName === 'INPUT' && /^(numeric|decimal)$/.test(el.inputMode);
  const nextNum = el => { const c = el.closest('.card'), all = c ? W.$$('input', c).filter(x => isNum(x) && !x.disabled && !x.readOnly && x.getClientRects().length && (!x.checkVisibility || x.checkVisibility()))   /* 접힌 조건 안의 칸은 건너뜀 */ : []; return all[all.indexOf(el) + 1]; };
  document.addEventListener('focusin', e => { if (isNum(e.target)) e.target.enterKeyHint = nextNum(e.target) ? 'next' : 'done'; });
  document.addEventListener('focusin', e => { if (isNum(e.target) && e.target.value) setTimeout(() => { try { e.target.select(); } catch (x) {} }, 0); });
  document.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.isComposing && isNum(e.target)) {
    e.preventDefault(); const n = nextNum(e.target); if (n) return n.focus();
    e.target.blur(); const b = W.$('#out:not([hidden]) .big');
    if (b && b.textContent.trim() !== '-') b.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'nearest'});
  } });
  // 홈 검색: 입력하는 대로 도구를 걸러 보여 줌
  const q = document.getElementById('tool-q');
  if (q) {
    // '많이 쓰는 도구'에도 같은 타일이 있어 주소로 한 번씩만
    const all = [...new Map([...document.querySelectorAll('#home-list .tile')].reverse().map(t => [t.getAttribute('href'), t])).values()].reverse(), res = document.getElementById('qres'), list = document.getElementById('home-list');
    // 초성 검색: 'ㅈㅎ'만 쳐도 주휴수당이 나오게 (한글 음절의 첫소리만 뽑아 둠)
    const CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';
    const cho = s => s.replace(/[가-힣]/g, c => CHO[Math.floor((c.charCodeAt(0) - 0xAC00) / 588)]);
    // 초성은 도구 이름과 다른 이름에서만, 낱말 안에서만 (설명까지 보면 엉뚱한 게 걸림)
    all.forEach(t => t.dataset.c = ' ' + cho(t.dataset.n) + ' ');
    const isCho = w => /^[ㄱ-ㅎ]{2,}$/.test(w);
    const run = () => {
      const words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      res.hidden = !words.length; list.hidden = !!words.length;
      if (!words.length) return;
      const hit = all.filter(t => words.every(w => isCho(w) ? t.dataset.c.includes(w) : t.dataset.k.includes(w)));
      const inName = t => words.every(w => isCho(w) || t.dataset.n.toLowerCase().includes(w));   // 이름에 든 것을 먼저 (설명에만 든 것은 뒤로)
      hit.sort((x, y) => inName(y) - inName(x));
      res.querySelector('.grid').replaceChildren(...hit.map(t => t.cloneNode(true)));
      document.getElementById('qnone').hidden = !!hit.length;
    };
    q.addEventListener('input', run);
    q.addEventListener('keydown', e => {
      if (e.key === 'Enter') { const a = res.querySelector('.tile'); if (a && !res.hidden) location.href = a.getAttribute('href'); }
      if (e.key === 'Escape') { q.value = ''; run(); }
    });
    // 컴퓨터에서는 어디서든 '/'를 누르면 바로 도구 찾기로 (입력 중일 때는 그대로 글자)
    document.addEventListener('keydown', e => {
      if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || e.isComposing) return;
      if (e.target.closest && e.target.closest('input, textarea, select, [contenteditable]')) return;
      e.preventDefault(); q.focus(); q.select();
    });
    run();
  }
  // 판을 처음 만진 뒤 한 번 게임 전체가 보이게 맞춤 (낮은 노트북 화면에서도 마우스로 처음 누르면 한 번 맞춤)
  const gc = document.querySelector('.page.gp>.col>.card');
  if (gc) {
    // 한 번 휴대폰으로 해 본 게임은 다음에 열 때부터 바로 게임 화면에 맞춤 (처음 온 사람은 제목·설명부터 보게 둠)
    const FK = 'maeiltool.gfit', here = location.pathname;
    let seen = []; try { seen = JSON.parse(localStorage.getItem(FK)) || []; } catch (e) {}
    let fitted = false;
    if (seen.includes(here) && innerWidth <= 719 && !location.hash) addEventListener('load', () => setTimeout(() => { if (scrollY < 10) W.fitGame(true); }, 60), {once: true});
    gc.addEventListener('pointerup', e => {
      if (fitted || !e.target.closest('.st,.bl,.bl-tray,.mg,.mk,.sd-wrap,.sd-pad,.nn-wrap,.os-wrap,.mt-wrap,.ws-wrap')) return;
      fitted = true; setTimeout(W.fitGame, 150);
      if (e.pointerType !== 'mouse' && !seen.includes(here)) try { localStorage.setItem(FK, JSON.stringify(seen.concat(here).slice(-20))); } catch (er) {}
    });
  }
  // 오늘의 도전: 매일 새 판이 나오는 게임 가운데 오늘의 3개만 보여 줌 (한국 날짜로 돌아가며, 모든 사람이 같은 3개).
  // 3개를 다 끝내면 그날의 도장을 줌. 로그인이 없으므로 도장·연속 기록·칭호는 이 기기(localStorage)에만 남음
  const STK = 'maeiltool.dcStamp', CK = 'maeiltool.code', FXK = 'maeiltool.fxStyle';
  // 이 기기 도장: 받은 날짜 목록 (같은 날은 한 번만이라 날짜 수 = 도장 수. 코드로 되살릴 때 합쳐도 늘지 않음)
  const stRead = () => { try { const v = JSON.parse(localStorage.getItem(STK) || 'null'); if (v && Array.isArray(v.d)) { v.d = [...new Set(v.d.filter(x => /^\d{8}$/.test(x)))].sort(); v.n = v.d.length; return v; } } catch (e) {} return {d: [], n: 0}; };
  const stWrite = st => { st.d = [...new Set(st.d)].sort().slice(-400); st.n = st.d.length; try { localStorage.setItem(STK, JSON.stringify(st)); } catch (e) {} };
  // 칭호: 도장 수, 이름, 랭킹 배지, 열리는 완성 효과 (dailyset.TIERS와 같은 기준)
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  // 배지 그림: assets/badges/*.svg (scripts/make_badges.py로 만듦). 그림을 바꾸면 BV를 올림 (서비스 워커가 주소로 저장해 둠)
  const BV = 1;
  const TITLES = [
    {m: 1, ko: '첫 도장', en: 'First Stamp', k: 't0', rank: false, fx: 'basic'},
    {m: 3, ko: '청동 도전자', en: 'Bronze Seeker', k: 't1', fx: 'petal'},
    {m: 7, ko: '은빛 개근자', en: 'Silver Regular', k: 't2', fx: 'star'},
    {m: 14, ko: '황금 집념가', en: 'Golden Devotee', k: 't3', fx: 'heart'},
    {m: 30, ko: '비취 달인', en: 'Jade Master', k: 't4', fx: 'gem'},
    {m: 100, ko: '백일의 전설', en: 'Hundred-Day Legend', k: 't5', fx: 'gold'}];
  // 희귀 칭호: 시간만으로는 못 얻음. 서버가 확인한 것만 (dailyset.FLAME, server.crown)
  const RARE = {f: {ko: '꺼지지 않는 불꽃', en: 'Undying Flame', k: 'f', fx: 'flame', how: '도장을 14일 동안 하루도 빠짐없이 이어 받기'},
                c: {ko: '그날의 정상', en: 'Peak of the Day', k: 'c', fx: 'peak', how: '3명 이상 겨룬 오늘의 판을 1위로 마치기 (자정에 확정)'}};
  const FX = {basic: ['색종이', 'Confetti'], petal: ['꽃잎', 'Petals'], star: ['별', 'Stars'], heart: ['하트', 'Hearts'], gem: ['보석', 'Gems'], gold: ['금빛', 'Gold'],
              flame: ['불씨', 'Embers'], peak: ['깃발', 'Pennants']};
  const RAREK = 'maeiltool.rare';
  const rareHave = () => { try { return (localStorage.getItem(RAREK) || '').replace(/[^fc]/g, ''); } catch (e) { return ''; } };
  W.rareOf = k => RARE[k] || null;
  // 배지 하나: 그림 + (높은 등급·희귀 칭호는) 가끔 지나가는 빛
  W.bdg = (t, size, label) => {
    const b = document.createElement('span'), src = `/assets/badges/${t.k}.svg?v=${BV}`;
    b.className = 'bdg' + (['t4', 't5', 'f', 'c'].includes(t.k) ? ' shine' : '');
    b.style.setProperty('--m', `url("${src}")`); b.style.width = b.style.height = size + 'px';
    const i = new Image(size, size); i.src = src; i.alt = ''; i.decoding = 'async'; b.append(i);
    if (label) { b.setAttribute('role', 'img'); b.setAttribute('aria-label', label); b.title = label.replace(/^칭호 |^Title: /, ''); } else b.setAttribute('aria-hidden', 'true');
    return b;
  };
  const titleAt = n => [...TITLES].reverse().find(t => n >= t.m);
  W.badge = tier => { const t = TITLES[tier]; return t && tier > 0 ? t : null; };   // 랭킹 배지 단계(1~5) → 칭호
  const fxOpen = (fx, n, rh) => TITLES.some(t => t.fx === fx && n >= t.m) || Object.entries(RARE).some(([k, r]) => r.fx === fx && rh.includes(k));
  W.fxStyle = () => { let v = ''; try { v = localStorage.getItem(FXK) || ''; } catch (e) {} return v && fxOpen(v, stRead().n, rareHave()) ? v : 'basic'; };
  const stStreak = d => { let n = 0, t = dnum(W.kday()); if (!d.includes(dk(t))) t--; while (d.includes(dk(t))) { n++; t--; } return n; };
  const dk = t => new Date(t * 864e5).toISOString().slice(0, 10).replace(/-/g, '');
  const post = (o) => fetch('/api/stamp', {method: 'POST', body: JSON.stringify(o)}).then(r => r.ok ? r.json() : Promise.reject(r.status));
  function unlock(t, rareOne, after) {
    const d = el('dialog', 'ask dc-unl'); d.setAttribute('aria-labelledby', 'dc-unl-h');
    const art = el('div', 'dc-unl-art'); art.append(W.bdg(t, 112));
    const h = el('h2', '', t.ko); h.id = 'dc-unl-h';
    const ok = el('button', 'btn block', '좋아요'); ok.type = 'button';
    d.append(el('p', 'dc-unl-k', rareOne ? '희귀 칭호 획득' : '새 칭호 획득'), art, h,
      el('p', 'dc-unl-r', (t.k !== 't0' ? '랭킹 닉네임 옆에 이 배지가 붙습니다. ' : '') + `게임을 끝냈을 때 ‘${FX[t.fx][0]}’ 효과를 쓸 수 있습니다.`), ok);
    let gone = false;
    const end = () => { if (gone) return; gone = true; d.remove(); if (after) after(); };
    ok.onclick = () => d.close(); d.addEventListener('close', end);
    document.body.append(d); d.showModal(); ok.focus();
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches && W.fxOn && W.fxOn()) {
      art.animate([{transform: 'scale(.4) rotate(-12deg)', opacity: 0}, {transform: 'scale(1.08) rotate(3deg)', opacity: 1, offset: .6}, {transform: 'scale(1) rotate(0)', opacity: 1}], {duration: 650, easing: 'cubic-bezier(.2,.8,.3,1)'});
      setTimeout(() => { try { localStorage.setItem(FXK, t.fx); } catch (e) {} W.confetti && W.confetti(80); }, 350);
    } else try { localStorage.setItem(FXK, t.fx); } catch (e) {}
  }
  const sync = () => { try { if (localStorage.getItem(CK)) post({op: 'sync', d: W.dev(), days: stRead().d.join('')}).catch(() => {}); } catch (e) {} };
  W.dcRefresh = live => W.$$('.dc').forEach(box => {
    const lis = W.$$('li', box), N = lis.length, today = dnum(W.kday());
    const pick = [0, 1, 2].map(i => lis[(today * 3 + i) % N]);
    lis.forEach(li => li.hidden = !pick.includes(li));
    let n = 0;
    pick.forEach(li => {
      const a = li.querySelector('a'), ok = !!W.streakOf(a.dataset.dk).today;
      if (ok) n++;
      a.classList.toggle('done', ok);
      a.setAttribute('aria-label', a.querySelector('b').textContent + (ok ? ' · 오늘 완료' : ''));
    });
    const st = stRead(), kd = W.kday();
    if (n === pick.length && !st.d.includes(kd)) {   // 오늘 처음으로 3개를 다 끝냄 → 도장
      st.d.push(kd); stWrite(st); sync();
      if (live) {
        const k = stStreak(st.d), was = titleAt(st.n - 1), now = titleAt(st.n);
        setTimeout(() => {
          if (now && now !== was) return unlock(now);   // 새 칭호: 획득 화면 (효과도 새 것으로)
          W.toast(`오늘의 도장을 받았습니다 · 모은 도장 ${st.n}개` + (k >= 2 ? ` · ${k}일 연속` : '')); if (W.confetti && W.fxOn && W.fxOn()) W.confetti(90);
        }, 900);
      }
    }
    const got = st.d.includes(kd), streak = stStreak(st.d);
    box.classList.toggle('all', got);
    const msg = box.querySelector('[data-dc-msg]');
    msg.textContent = got ? '오늘의 도장을 받았습니다' : n ? `${3 - n}개만 더 끝내면 도장을 받습니다` : '게임 3개를 끝내면 도장을 받습니다';
    box.querySelector('[data-dc-st]').textContent = `오늘 ${got ? 3 : n}/3` + (st.n ? ` · 모은 도장 ${st.n}개` : '') + (streak >= 2 ? ` · ${streak}일 연속` : '');
    box.querySelector('[data-dc-bar]').style.width = (got ? 100 : n / 3 * 100) + '%';
    box.querySelector('[data-dc-share]').hidden = !got;
    // 게임 모음·홈의 게임 칸에도 오늘 끝낸 것을 표시
    lis.forEach(li => {
      const a = li.querySelector('a'), ok = !!W.streakOf(a.dataset.dk).today;
      W.$$(`.tile[href="${a.pathname}"]`).forEach(t => {
        const m = t.querySelector('.t-did');
        if (ok && !m) t.append(el('span', 't-did', '✓ 오늘 완료')); else if (!ok && m) m.remove();
      });
    });
    const go = box.querySelector('[data-dc-go]'), nxt = pick.find(li => !li.querySelector('a').classList.contains('done'));   // 무엇부터 할지 고르지 않게 다음 판 하나만
    if (go) { go.hidden = !nxt; if (nxt) { const a = nxt.querySelector('a'); go.href = a.getAttribute('href'); go.textContent = `${a.querySelector('b').textContent} ${n ? '이어서 하기' : '시작하기'}`; } }
    const more = box.querySelector('[data-dc-open]');
    if (more) { const t = titleAt(st.n), nx = TITLES.find(x => x.m > st.n);
      more.replaceChildren(...(t ? [W.bdg(t, 22), el('span', '', `${t.ko} · 칭호 보기`)] : [el('span', '', '칭호와 보상 보기')]),
        ...(nx && st.n ? [el('small', '', `다음 ‘${nx.ko}’까지 도장 ${nx.m - st.n}개`)] : [])); }
    box.hidden = false;
  });
  W.dcRefresh(false);
  W.$$('[data-dc-share]').forEach(b => b.addEventListener('click', () => {
    const n = Math.round(dnum(W.kday()) - dnum('20261204')) + 1;
    W.share('오늘의 도전 3개를 모두 끝냈습니다' + (document.querySelector('.page.gp') ? '' : `\n매일툴 오늘의 도전 #${n} 🟩🟩🟩`));
  }));
  // 게임을 하고 뒤로 돌아오거나 자정을 넘기고 돌아온 화면도 지금 상태로
  addEventListener('pageshow', e => { if (e.persisted) W.dcRefresh(false); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) W.dcRefresh(false); });
  // 오늘의 판을 끝낸 결과 상자 아래에 '오늘의 도전'에서 아직 안 한 다음 게임을 한 줄로 이어 줌 (다 끝냈으면 넣지 않음)
  W.dcNext = () => {
    const box = document.querySelector('.dc'), res = document.querySelector('.page.gp .result:not([hidden])');
    if (!res) return;
    res.querySelectorAll('.dc-next, .dc-wait').forEach(x => x.remove());
    const picks = box ? W.$$('li:not([hidden]) a', box) : [], left = picks.filter(a => !a.classList.contains('done') && a.getAttribute('aria-current') !== 'page');
    if (!left.length) {   // 오늘 할 것을 다 끝냈으면(영어 페이지는 도전 상자가 없음) 새 판이 나오기까지 남은 시간을 알려 줌
      const ms = 864e5 - (Date.now() + 9 * 3600e3) % 864e5, h = Math.floor(ms / 36e5), m = Math.max(1, Math.floor(ms % 36e5 / 6e4));
      const t = W.L(h ? `${h}시간 ${m}분` : `${m}분`, h ? `${h}h ${m}m` : `${m}m`);
      res.append(el('p', 'dc-wait', box && picks.length ? W.L(`오늘의 도전을 모두 끝냈습니다. 새 판은 ${t} 뒤 자정에 나옵니다.`, `All done for today. New boards in ${t}.`)
        : W.L(`새 판은 ${t} 뒤 자정에 나옵니다.`, `A new daily board arrives in ${t} (midnight Korea time).`)));
      return;
    }
    const a = left[0], done = picks.filter(x => x.classList.contains('done')).length, go = el('a', 'dc-next'), ic = a.querySelector('.ic');
    go.href = a.getAttribute('href');
    if (ic) go.append(ic.cloneNode(true));
    go.append(el('span', '', `오늘의 도전 ${done}/3 · 다음은 ${a.querySelector('b').textContent}`), el('i', '', '→'));
    res.append(go);
  };

  // 결과가 나오면 그 아래에 아직 오늘 안 한 다른 게임 3개를 이어 줌 (모든 게임 공통, 한국어 쪽만)
  W.$$('.page.gp .result').forEach(res => new MutationObserver(() => {
    let nav = document.querySelector('.g-more'); if (nav) nav.remove();
    if (res.hidden) return;
    const as = W.$$('.dc li a'), me = as.findIndex(a => a.getAttribute('aria-current') === 'page');
    const next = as.slice(me + 1).concat(as.slice(0, me + 1)).filter(a => a.getAttribute('aria-current') !== 'page' && !a.classList.contains('done') && !W.streakOf(a.dataset.dk).today && a.closest('li').hidden).slice(0, 3);
    if (!next.length) return;
    nav = el('nav', 'g-more'); nav.setAttribute('aria-label', '다른 게임'); nav.append(el('b', '', '다른 게임도 해 보세요'));
    const row = el('div'); nav.append(row);
    next.forEach(a => { const c = el('a'); c.href = a.getAttribute('href'); c.append(a.querySelector('.ic').cloneNode(true), el('span', '', a.querySelector('b').textContent)); row.append(c); });
    const btns = res.nextElementSibling && res.parentElement.querySelector('.mk-end'); (btns || res).after(nav);
  }).observe(res, {attributes: true, attributeFilter: ['hidden']}));
  // 한 판 더: 결과를 보느라 내려온 화면을 판으로 되돌림
  document.addEventListener('click', e => { if (e.target.closest('#mk-again,#nn-again,#ws-again,#os-again,#mt-again,#sd-again')) setTimeout(W.fitGame, 250); });

  // ---- 칭호와 보상, 이어받기 코드 (한 창에서) ----
  const weekRow = st => {   // 최근 7일 도장 (칭호표 안에만)
    const today = dnum(W.kday()), row = el('div', 'dc-stamps');
    row.replaceChildren(...[6, 5, 4, 3, 2, 1, 0].map(b => {
      const d = dk(today - b), on = st.d.includes(d), e = el('span', 'dc-d' + (on ? ' on' : '') + (b ? '' : ' now'), on ? '✓' : String(+d.slice(6)));
      e.title = `${+d.slice(4, 6)}월 ${+d.slice(6)}일` + (on ? ' 도장' : '');
      return e;
    }));
    row.setAttribute('role', 'img');
    row.setAttribute('aria-label', `최근 7일 중 도장 ${[6, 5, 4, 3, 2, 1, 0].filter(b => st.d.includes(dk(today - b))).length}개`);
    return row;
  };
  async function openStamps() {
    const st = stRead(), cur = titleAt(st.n), d = el('dialog', 'ask dc-dlg');
    d.setAttribute('aria-labelledby', 'dc-dlg-h');
    const h = el('h2', '', '내 도장과 칭호'); h.id = 'dc-dlg-h';
    const nx = TITLES.find(x => x.m > st.n), prevM = cur ? cur.m : 0;
    // 미리 보기: 고른 칭호의 실제 배지(크게)와 랭킹에 붙은 모습. 처음에는 지금 칭호(없으면 다음 칭호)
    const pv = el('div', 'dc-pv'); pv.setAttribute('aria-live', 'polite');
    const prog = el('div', 'dc-prog');
    if (nx) {
      const bar = el('div', 'dc-bar'), fill = el('i'); fill.style.width = Math.round((st.n - prevM) / (nx.m - prevM) * 100) + '%'; bar.append(fill);
      bar.setAttribute('role', 'progressbar'); bar.setAttribute('aria-valuemin', prevM); bar.setAttribute('aria-valuemax', nx.m); bar.setAttribute('aria-valuenow', st.n);
      bar.setAttribute('aria-label', '다음 칭호까지');
      prog.append(el('small', '', `모은 도장 ${st.n}개 · 다음 ‘${nx.ko}’까지 ${nx.m - st.n}개`), bar);
    } else prog.append(el('small', '', `모은 도장 ${st.n}개 · 모든 등급 칭호를 모았습니다`));
    let rh = rareHave(), sel = null;
    const isGot = t => RARE[t.k] ? rh.includes(t.k) : st.n >= t.m;
    const showPv = t => {
      sel = t;
      const got = isGot(t), mine = t === cur && !RARE[t.k];
      const art = el('div', 'dc-pv-art'); art.append(W.bdg(t, 96));
      const tx = el('div', 'dc-pv-t');
      tx.append(el('small', got ? 'ok' : '', mine ? '지금 칭호' : got ? '받은 칭호' : RARE[t.k] ? '희귀 칭호 · 아직 못 얻음' : `미리 보기 · 도장 ${t.m - st.n}개 남음`),
        el('b', '', t.ko), el('span', '', RARE[t.k] ? t.how : `오늘의 도전 도장 ${t.m}개`));
      const row = el('div', 'dc-pv-row');   // 랭킹 줄에 이렇게 붙음
      const nm = el('span'); nm.textContent = W.nick() || '내 닉네임';
      if (t.k !== 't0') { const em = el('em', 'rk-b'); em.append(W.bdg(t, 18)); nm.append(em); }
      row.append(el('i', '', '1'), nm, el('b', '', '1,240'));
      const cap = el('p', 'dc-pv-cap', t.k === 't0' ? '첫 도장은 랭킹 배지가 없습니다. 도장 3개부터 닉네임 옆에 붙습니다.' : '랭킹에서는 닉네임 옆에 이렇게 붙습니다');
      pv.replaceChildren(el('div', 'dc-pv-top'), row, cap);
      pv.firstChild.append(art, tx);
      list.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === t.k));
      rlist.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === t.k));
    };
    const item = (t, sub) => {   // 사다리 한 칸: 눌러서 미리 보기
      const got = isGot(t), li = el('li', got ? 'got' : ''), btn = el('button', 'dc-it'); btn.type = 'button'; btn.dataset.k = t.k;
      const b = W.bdg(t, 44); if (!got) b.classList.add('lock');
      const tx = el('div', 'dc-tx'); tx.append(el('b', '', t.ko), el('small', '', sub(got)), el('em', '', (t.k !== 't0' ? '랭킹 배지 · ' : '') + `완성 효과 ‘${FX[t.fx][0]}’`));
      btn.append(b, tx); btn.onclick = () => { showPv(t); if (pv.getBoundingClientRect().top < 0) pv.scrollIntoView({block: 'nearest', behavior: 'smooth'}); };
      li.append(btn); return li;
    };
    const wk = el('div', 'dc-week'); wk.append(el('small', '', '최근 7일'), weekRow(st));
    const lead = el('p', 'dc-dlg-lead', '오늘의 도전 3개를 다 끝낸 날마다 도장 1개를 받습니다. 칭호를 누르면 실제 배지와 랭킹에 붙은 모습을 볼 수 있습니다.');
    const list = el('ol', 'dc-titles');
    TITLES.forEach(t => list.append(item(t, got => got ? `도장 ${t.m}개 · 받음` : `도장 ${t.m}개 · ${t.m - st.n}개 남음`)));
    const rh3 = el('h3', '', '희귀 칭호');
    const rnote = el('p', 'hint', '도장 수만으로는 얻을 수 없는 칭호입니다. 랭킹 기록으로 서버가 확인한 것만 붙습니다.');
    const rlist = el('ol', 'dc-titles dc-rare');
    const drawRare = have => { rh = have; rlist.replaceChildren(...Object.values(RARE).map(r => item(r, got => got ? '받음' : r.how))); if (sel) showPv(sel); };
    drawRare(rh);
    showPv(cur || TITLES[0]);
    const lad = el('div', 'dc-lad'); lad.append(pv, prog, wk, lead, list, rh3, rnote, rlist);
    // 완성 효과 고르기 (열린 것만)
    const fxh = el('h3', '', '게임을 끝냈을 때 효과');
    const fxBox = el('div', 'seg dc-fx'); fxBox.setAttribute('role', 'group'); fxBox.setAttribute('aria-label', '완성 효과');
    const drawFx = () => { const curFx = W.fxStyle(), rh = rareHave();
      fxBox.replaceChildren(...[...TITLES, ...Object.values(RARE)].map(t => {
        const b = el('button', '', FX[t.fx][0]); b.type = 'button';
        const open = t.fx === 'basic' || fxOpen(t.fx, st.n, rh);
        if (!open) { b.disabled = true; b.title = `‘${t.ko}’ 칭호에서 열립니다`; b.hidden = !!RARE[t.k]; }   // 못 얻은 희귀 효과는 이름도 숨김
        b.setAttribute('aria-pressed', t.fx === curFx);
        b.onclick = () => { try { localStorage.setItem(FXK, t.fx); } catch (e) {} fxBox.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); W.confetti(50); };
        return b; })); };
    drawFx();
    const fxNote = el('p', 'hint', '효과는 보기만 바뀌고 점수와 랭킹에는 영향이 없습니다. 칭호가 오르면 새 효과가 열립니다.');
    // 랭킹 배지 (서버가 센 도장)
    const rb = el('p', 'dc-dlg-rb', '랭킹 배지를 확인하는 중입니다');
    // 이어받기 코드: 코드 + 비밀번호 4자리가 둘 다 있어야 되살림. 코드는 눌러야 보임 (어깨 너머·화면 캡처로 새지 않게)
    const ch = el('h3', '', '이어받기 코드');
    const cp = el('p', 'hint', '도장과 칭호는 이 브라우저에만 저장되어, 방문 기록을 지우거나 기기를 바꾸면 사라질 수 있습니다. 코드와 비밀번호 4자리를 적어 두면 다른 기기에서 되살릴 수 있습니다. 이름이나 연락처는 받지 않습니다.');
    const warn = el('p', 'dc-warn', '코드와 비밀번호를 아는 사람은 누구나 이 기록을 가져갈 수 있습니다. 다른 사람에게 알려 주거나 화면을 캡처해 올리지 마세요.');
    const codeBox = el('div', 'dc-codebox');
    const pinField = (label, id) => { const w = el('div', 'dc-pin'), lb = el('label', '', label), i = el('input', 'plain'); i.id = id; lb.htmlFor = id;
      Object.assign(i, {type: 'password', inputMode: 'numeric', maxLength: 4, autocomplete: 'off', placeholder: '숫자 4자리'}); i.pattern = '[0-9]*';
      i.addEventListener('input', () => { i.value = i.value.replace(/\D/g, '').slice(0, 4); }); w.append(lb, i); return [w, i]; };
    const pinOk = i => { if (/^\d{4}$/.test(i.value)) return i.value; i.focus(); W.toast('비밀번호는 숫자 4자리로 정해 주세요'); return null; };
    const copy = async c => { try { await navigator.clipboard.writeText(c); W.toast('코드를 복사했습니다. 비밀번호와 함께 안전한 곳에 적어 두세요'); } catch (e) { W.toast('복사하지 못했습니다. 코드를 직접 적어 두세요'); } };
    const drawCode = (c, mode) => {
      if (c && mode !== 'rotate') {   // 코드가 있음: 가려 둔 코드, 보기·복사, 새 코드로 바꾸기
        let shown = false;
        const v = el('b', 'dc-code-v'), eye = el('button', 'btn ghost', '보기'), cpb = el('button', 'btn ghost', '복사'), rot = el('button', 'dc-link', '새 코드로 바꾸기');
        eye.type = cpb.type = rot.type = 'button';
        const paint = () => { v.textContent = shown ? c.replace(/(....)(....)/, '$1-$2') : '••••-••••'; eye.textContent = shown ? '숨기기' : '보기'; eye.setAttribute('aria-pressed', shown); };
        eye.onclick = () => { shown = !shown; paint(); }; cpb.onclick = () => copy(c); rot.onclick = () => drawCode(c, 'rotate');
        paint();
        const row = el('div', 'dc-code'); row.append(v, eye, cpb);
        codeBox.replaceChildren(row, el('p', 'hint', '비밀번호를 잊었거나 코드가 남에게 알려졌다면 새 코드로 바꾸세요. 예전 코드는 바로 못 쓰게 됩니다.'), rot);
        return;
      }
      const [pw, pi] = pinField(mode === 'rotate' ? '새 비밀번호 4자리' : '비밀번호 4자리 정하기', 'dc-pin-new');
      const go = el('button', 'btn', mode === 'rotate' ? '새 코드로 바꾸기' : '내 코드 받기'); go.type = 'button';
      const kids = [pw, go];
      if (mode === 'rotate') { const back = el('button', 'dc-link', '그만두기'); back.type = 'button'; back.onclick = () => drawCode(c); kids.push(back); }
      codeBox.replaceChildren(...kids);
      go.onclick = async () => {
        const pin = pinOk(pi); if (!pin) return;
        go.disabled = true;
        try {
          const r = await post({op: mode === 'rotate' ? 'rotate' : 'code', d: W.dev(), days: stRead().d.join(''), pin});
          if (!r.code) throw 0;
          localStorage.setItem(CK, r.code); drawCode(r.code);
          codeBox.querySelector('.dc-code .btn').click();   // 막 받은 코드는 한 번 보여 줌
          W.toast(mode === 'rotate' ? '새 코드로 바꿨습니다. 예전 코드는 이제 쓸 수 없습니다' : '코드를 받았습니다. 코드와 비밀번호를 함께 적어 두세요');
        } catch (e) { W.toast(e === 429 ? '시도가 너무 많습니다. 한 시간 뒤 다시 해 주세요' : '코드를 만들지 못했습니다. 잠시 뒤 다시 눌러 주세요'); }
        finally { go.disabled = false; }
      };
    };
    let myCode = ''; try { myCode = localStorage.getItem(CK) || ''; } catch (e) {}
    drawCode(myCode);
    // 다른 기기에서 받은 코드로 되살리기
    const inRow = el('div', 'dc-code-in'), inp = el('input', 'plain'), useB = el('button', 'btn ghost', '되살리기'); useB.type = 'button';
    inp.placeholder = '코드 8자리'; inp.maxLength = 12; inp.autocomplete = 'off'; inp.setAttribute('aria-label', '이어받기 코드'); inp.spellcheck = false; inp.autocapitalize = 'characters';
    const [rpw, rpi] = pinField('비밀번호', 'dc-pin-use');
    inRow.append(inp, rpw, useB);
    const close = el('button', 'btn ghost block', '닫기'); close.type = 'button';
    d.append(h, lad, fxh, fxBox, fxNote, rb, ch, cp, warn, codeBox, el('p', 'dc-dlg-or', '다른 기기에서 받은 코드가 있나요?'), inRow, close);
    useB.onclick = async () => {
      const c = inp.value.replace(/[\s-]/g, '').toUpperCase();
      if (!/^[2-9A-HJKMNP-Z]{8}$/.test(c)) { inp.focus(); return W.toast('코드 8자리를 확인해 주세요 (0, O, 1, I, L은 쓰지 않습니다)'); }
      const pin = /^\d{4}$/.test(rpi.value) ? rpi.value : null;
      if (!pin) { rpi.focus(); return W.toast('코드를 받을 때 정한 비밀번호 4자리를 넣어 주세요'); }
      useB.disabled = true;
      try {
        const r = await post({op: 'restore', code: c, pin});
        const mine = stRead(); mine.d = mine.d.concat((r.days || '').match(/\d{8}/g) || []); stWrite(mine);
        localStorage.setItem('maeiltool.dev', r.d); localStorage.setItem(CK, c);
        if (r.name && !W.nick()) localStorage.setItem('maeiltool.name', r.name);
        sync(); W.dcRefresh(false); d.close(); d.remove();
        W.toast(`기록을 되살렸습니다 · 도장 ${stRead().n}개`);
      } catch (e) {
        rpi.value = '';
        W.toast(e === 429 ? '시도가 너무 많습니다. 한 시간 뒤 다시 해 주세요'
          : e === 423 ? '비밀번호를 여러 번 틀려 이 코드는 하루 동안 잠겼습니다'
          : '코드나 비밀번호가 맞지 않습니다. 한 코드에 5번 틀리면 하루 동안 잠깁니다');
      }
      finally { useB.disabled = false; }
    };
    close.onclick = () => { d.close(); d.remove(); };
    d.addEventListener('close', () => d.remove());
    document.body.append(d); d.showModal(); h.tabIndex = -1; h.focus(); d.scrollTop = 0;
    try {
      const r = await post({op: 'get', d: W.dev()}), b = W.badge(r.tier);
      rb.replaceChildren(...(r.n ? [el('span', '', `랭킹에서 센 도장 ${r.n}개`), ...(b ? [el('span', '', ' · 내 닉네임 옆 배지 '), W.bdg(b, 20, b.ko)] : [el('span', '', ' · 도장 3개부터 닉네임 옆에 배지가 붙습니다')])]
        : [el('span', '', '랭킹 배지는 닉네임을 정하고 오늘의 도전 3개를 모두 랭킹에 올린 날만 셉니다.')]));
      const had = rareHave(), now = String(r.rare || '').replace(/[^fc]/g, ''), fresh = [...now].find(k => !had.includes(k));
      try { localStorage.setItem(RAREK, fresh ? had + fresh : now); } catch (e) {}   // 새로 얻은 희귀 칭호는 하나씩 획득 화면을 보여 줌
      drawRare(now); drawFx();
      if (fresh) { d.close(); d.remove(); unlock(RARE[fresh], true, openStamps); }   // 희귀 칭호를 처음 확인한 순간: 획득 화면, 확인하면 칭호표로 (다른 희귀 칭호가 있으면 이어서)
      if (r.code && !localStorage.getItem(CK)) { localStorage.setItem(CK, r.code); drawCode(r.code); }
      sync();   // 코드가 있으면 이 기기 도장 날짜를 서버에 맞춰 둠
    } catch (e) { rb.textContent = '랭킹 배지는 닉네임을 정하고 오늘의 도전 3개를 모두 랭킹에 올린 날만 셉니다.'; }
  }
  document.addEventListener('click', e => { const b = e.target.closest('[data-dc-open]'); if (b) openStamps(); });
})();
