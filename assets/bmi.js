// BMI: 몸무게 ÷ 키(m)², 대한비만학회 기준 단계와 정상 체중 범위
(function(){
  const {$, saveState, loadState} = T;
  const s = loadState(), h = $('#h'), w = $('#w');
  if (s.h) h.value = s.h; if (s.w) w.value = s.w;
  const N = el => { const v = parseFloat(String(el.value).replace(/,/g, '')); return isFinite(v) ? v : NaN; };
  const STAGES = [[18.5, '저체중', '#64748B'], [23, '정상', '#059669'], [25, '비만 전단계 (과체중)', '#D97706'], [30, '1단계 비만', '#EA580C'], [35, '2단계 비만', '#DC2626'], [Infinity, '3단계 비만 (고도비만)', '#B91C1C']];
  const f1 = v => (Math.round(v * 10) / 10).toLocaleString('ko-KR', {minimumFractionDigits: 1, maximumFractionDigits: 1});
  function run() {
    const out = $('#out'), H = N(h), W = N(w);
    if (!(H >= 50 && H <= 250) || !(W >= 10 && W <= 300)) {
      out.hidden = !(h.value && w.value);
      if (!out.hidden) { $('#big').textContent = '-'; $('#sub').textContent = '키는 50~250cm, 몸무게는 10~300kg 사이로 넣어 주세요.'; $('#lines').innerHTML = ''; $('#bar').hidden = true; }
      return;
    }
    out.hidden = false; $('#bar').hidden = false;
    const m = H / 100, bmi = W / (m * m);
    const [, name, color] = STAGES.find(([lim]) => bmi < lim);
    $('#big').textContent = f1(bmi);
    // 글자는 기본 색(다크 모드 대비 유지), 단계 색은 앞의 점으로만
    const dot = Object.assign(document.createElement('span'), {textContent: '● '}); dot.style.color = color; dot.setAttribute('aria-hidden', 'true');
    const sub = $('#sub'); sub.replaceChildren(dot, name); sub.style.fontWeight = '700'; sub.style.color = 'var(--text)';
    $('#bar').querySelector('i').style.left = Math.max(0, Math.min(100, (bmi - 15) / 25 * 100)) + '%';
    const lo = 18.5 * m * m, hi = 22.9 * m * m, std = 22 * m * m;
    const gap = W > hi ? `${f1(W - hi)}kg 빼면 정상` : W < lo ? `${f1(lo - W)}kg 늘면 정상` : '정상 범위 안';
    $('#lines').innerHTML = [['정상 체중 범위', `${f1(lo)} ~ ${f1(hi)}kg`], ['지금 몸무게', `${+W.toFixed(1)}kg (${gap})`], ['표준 체중 (BMI 22)', `${f1(std)}kg`]]
      .map(([k, v]) => `<div class="line"><span>${k}</span><span>${v}</span></div>`).join('');
    saveState({h: H, w: W});
    $('#share').dataset.share = `내 BMI ${f1(bmi)} · ${name}`;
  }
  [h, w].forEach(e => e.addEventListener('input', run));
  run();
})();
