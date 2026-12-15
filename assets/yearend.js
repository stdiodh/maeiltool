// 연말정산 계산기 (2026년 귀속, 2027년 1~2월 정산). 근로소득만 있는 근로자 기준
// 근거: 소득세법 §47(근로소득공제)·§50~51(인적공제)·§55(세율)·§59(근로소득세액공제)·§59의2(자녀, 2026년 9세 이상·2017년생 제외)·§59의3(연금계좌)·§59의4(특별세액공제),
//       조세특례제한법 §87(주택청약)·§95(결혼)·§95의2(월세)·§126의2(신용카드 등, 2026년부터 자녀 수에 따른 한도), §58(고향사랑기부금, 2026년 10만~20만 원 40%)
const YE = (() => {
  const W = 10000;
  // 근로소득공제 (한도 2천만 원)
  function earnDed(g) {
    let d;
    if (g <= 500 * W) d = g * 0.7;
    else if (g <= 1500 * W) d = 350 * W + (g - 500 * W) * 0.4;
    else if (g <= 4500 * W) d = 750 * W + (g - 1500 * W) * 0.15;
    else if (g <= 1e8) d = 1200 * W + (g - 4500 * W) * 0.05;
    else d = 1475 * W + (g - 1e8) * 0.02;
    return Math.min(d, 2000 * W);
  }
  // 기본세율 (과세표준 → 산출세액)
  const BR = [[1400 * W, 0.06, 0], [5000 * W, 0.15, 126 * W], [8800 * W, 0.24, 576 * W], [1.5e8, 0.35, 1544 * W],
              [3e8, 0.38, 1994 * W], [5e8, 0.40, 2594 * W], [1e9, 0.42, 3594 * W], [Infinity, 0.45, 6594 * W]];
  function baseTax(x) { if (x <= 0) return 0; const b = BR.find(r => x <= r[0]); return x * b[1] - b[2]; }
  // 근로소득세액공제와 한도
  function earnCredit(tax, g) {
    const c = tax <= 130 * W ? tax * 0.55 : 71.5 * W + (tax - 130 * W) * 0.3;
    let lim;
    if (g <= 3300 * W) lim = 74 * W;
    else if (g <= 7000 * W) lim = Math.max(66 * W, 74 * W - (g - 3300 * W) * 0.008);
    else if (g <= 1.2e8) lim = Math.max(50 * W, 66 * W - (g - 7000 * W) * 0.5);
    else lim = Math.max(20 * W, 50 * W - (g - 1.2e8) * 0.5);
    return Math.min(c, lim);
  }
  // 4대보험 근로자 부담분 어림 (2026년 요율, 국민연금 기준소득월액 상·하한은 상반기·하반기가 다름)
  function insurance(g) {
    const m = g / 12, cl = (lo, hi) => Math.min(hi, Math.max(lo, m));
    const pension = (cl(40 * W, 637 * W) * 6 + cl(41 * W, 659 * W) * 6) * 0.0475;
    const health = g * 0.03595, ltc = health * 0.9448 / 7.19;
    return {pension, health: health + ltc, employ: g * 0.009};
  }
  // 신용카드 등 소득공제 (조특법 §126의2)
  function cardDed(i, g) {
    const low = g <= 7000 * W;
    const A = i.credit, C = low ? i.culture : 0, B = i.debit, D = i.market, E = i.transit;
    const A2 = A + (low ? 0 : i.culture);   // 7천만 원 초과면 도서·공연 등은 일반 사용분으로
    const min = g * 0.25, total = A2 + B + C + D + E;
    if (total <= min) return {ded: 0, min, total, need: min - total};
    const raw = A2 * 0.15 + (B + C) * 0.3 + (D + E) * 0.4;
    let ex;
    if (min <= A2) ex = min * 0.15;
    else if (min <= A2 + B + C) ex = A2 * 0.15 + (min - A2) * 0.3;
    else ex = A2 * 0.15 + (B + C) * 0.3 + (min - A2 - B - C) * 0.4;
    const can = Math.max(0, raw - ex);
    const kids = Math.min(2, i.kids);
    const lim = low ? 300 * W + kids * 50 * W : 250 * W + kids * 25 * W;
    const base = Math.min(can, lim);
    const extra = Math.min(Math.max(0, can - lim), D * 0.4 + E * 0.4 + C * 0.3, low ? 300 * W : 200 * W);
    return {ded: base + extra, min, total, lim, need: 0};
  }
  function calc(i) {
    const g = i.gross;
    const out = {g};
    out.earnDed = earnDed(g);
    out.earnInc = Math.max(0, g - out.earnDed);
    // 인적공제: 본인·배우자·자녀·그 밖의 부양가족 1명당 150만, 70세 이상 100만, 장애인 200만, 한부모 100만 또는 부녀자 50만
    const heads = 1 + (i.spouse ? 1 : 0) + i.kids + i.others;
    out.personal = heads * 150 * W + i.elder * 100 * W + i.disabled * 200 * W + (i.single ? 100 * W : i.woman ? 50 * W : 0);
    const ins = i.insAuto ? insurance(g) : {pension: i.pension, health: i.health, employ: i.employ};
    out.ins = ins;
    out.pensionDed = ins.pension;
    out.insDed = ins.health + ins.employ;                       // 특별소득공제 (건강·장기요양·고용보험)
    const houseOk = i.homeless && g <= 7000 * W;
    out.houseDed = houseOk ? Math.min(i.subscription, 300 * W) * 0.4 : 0;
    out.card = cardDed(i, g);
    // 소득공제 종합한도 2,500만 원 (주택청약·신용카드 등)
    const capped = Math.min(out.houseDed + out.card.ded, 2500 * W);

    // 세액공제 (모두 한 번에 계산해 두고, 특별공제를 받는 쪽과 표준세액공제 13만 원 쪽 중 세금이 적은 쪽을 고름)
    const credits = special => {
      const taxBase = Math.max(0, out.earnInc - out.personal - out.pensionDed - (special ? out.insDed : 0) - capped);
      const tax = baseTax(taxBase);
      const c = {};
      c.earn = earnCredit(tax, g);
      const k = i.kidCredit;
      c.kids = k <= 0 ? 0 : k === 1 ? 25 * W : k === 2 ? 55 * W : 55 * W + (k - 2) * 40 * W;
      c.birth = [0, 30 * W, 50 * W, 70 * W][i.birth] || 0;
      c.marry = i.marry ? 50 * W : 0;
      const pRate = g <= 5500 * W ? 0.15 : 0.12;
      const ps = Math.min(i.psave, 600 * W), pAll = Math.min(ps + i.irp, 900 * W);
      c.pension = pAll * pRate;
      if (special) {
        c.insure = Math.min(i.insure, 100 * W) * 0.12;
        // 의료비: 총급여 3%를 넘는 부분만. 그 밖의 가족 몫(700만 원 한도)에서 먼저 뺌
        const th = g * 0.03;
        const other = Math.min(Math.max(0, i.medOther - th), 700 * W);
        const short = Math.max(0, th - i.medOther);
        const self = Math.max(0, i.medSelf - short);
        c.medical = (other + self) * 0.15;
        // 교육비: 본인 전액, 유치원·초중고 1명당 300만 원, 대학생 1명당 900만 원
        const school = Math.min(i.eduSchool, 300 * W * Math.max(1, i.eduSchoolN));
        const univ = Math.min(i.eduUniv, 900 * W * Math.max(1, i.eduUnivN));
        c.edu = (i.eduSelf + school + univ) * 0.15;
        // 기부금: 1천만 원까지 15%, 넘는 부분 30%. 고향사랑기부금: 10만 원까지 100/110, 10만~20만 원 40%, 그 위 15% (2천만 원 한도)
        c.give = Math.min(i.give, 1000 * W) * 0.15 + Math.max(0, i.give - 1000 * W) * 0.3;
        const h = Math.min(i.hometown, 2000 * W);
        c.home = Math.min(h, 10 * W) * 100 / 110 + Math.min(Math.max(0, h - 10 * W), 10 * W) * 0.4 + Math.max(0, h - 20 * W) * 0.15;
        // 월세: 무주택 세대주(또는 요건을 갖춘 배우자), 총급여 8천만 원 이하, 연 1,000만 원 한도
        c.rent = g <= 8000 * W && i.homeless ? Math.min(i.rent, 1000 * W) * (g <= 5500 * W ? 0.17 : 0.15) : 0;
        c.std = 0;
      } else {
        c.insure = c.medical = c.edu = c.give = c.rent = 0;
        c.home = Math.min(i.hometown, 10 * W) * 100 / 110 + Math.min(Math.max(0, i.hometown - 10 * W), 10 * W) * 0.4 + Math.max(0, Math.min(i.hometown, 2000 * W) - 20 * W) * 0.15;   // 고향사랑기부금은 표준세액공제와 함께 받음
        c.std = 13 * W;
      }
      const sum = Object.values(c).reduce((a, b) => a + b, 0);
      const fin = Math.max(0, Math.floor(tax - sum));
      return {taxBase, tax, c, sum, fin};
    };
    const A = credits(true), B = credits(false);
    const pick = B.fin < A.fin ? B : A;
    Object.assign(out, pick, {special: pick === A});
    out.local = Math.floor(out.fin * 0.1);
    out.total = out.fin + out.local;
    if (i.paid > 0) out.refund = i.paid - out.total;
    return out;
  }
  const bracket = x => BR.find(r => x <= r[0]);   // [상한, 세율, 누진공제]
  return {calc, insurance, earnDed, baseTax, earnCredit, cardDed, bracket};
})();
if (typeof module !== 'undefined') module.exports = YE;

