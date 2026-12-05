// 타자 연습: 한글 타수(두벌식 자모 기준)와 영문 WPM, 정확도. 짧은 글(한 문장)과 긴 글(여러 줄) 모드
(function(){
  const {$, seg, L} = T;
  const KO = ['가는 말이 고와야 오는 말이 곱다.', '낮말은 새가 듣고 밤말은 쥐가 듣는다.', '천 리 길도 한 걸음부터.', '티끌 모아 태산.',
    '백지장도 맞들면 낫다.', '세 살 버릇 여든까지 간다.', '원숭이도 나무에서 떨어질 때가 있다.', '고생 끝에 낙이 온다.',
    '소 잃고 외양간 고친다.', '말 한마디로 천 냥 빚을 갚는다.', '돌다리도 두들겨 보고 건너라.', '하늘이 무너져도 솟아날 구멍이 있다.',
    '호랑이도 제 말 하면 온다.', '빈 수레가 요란하다.', '벼는 익을수록 고개를 숙인다.', '우물을 파도 한 우물을 파라.',
    '아니 땐 굴뚝에 연기 날까.', '등잔 밑이 어둡다.', '구슬이 서 말이라도 꿰어야 보배다.', '뛰는 놈 위에 나는 놈 있다.',
    '배보다 배꼽이 더 크다.', '공든 탑이 무너지랴.', '작은 고추가 더 맵다.', '될성부른 나무는 떡잎부터 알아본다.',
    '오늘 할 일을 내일로 미루지 말자.', '아침에 마시는 물 한 잔이 하루를 바꿉니다.', '퇴근길 지하철에서 창밖을 보니 노을이 예뻤다.',
    '주말에는 늦잠을 자고 동네 빵집에 들렀다.', '라면은 물이 끓은 뒤에 면을 넣어야 맛있다.', '비가 오는 날에는 따뜻한 국물이 생각난다.',
    '작은 습관이 모여 큰 변화를 만듭니다.', '천천히 정확하게 치다 보면 속도는 저절로 붙습니다.', '오랜만에 친구에게 안부 문자를 보냈다.',
    '편의점에서 산 삼각김밥으로 점심을 해결했다.', '창문을 열어 두니 시원한 바람이 들어온다.'];
  const EN = ['The quick brown fox jumps over the lazy dog.', 'Pack my box with five dozen liquor jugs.', 'Sphinx of black quartz, judge my vow.',
    'Small habits add up to big changes over time.', 'Coffee tastes better when the morning is quiet.', 'Keep your eyes on the screen, not on the keys.',
    'A short walk after lunch helps me focus again.', 'The train was late, so I read a few pages of my book.', 'Practice a little every day instead of a lot once.',
    'She saved the file and closed the laptop for the night.', 'Accuracy first, speed will follow on its own.', 'We ordered pizza and watched an old movie.',
    'The rain stopped just before the concert began.', 'Write the plan down before you start the work.', 'My phone battery always dies at the worst time.',
    'He forgot the umbrella again on a rainy Monday.', 'Fresh bread from the corner bakery smells amazing.', 'Typing without looking feels slow at first.',
    'The cat slept in a sunny spot all afternoon.', 'Every expert was once a beginner who kept going.'];
  // 긴 글: 매일툴이 직접 쓴 글. 한 줄씩 치고, 줄 끝에서 다음 줄로 넘어감
  const KO_LONG = [
    ['봄이 오면 동네 하천을 따라 벚꽃이 핀다.', '퇴근길에 일부러 한 정거장 먼저 내려서', '꽃잎이 날리는 길을 천천히 걸어 본다.', '바쁜 하루였어도 그 십 분 동안은', '마음이 조금 느긋해지는 것을 느낀다.', '내일도 이 길로 걸어가야겠다고 생각했다.'],
    ['처음 자취를 시작했을 때는 요리가 막막했다.', '계란 프라이 하나에도 기름이 사방으로 튀었고', '밥은 늘 질거나 설익었다.', '그래도 매일 한 가지씩 해 보다 보니', '이제는 된장찌개 정도는 눈대중으로 끓인다.', '서툰 것도 반복하면 결국 손에 익는다.'],
    ['회의 시간을 줄이려면 목적부터 정해야 한다.', '무엇을 결정할 자리인지 미리 알리고', '필요한 자료는 하루 전에 나눠 두면 좋다.', '회의가 끝나면 누가 무엇을 언제까지 할지', '한 줄로 정리해서 모두에게 보낸다.', '이것만 지켜도 다음 회의가 훨씬 짧아진다.'],
    ['주말 아침에는 휴대폰을 잠시 내려놓는다.', '창문을 열고 물을 한 잔 마신 뒤', '읽다 만 책을 몇 쪽이라도 펼쳐 본다.', '알림 없이 보내는 한 시간이 생각보다 길어서', '머릿속이 정리되는 기분이 든다.', '작은 쉼이 한 주를 버티는 힘이 된다.'],
    ['여행 가방은 전날 밤에 미리 싸 두는 편이다.', '갈아입을 옷과 세면도구를 먼저 넣고', '충전기와 상비약은 작은 주머니에 따로 담는다.', '여권이나 신분증은 마지막에 한 번 더 확인한다.', '이렇게 해 두면 아침에 허둥대지 않고', '가벼운 마음으로 집을 나설 수 있다.'],
    ['운동을 꾸준히 하는 비결은 거창하지 않다.', '처음부터 한 시간을 하려고 하면 금방 지친다.', '하루 십 분이라도 정해 둔 시간에 몸을 움직이고', '그날 한 것을 달력에 작게 표시해 둔다.', '빈칸 없이 이어지는 표시를 보면', '내일도 쉬지 말아야겠다는 마음이 생긴다.']];
  const EN_LONG = [
    ['Every morning I make a cup of tea before I open my laptop.', 'It takes about five minutes, and I use that time to think', 'about the one thing I want to finish before lunch.', 'Some days I get it done, and some days I do not,', 'but starting with a clear goal always helps me focus.'],
    ['Our team moved to a new office on the fourth floor last month.', 'The windows are bigger, and the afternoon light is lovely.', 'We still get lost looking for the meeting rooms,', 'and the coffee machine takes a while to warm up,', 'but most of us agree that the change was worth it.'],
    ['Learning to cook is mostly about making the same dish again.', 'The first try is rarely good, and that is perfectly fine.', 'You notice what went wrong and adjust a little each time.', 'After a few weeks, you stop checking the recipe at all,', 'and the kitchen starts to feel like a place to relax.'],
    ['When I travel, I like to walk around a city without a plan.', 'I pick a direction, follow the small streets, and stop', 'whenever something looks interesting, like a bakery or a park.', 'Getting a little lost is part of the fun for me,', 'and the best memories usually come from those surprises.'],
    ['A good email is short, clear, and easy to answer.', 'Put the main question in the first line so it is not missed.', 'Add only the details the reader needs to decide,', 'and say when you need a reply if there is a deadline.', 'People will thank you for saving them time.']];
  const src = $('#src'), inp = $('#ty'), out = $('#out'), nextEl = $('#src-next');
  let prevLen = 0, enterLater = false, text = '', composing = false, session = [], last = -1, lastLong = -1, best = {}, bulk = false;
  // 시간: 첫 자판을 누른 순간(t0)부터 마지막 자판을 누른 순간(tLast)까지. 타수 = (자판 수 - 1) ÷ 그 사이 시간
  let t0 = 0, tLast = 0;
  // 긴 글 진행 상황
  let passage = null, lineNo = 0, acc = {keys: 0, ok: 0, chars: 0};
  try { best = JSON.parse(localStorage.getItem('maeiltool.typing')) || {}; } catch (e) {}
  const lang = seg($('#tlang'), () => { session = []; start(); });
  const mode = seg($('#tmode'), () => { session = []; out.hidden = true; $('#share').hidden = true; start(); inp.focus({preventScroll: true}); });
  const isKo = () => lang.get() === 'ko', isLong = () => mode.get() === 'long';
  const recKey = () => lang.get() + (isLong() ? '-long' : '');
  // 친구 도전장: 친구 링크로 오면 친구 타수를 먼저 보여 주고, 같은 언어·길이로 맞춤 (정확도 90% 이상 친 판만 서명)
  const ch = T.challenge({kind: () => 'typing-' + recKey(), fmt: v => v + unit(), box: $('#vs'),
    banner: (v, k) => { const ko = k.startsWith('typing-ko'), lg = k.endsWith('-long'); return L(`친구가 ${ko ? '한글' : '영문'} ${lg ? '긴 글' : '짧은 글'}에서 ${v}${ko ? '타' : ' WPM'} 기록을 냈습니다. 이겨 보세요!`, `Your friend typed ${v}${ko ? ' CPM' : ' WPM'} (${ko ? 'Korean' : 'English'}, ${lg ? 'passage' : 'short'}). Can you beat it?`); },
    onRival: (v, k) => { const m = k.match(/^typing-(ko|en)(-long)?$/); if (!m || t0) return; lang.set(m[1]); mode.set(m[2] ? 'long' : 'short'); session = []; start(); }});
  // 두벌식 기준 자판 횟수: 겹모음(ㅘ 등)·겹받침(ㄳ 등)은 2번, 쌍자음은 Shift와 함께 1번
  const V2 = new Set([9, 10, 11, 14, 15, 16, 19]), J2 = new Set([3, 5, 6, 9, 10, 11, 12, 13, 14, 15, 18]);
  const keys = s => { let n = 0; for (const ch of s) { const c = ch.charCodeAt(0) - 0xAC00; if (c >= 0 && c < 11172) { const v = Math.floor(c % 588 / 28), j = c % 28; n += 1 + (V2.has(v) ? 2 : 1) + (j ? (J2.has(j) ? 2 : 1) : 0); } else n++; } return n; };
  // 한글은 자판 수, 영문은 5글자 = 1단어. 자판 n번 사이의 간격은 n-1개라 첫 자판은 빼고 셈
  const rate = (k, chars, ms) => { if (ms < 1000 || k < 3) return 0; return Math.round((isKo() ? k - 1 : (chars - 1) / 5) / (ms / 60000)); };
  const unit = () => isKo() ? L('타', ' CPM') : ' WPM';
  function correctPart(v) { let s = ''; for (let i = 0; i < v.length && i < text.length; i++) if (v[i] === text[i]) s += text[i]; return s; }

  function start() {
    composing = false; t0 = tLast = 0; bulk = false;
    if (isLong()) {
      const list = isKo() ? KO_LONG : EN_LONG;
      let i; do { i = Math.floor(Math.random() * list.length); } while (i === lastLong && list.length > 1);
      lastLong = i; passage = list[i]; lineNo = 0; acc = {keys: 0, ok: 0, chars: 0};
      setLine(passage[0]);
    } else {
      passage = null;
      const list = isKo() ? KO : EN;
      let i; do { i = Math.floor(Math.random() * list.length); } while (i === last && list.length > 1);
      last = i; setLine(list[i]);
    }
    $('#skip').textContent = isLong() ? L('다른 글', 'New passage') : L('다른 문장', 'New sentence');
    $('#s-cnt-l').textContent = isLong() ? L('진행', 'Progress') : L('완료 문장', 'Sentences');
    inp.placeholder = isKo() ? L('여기에 따라 치세요', 'Type here') : 'Type here';
    inp.lang = isKo() ? 'ko' : 'en';
    $('#s-unit').textContent = isKo() ? L('타수 (타/분)', 'Keys/min') : L('속도 (WPM)', 'WPM');
    showBest();
  }
  function setLine(s) {
    text = s; inp.value = ''; composing = false; prevLen = 0;
    inp.maxLength = text.length + 2;
    const nx = passage && passage[lineNo + 1];
    nextEl.hidden = !nx; nextEl.textContent = nx || '';
    paint(); stats();
  }
  function paint() {
    const v = inp.value, frag = document.createDocumentFragment();
    for (let i = 0; i < text.length; i++) {
      const sp = document.createElement('span'); sp.textContent = text[i];
      if (i < v.length) sp.className = composing && i === v.length - 1 ? 'cur' : v[i] === text[i] ? 'ok' : 'bad';
      else if (i === v.length) sp.className = 'next';
      frag.append(sp);
    }
    src.replaceChildren(frag);
  }
  function stats() {
    const v = inp.value, done = composing ? v.slice(0, -1) : v, ok = correctPart(done);
    const k = acc.keys + keys(ok), chars = acc.ok + ok.length, typed = acc.chars + done.length;
    $('#s-speed').textContent = t0 ? rate(k, chars, performance.now() - t0) : 0;
    $('#s-acc').textContent = typed ? Math.round(chars / typed * 100) + '%' : '-';
    $('#s-cnt').textContent = isLong() ? `${lineNo + (done.length >= text.length ? 1 : 0)}/${passage.length}` : session.length;
  }
  // 한 줄(또는 한 문장)을 끝냄
  function lineDone() {
    const v = inp.value.slice(0, text.length), ok = correctPart(v);
    acc.keys += keys(ok); acc.ok += ok.length; acc.chars += text.length;
    if (isLong() && lineNo < passage.length - 1) {
      lineNo++; setLine(passage[lineNo]);
      $('#s-cnt').textContent = `${lineNo}/${passage.length}`;
      return;
    }
    finish();
  }
  function finish() {
    const ms = (tLast || performance.now()) - (t0 || performance.now());
    const sp = rate(acc.keys, acc.ok, ms), ac = Math.round(acc.ok / acc.chars * 100);
    const k = recKey(), fair = !bulk && ac >= 90 && sp > 0;
    session.push({sp, acc: ac});
    const isBest = fair && sp > (best[k] || 0);   // 정확도 90% 이상, 자동 완성 없이 친 판만 최고 기록으로 인정
    if (isBest) { best[k] = sp; try { localStorage.setItem('maeiltool.typing', JSON.stringify(best)); } catch (e) {} }
    out.hidden = false;
    $('#k').textContent = isLong() ? L(`긴 글 ${passage.length}줄`, `Passage, ${passage.length} lines`) : L('방금 문장', 'Last sentence');
    $('#big').textContent = sp + unit();
    $('#sub').textContent = L(`정확도 ${ac}% · ${(ms / 1000).toFixed(1)}초`, `Accuracy ${ac}% · ${(ms / 1000).toFixed(1)}s`)
      + (isBest ? L(' · 새 최고 기록!', ' · New best!') : '')
      + (bulk ? L(' · 자동 완성으로 들어간 글자가 있어 기록에서 뺐습니다', ' · Autocomplete was used, so this was not saved as a best') : '');
    const rows = [];
    if (!isLong()) {
      const avg = Math.round(session.reduce((a, b) => a + b.sp, 0) / session.length);
      const avgAcc = Math.round(session.reduce((a, b) => a + b.acc, 0) / session.length);
      rows.push([L(`평균 (${session.length}문장)`, `Average (${session.length})`), avg + unit()], [L('평균 정확도', 'Average accuracy'), avgAcc + '%']);
    }
    rows.push([isLong() ? L('긴 글 최고 기록', 'Best (passage)') : L('최고 기록', 'Best'), (best[k] || 0) + unit()]);
    $('#lines').replaceChildren(...rows.map(([a, b]) => { const d = document.createElement('div'); d.className = 'line'; d.append(Object.assign(document.createElement('span'), {textContent: a}), Object.assign(document.createElement('b'), {textContent: b})); return d; }));
    if (fair) ch.sign(sp);
    { const vs = ch.vs(sp); if (vs) $('#sub').textContent += ' · ' + vs; }
    $('#share').hidden = false;
    $('#share').dataset.msg = isKo() ? L(`한글 타자 ${isLong() ? '긴 글 ' : ''}${sp}타, 정확도 ${ac}% 나왔어요!`, `Korean typing: ${sp} keys/min`) : `Typing test${isLong() ? ' (passage)' : ''}: ${sp} WPM, ${ac}% accuracy!`;
    if (isLong()) out.scrollIntoView({block: 'nearest', behavior: 'smooth'});
    acc = {keys: 0, ok: 0, chars: 0};
    start();
  }
  function showBest() {
    const s = best[lang.get()], l = best[lang.get() + '-long'], u = unit(), parts = [];
    if (s) parts.push(L(`짧은 글 ${s}${u}`, `sentence ${s}${u}`));
    if (l) parts.push(L(`긴 글 ${l}${u}`, `passage ${l}${u}`));
    $('#best').textContent = parts.length ? L('이 기기 최고 기록: ', 'Best on this device: ') + parts.join(' · ') + L(' (정확도 90% 이상)', ' (90%+ accuracy)') : '';
  }
  // 시간은 첫 자판을 누른 순간부터 (입력 이벤트보다 먼저 오는 keydown 기준)
  const typingKey = e => !e.ctrlKey && !e.metaKey && !e.altKey && (e.key === 'Process' || e.key.length === 1 || e.keyCode === 229);
  inp.addEventListener('keydown', e => {
    if (typingKey(e)) { const now = performance.now(); if (!t0) t0 = now; }
    if (e.key !== 'Enter') return;
    e.preventDefault();
    // 한글을 조합하는 중에 Enter를 누르면 조합이 끝난 뒤에 줄을 넘김
    if (e.isComposing || composing) { enterLater = true; return; }
    if (inp.value.length >= text.length - 1) { tLast = performance.now(); lineDone(); }
  });
  inp.addEventListener('compositionstart', () => { composing = true; enterLater = false; });
  inp.addEventListener('compositionend', () => {
    composing = false; paint(); stats();
    if (enterLater) { enterLater = false; setTimeout(() => { if (!composing && inp.value.length >= text.length - 1) { tLast = performance.now(); lineDone(); } }); return; }
    check();
  });
  inp.addEventListener('input', e => {
    composing = e.isComposing || composing;
    // 줄 끝에서 친 띄어쓰기가 다음 줄 맨 앞에 들어가면 지움
    if (!text.startsWith(' ') && /^\s/.test(inp.value)) inp.value = inp.value.replace(/^\s+/, '');
    const now = performance.now();
    if (!t0 && inp.value) t0 = now;   // keydown이 오지 않는 휴대폰 자판 대비
    if (inp.value) tLast = now;
    // 자동 완성·추천 단어로 한 번에 여러 글자가 들어오면 그 판은 기록에서 뺌
    if (inp.value.length - prevLen > 2 && e.inputType !== 'deleteContentBackward') bulk = true;
    prevLen = inp.value.length;
    paint(); stats(); check();
  });
  function check() { if (!composing && inp.value.length >= text.length) lineDone(); }
  inp.addEventListener('paste', e => e.preventDefault());   // 붙여넣기로 기록 내기 방지
  src.addEventListener('click', () => inp.focus());
  $('#skip').addEventListener('click', () => { acc = {keys: 0, ok: 0, chars: 0}; start(); inp.focus(); });
  $('#reset').addEventListener('click', () => { session = []; acc = {keys: 0, ok: 0, chars: 0}; out.hidden = true; $('#share').hidden = true; start(); inp.focus(); });
  start();
  if (matchMedia('(pointer: fine)').matches) inp.focus({preventScroll: true});
  setInterval(() => { if (t0 && document.activeElement === inp) stats(); }, 500);
  $('#share').addEventListener('click', () => ch.share($('#share').dataset.msg, parseInt($('#big').textContent)));
  // 결과 이미지: 방금 친 타수·정확도
  $('#card').addEventListener('click', () => T.card({icon: 'typing', color: '#1D4ED8', file: 'typing',
    title: L('타자 연습', 'Typing test') + ' · ' + (isKo() ? L('한글', 'Korean') : L('영문', 'English')) + ' ' + (isLong() ? L('긴 글', 'passage') : L('짧은 글', 'short')),
    when: (d => L(`${+d.slice(4, 6)}월 ${+d.slice(6)}일`, `${d.slice(0, 4)}-${d.slice(4, 6)}-${d.slice(6)}`))(T.kday()), big: $('#big').textContent, sub: $('#sub').textContent.split(' · ')[0], line: '', text: $('#share').dataset.msg}));
})();
