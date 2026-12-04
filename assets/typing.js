// 타자 연습: 한글 타수(두벌식 자모 기준)와 영문 WPM, 정확도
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
  const src = $('#src'), inp = $('#ty'), out = $('#out');
  const lang = seg($('#tlang'), () => { session = []; newSentence(); });
  let text = '', t0 = 0, composing = false, session = [], last = -1, best = {};
  try { best = JSON.parse(localStorage.getItem('maeiltool.typing')) || {}; } catch (e) {}
  const isKo = () => lang.get() === 'ko';
  // 두벌식 기준 자판 횟수: 겹모음(ㅘ 등)·겹받침(ㄳ 등)은 2번, 쌍자음은 Shift와 함께 1번
  const V2 = new Set([9, 10, 11, 14, 15, 16, 19]), J2 = new Set([3, 5, 6, 9, 10, 11, 12, 13, 14, 15, 18]);
  const keys = s => { let n = 0; for (const ch of s) { const c = ch.charCodeAt(0) - 0xAC00; if (c >= 0 && c < 11172) { const v = Math.floor(c % 588 / 28), j = c % 28; n += 1 + (V2.has(v) ? 2 : 1) + (j ? (J2.has(j) ? 2 : 1) : 0); } else n++; } return n; };
  const speed = (ok, ms) => { if (ms < 500) return 0; const min = ms / 60000; return Math.round(isKo() ? keys(ok) / min : ok.length / 5 / min); };
  const unit = () => isKo() ? L('타', ' CPM') : ' WPM';
  function correctPart(v) { let s = ''; for (let i = 0; i < v.length && i < text.length; i++) if (v[i] === text[i]) s += text[i]; return s; }
  function newSentence() {
    const list = isKo() ? KO : EN;
    let i; do { i = Math.floor(Math.random() * list.length); } while (i === last && list.length > 1);
    last = i; text = list[i]; inp.value = ''; t0 = 0; composing = false;
    inp.maxLength = text.length + 2;
    inp.placeholder = isKo() ? L('여기에 따라 치세요', 'Type here') : 'Type here';
    inp.lang = isKo() ? 'ko' : 'en';
    $('#s-unit').textContent = isKo() ? L('타수 (타/분)', 'Speed (keys/min)') : L('속도 (WPM)', 'Speed (WPM)');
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
    $('#s-speed').textContent = t0 ? speed(ok, performance.now() - t0) : 0;
    $('#s-acc').textContent = done.length ? Math.round(ok.length / done.length * 100) + '%' : '-';
    $('#s-cnt').textContent = session.length;
  }
  function finish() {
    const ms = performance.now() - (t0 || performance.now()), v = inp.value.slice(0, text.length), ok = correctPart(v);
    const sp = speed(ok, ms), acc = Math.round(ok.length / text.length * 100);
    session.push({sp, acc});
    const avg = Math.round(session.reduce((a, b) => a + b.sp, 0) / session.length);
    const avgAcc = Math.round(session.reduce((a, b) => a + b.acc, 0) / session.length);
    const k = lang.get(), isBest = acc >= 90 && sp > (best[k] || 0);   // 정확도 90% 이상일 때만 최고 기록으로 인정
    if (isBest) { best[k] = sp; try { localStorage.setItem('maeiltool.typing', JSON.stringify(best)); } catch (e) {} }
    out.hidden = false;
    $('#big').textContent = sp + unit();
    $('#sub').textContent = L(`정확도 ${acc}% · ${(ms / 1000).toFixed(1)}초`, `Accuracy ${acc}% · ${(ms / 1000).toFixed(1)}s`) + (isBest ? L(' · 새 최고 기록!', ' · New best!') : '');
    const rows = [[L(`평균 (${session.length}문장)`, `Average (${session.length})`), avg + unit()], [L('평균 정확도', 'Average accuracy'), avgAcc + '%'], [L('최고 기록', 'Best'), (best[k] || 0) + unit()]];
    $('#lines').replaceChildren(...rows.map(([a, b]) => { const d = document.createElement('div'); d.className = 'line'; d.append(Object.assign(document.createElement('span'), {textContent: a}), Object.assign(document.createElement('b'), {textContent: b})); return d; }));
    $('#share').hidden = false;
    $('#share').dataset.share = isKo() ? L(`한글 타자 ${sp}타, 정확도 ${acc}% 나왔어요!`, `Korean typing: ${sp} keys/min`) : `Typing test: ${sp} WPM, ${acc}% accuracy!`;
    showBest(); newSentence();
  }
  function showBest() {
    const b = best[lang.get()];
    $('#best').textContent = b ? L(`이 기기 최고 기록: ${b}${unit()} (정확도 90% 이상)`, `Best on this device: ${b}${unit()} (90%+ accuracy)`) : '';
  }
  inp.addEventListener('compositionstart', () => { composing = true; });
  inp.addEventListener('compositionend', () => { composing = false; paint(); stats(); check(); });
  inp.addEventListener('input', e => {
    composing = e.isComposing || composing;
    if (!t0 && inp.value) t0 = performance.now();
    paint(); stats(); check();
  });
  function check() { if (!composing && inp.value.length >= text.length) finish(); }
  inp.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); if (inp.value.length >= text.length - 1) { composing = false; finish(); } }
  });
  inp.addEventListener('paste', e => e.preventDefault());   // 붙여넣기로 기록 내기 방지
  src.addEventListener('click', () => inp.focus());
  $('#skip').addEventListener('click', () => { newSentence(); inp.focus(); });
  $('#reset').addEventListener('click', () => { session = []; out.hidden = true; $('#share').hidden = true; newSentence(); inp.focus(); });
  newSentence(); showBest();
  if (matchMedia('(pointer: fine)').matches) inp.focus({preventScroll: true});
  setInterval(() => { if (t0 && document.activeElement === inp) stats(); }, 500);
})();