if (typeof document !== 'undefined') (function(){
  const {$, num, money, won, kor, saveState, loadState} = T;
  const s = loadState();
  const MONEY = ['gross', 'paid', 'pension', 'health', 'employ', 'credit', 'debit', 'market', 'transit', 'culture', 'rent', 'subscription',
                 'psave', 'irp', 'insure', 'medSelf', 'medOther', 'eduSelf', 'eduSchool', 'eduUniv', 'give', 'hometown'];
  const STEP = ['kids', 'kidCredit', 'others', 'elder', 'disabled', 'eduSchoolN', 'eduUnivN'];
  const CHECK = ['spouse', 'homeless', 'marry', 'single', 'woman'];
  MONEY.forEach(k => { const el = $('#' + k); if (s[k]) el.value = s[k]; money(el); el.addEventListener('input', run); });
  const steps = {};
  STEP.forEach(k => { const box = $('#' + k); if (s[k]) box.dataset.value = s[k]; steps[k] = T.stepper(box, 0, 20, run); });
  CHECK.forEach(k => { const el = $('#' + k); if (s[k] === '1') el.checked = true; el.addEventListener('change', run); });
  const birth = T.seg($('#birth'), run); if (s.birth) birth.set(s.birth);
  const insMode = T.seg($('#insmode'), () => { sync(); run(); }); if (s.ins) insMode.set(s.ins);
  function sync() {
    const auto = insMode.get() === 'auto';
    $('#ins-own').hidden = auto;
    const g = num($('#gross'));
    $('#culture-field').hidden = g > 7e7;
    $('#house-note').textContent = g > 7e7 ? '총급여 7천만 원을 넘으면 주택청약 소득공제는 받지 못합니다.' : '';
  }
  // 펼침 상자의 제목 옆에 넣은 금액 합계를 보여 줌 (접어 두어도 무엇을 넣었는지 알 수 있게)
  function sums() {
    document.querySelectorAll('details.ye-g').forEach(d => {
      const t = [...d.querySelectorAll('input[inputmode=numeric]')].reduce((a, el) => a + (d.id === 'g-ins' && insMode.get() === 'auto' ? 0 : num(el)), 0);
      const b = d.querySelector('summary em'); if (b) b.textContent = t ? kor(t) : '';
    });
  }
  const step = k => steps[k].get();
  function input() {
    const v = {};
    MONEY.forEach(k => v[k] = num($('#' + k)));
    STEP.forEach(k => v[k] = step(k));
    CHECK.forEach(k => v[k] = $('#' + k).checked);
    v.birth = +birth.get(); v.insAuto = insMode.get() === 'auto';
    return v;
  }
  function run() {
    sync(); sums();
    const i = input(), out = $('#out');
    // 자녀세액공제 대상은 기본공제 받는 자녀 수보다 많을 수 없음
    if (i.kidCredit > i.kids) { steps.kidCredit.set(i.kids); i.kidCredit = i.kids; }
    if (!i.gross) { out.hidden = true; T.how([], ''); return; }
    out.hidden = false;
    const r = YE.calc(i), c = r.c;
    if (r.refund === undefined) {
      $('#k').textContent = '2026년 귀속 결정세액 (지방소득세 포함)';
      $('#big').textContent = won(r.total);
      $('#sub').textContent = '이미 낸 소득세를 넣으면 돌려받을지, 더 낼지 알려 드립니다.';
      $('#big').className = 'big';
    } else if (r.refund >= 0) {
      $('#k').textContent = '예상 환급액';
      $('#big').textContent = won(r.refund);
      $('#sub').textContent = `결정세액 ${won(r.total)}보다 ${won(i.paid)}을 미리 냈습니다.`;
      $('#big').className = 'big good';
    } else {
      $('#k').textContent = '예상 추가 납부액';
      $('#big').textContent = won(-r.refund);
      $('#sub').textContent = `결정세액 ${won(r.total)}보다 미리 낸 세금이 적습니다.`;
      $('#big').className = 'big bad';
    }
    const L = (k, v, cls = '') => `<div class="line${cls}"><span>${k}</span><span>${typeof v === 'number' ? won(v) : v}</span></div>`;
    const credit = [['근로소득', c.earn], ['자녀', c.kids], ['출산·입양', c.birth], ['결혼', c.marry], ['연금계좌', c.pension], ['보험료', c.insure],
                    ['의료비', c.medical], ['교육비', c.edu], ['기부금', c.give], ['고향사랑기부금', c.home], ['월세', c.rent], ['표준세액공제', c.std]]
      .filter(([, v]) => v > 0).map(([k, v]) => L('· ' + k, v, ' sub')).join('');
    $('#lines').innerHTML = L('총급여', r.g) + L('근로소득공제', -r.earnDed) + L('인적공제', -r.personal) + L('국민연금', -r.pensionDed)
      + (r.special ? L('건강·고용보험', -r.insDed) : '') + (r.houseDed ? L('주택청약', -r.houseDed) : '') + (r.card.ded ? L('신용카드 등', -r.card.ded) : '')
      + L('과세표준', r.taxBase, ' total') + L('산출세액', r.tax) + L('세액공제 합계', -Math.min(r.sum, r.tax)) + credit
      + L('결정세액 (소득세)', r.fin, ' total') + L('지방소득세 (10%)', r.local) + L('합계', r.total, ' total')
      + (i.paid ? L('이미 낸 세금', i.paid) : '');
    // 알아 두면 좋은 점
    const tips = [];
    if (r.card.total && r.card.need > 0) tips.push(`카드 공제는 총급여의 25%인 <b>${won(r.card.min)}</b>을 넘게 써야 시작됩니다. 지금은 ${won(r.card.need)}이 모자랍니다.`);
    else if (r.card.ded && r.card.lim && r.card.ded >= r.card.lim) tips.push('카드 공제가 기본 한도에 닿았습니다. 더 쓰면 전통시장·대중교통·문화 사용분만 추가 한도로 공제됩니다.');
    else if (r.card.ded) tips.push('25%를 넘긴 뒤에는 공제율이 높은 체크카드·현금영수증(30%)이 신용카드(15%)보다 유리합니다.');
    if (!r.special) tips.push('공제받을 항목이 적어 표준세액공제 13만 원을 받는 쪽이 세금이 더 적어 그렇게 계산했습니다.');
    if (r.tax > 0 && r.sum >= r.tax) tips.push('세액공제가 산출세액보다 많아 결정세액이 0원입니다. 넘는 공제는 돌려받지 못하니, 맞벌이라면 공제를 배우자 쪽으로 몰아 보세요.');
    if (i.paid === 0) tips.push('이미 낸 소득세는 회사에서 받은 원천징수영수증의 기납부세액(소득세)이나, 1년치 급여명세서의 소득세를 더한 금액입니다.');
    // 12월 31일까지 하면 바뀌는 것: 같은 계산을 넣은 값만 바꿔 다시 돌려 실제로 줄어드는 세금을 보여 줌 (2027년이 되면 숨김)
    if (T.kday() < '20270101') {
      const less = d => Math.floor((r.total - YE.calc(Object.assign({}, i, d)).total) / 10) * 10, W = 10000;   // 원 단위 버림 차이는 10원 단위로 맞춰 보여 줌
      const room = Math.max(0, 900 * W - Math.min(Math.min(i.psave, 600 * W) + i.irp, 900 * W));
      if (room > 0) {
        const one = less({irp: i.irp + Math.min(room, 100 * W)}), all = room > 100 * W ? less({irp: i.irp + room}) : 0;
        if (one > 0) tips.unshift(`<b>12월 31일까지</b> IRP·연금저축에 ${won(Math.min(room, 100 * W))}을 더 넣으면 세금이 <b>${won(one)}</b> 줄어듭니다` + (all > one ? `. 한도까지 ${won(room)}을 넣으면 ${won(all)} 줄어듭니다.` : '.') + ' 55세 전에 빼면 공제받은 세금을 다시 내야 합니다.');
      }
      if (i.hometown < 10 * W) {
        const h = less({hometown: 10 * W});
        if (h > 0) tips.unshift(`<b>12월 31일까지</b> 고향사랑기부금을 ${won(10 * W - i.hometown)} 더 내면 세금이 <b>${won(h)}</b> 줄어듭니다 (답례품은 따로 받음).`);
      }
    }
    $('#tips').innerHTML = tips.map(t => `<li>${t}</li>`).join('');
    $('#tips-box').hidden = !tips.length;
    const br = YE.bracket(r.taxBase), pct = x => `${Math.round(x * 100)}%`;
    T.how([
      ['근로소득금액', `총급여 ${won(r.g)} − 근로소득공제 ${won(r.earnDed)} (총급여 구간별 70~2%, 한도 2천만 원)`, won(r.earnInc)],
      ['과세표준', `근로소득금액 − 인적공제 ${won(r.personal)} − 국민연금 ${won(r.pensionDed)}` + (r.special ? ` − 건강·고용보험 ${won(r.insDed)}` : '') + (r.houseDed + r.card.ded ? ` − 주택청약·카드 등 ${won(Math.min(r.houseDed + r.card.ded, 25000000))}` : ''), won(r.taxBase)],
      ['산출세액', r.taxBase > 0 ? `과세표준 × ${pct(br[1])}${br[2] ? ` − 누진공제 ${won(br[2])}` : ''}` : '과세표준이 0원', won(r.tax)],
      ['결정세액', `산출세액 − 세액공제 ${won(Math.min(r.sum, r.tax))}${r.special ? '' : ' (표준세액공제 13만 원 선택)'}, 원 미만 버림`, won(r.fin)],
      ['지방소득세', '결정세액 × 10%', won(r.local)],
      ...(r.refund === undefined ? [] : [[r.refund >= 0 ? '환급액' : '추가 납부액', `이미 낸 세금 ${won(i.paid)} − 결정세액 합계 ${won(r.total)}`, won(Math.abs(r.refund))]]),
    ], '근거: 소득세법 제47조(근로소득공제)·제50~51조(인적공제)·제55조(기본세율 6~45%)·제59조 이하(세액공제), 조세특례제한법 제126조의2(신용카드 등) · 2026년 귀속 · 기준일 2026. 12. 15.');
    const st = {}; MONEY.forEach(k => { if (i[k]) st[k] = i[k]; }); STEP.forEach(k => { if (i[k]) st[k] = i[k]; }); CHECK.forEach(k => { if (i[k]) st[k] = 1; });
    if (i.birth) st.birth = i.birth; if (!i.insAuto) st.ins = 'own';
    saveState(st);
    $('#share').dataset.share = r.refund === undefined ? `2026년 귀속 연말정산 결정세액 ${kor(r.total)}` : r.refund >= 0 ? `연말정산 예상 환급액 ${kor(r.refund)}` : `연말정산 예상 추가 납부액 ${kor(-r.refund)}`;
  }
  run();
})();
