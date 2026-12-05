// English calculators: BMI, VAT (EU/UK), compound interest, loan, age, days between dates, split the bill
// One file for all of them; each page says which one it is with data-calc on #app.
(function(){
  const {$, $$, seg, saveState, loadState, stepper} = T;
  const app = $('#app'); if (!app) return;
  const s = loadState();
  const N = el => { const v = parseFloat(String(el.value).replace(/[\s,]/g, '')); return isFinite(v) ? v : NaN; };
  const f = (n, d = 2) => n.toLocaleString(undefined, {minimumFractionDigits: d, maximumFractionDigits: d});
  const f0 = n => Math.round(n).toLocaleString();
  const set = (k, big, sub, lines, share) => {
    $('#out').hidden = false;
    if (k != null) $('#k').textContent = k;
    $('#big').textContent = big; $('#sub').textContent = sub || '';
    $('#lines').replaceChildren(...lines.map(([a, b, tot]) => {
      const d = document.createElement('div'); d.className = 'line' + (tot ? ' total' : '');
      d.append(Object.assign(document.createElement('span'), {textContent: a}), Object.assign(document.createElement('span'), {textContent: b}));
      return d;
    }));
    if (share) $('#share').dataset.share = share;
  };
  const bad = msg => { $('#out').hidden = false; $('#big').textContent = '–'; $('#sub').textContent = msg; $('#lines').replaceChildren(); };
  const hide = () => { $('#out').hidden = true; };
  // Currency symbol: remembered on this device; first guess from the browser language
  const CK = 'maeiltool.cur';
  let cur = null; try { cur = localStorage.getItem(CK); } catch (e) {}
  if (!cur) { const l = navigator.language || ''; cur = /-GB$/i.test(l) ? '£' : /-(US|CA|AU|NZ|SG)$/i.test(l) || l === 'en' ? '$' : '€'; }
  const money = n => cur + f(n);
  function curSeg(run) {
    const box = $('#cur'); if (!box) return;
    box.dataset.value = cur;
    seg(box, v => { cur = v; try { localStorage.setItem(CK, v); } catch (e) {} $$('.cur-sym').forEach(x => x.textContent = v); run(); });
    $$('.cur-sym').forEach(x => x.textContent = cur);
  }
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const parse = v => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); return m ? new Date(+m[1], m[2] - 1, +m[3]) : null; };
  const long = d => d.toLocaleDateString('en-GB', {weekday: 'short', day: 'numeric', month: 'short', year: 'numeric'});
  const DAY = 864e5, dd = (a, b) => Math.round((b - a) / DAY);
  const C = {};

  // ---------- BMI (WHO adult categories) ----------
  C.bmi = () => {
    const h = $('#h'), w = $('#w'), ft = $('#ft'), inch = $('#in'), lb = $('#lb');
    if (s.h) h.value = s.h; if (s.w) w.value = s.w;
    const unit = seg($('#unit'), () => { sync(); run(); });
    if (s.u === 'imp') unit.set('imp');
    const STAGES = [[18.5, 'Underweight', '#64748B'], [25, 'Healthy weight', '#059669'], [30, 'Overweight', '#D97706'], [35, 'Obesity class I', '#EA580C'], [40, 'Obesity class II', '#DC2626'], [Infinity, 'Obesity class III', '#B91C1C']];
    function sync() { const imp = unit.get() === 'imp'; $('#f-met').hidden = imp; $('#f-imp').hidden = !imp; }
    function run() {
      const imp = unit.get() === 'imp';
      const H = imp ? ((N(ft) || 0) * 12 + (N(inch) || 0)) * 2.54 : N(h), W = imp ? N(lb) * 0.45359237 : N(w);
      if (!(H >= 50 && H <= 250) || !(W >= 10 && W <= 300)) { return (imp ? lb.value : h.value && w.value) ? bad('Enter a height of 50–250 cm (1 ft 8 in – 8 ft 2 in) and a weight of 10–300 kg (22–660 lb).') : hide(); }
      const m = H / 100, bmi = W / (m * m), [, name, color] = STAGES.find(([x]) => bmi < x);
      const lo = 18.5 * m * m, hi = 24.9 * m * m, kg = x => imp ? f(x / 0.45359237, 1) + ' lb' : f(x, 1) + ' kg';
      set(null, f(bmi, 1), name, [['Healthy weight range', `${kg(lo)} – ${kg(hi)}`],
        ['Your weight', W > hi ? `${kg(W - hi)} above the range` : W < lo ? `${kg(lo - W)} below the range` : 'within the healthy range']], `My BMI is ${f(bmi, 1)} (${name})`);
      const dot = Object.assign(document.createElement('span'), {textContent: '● '}); dot.style.color = color; dot.setAttribute('aria-hidden', 'true');
      $('#sub').replaceChildren(dot, name); $('#sub').style.fontWeight = '700';
      $('#bar i').style.left = Math.max(0, Math.min(100, (bmi - 15) / 30 * 100)) + '%';
      saveState(imp ? {u: 'imp'} : {h: H, w: W});
    }
    [h, w, ft, inch, lb].forEach(e => e.addEventListener('input', run));
    sync(); run();
  };

  // ---------- VAT (EU member states, UK, Switzerland, Norway) ----------
  C.vat = () => {
    const sel = $('#country'), rate = $('#rate'), amt = $('#amt');
    const guess = (navigator.language || '').split('-')[1];
    sel.value = s.c || ([...sel.options].some(o => o.value === guess) ? guess : 'DE');
    rate.value = s.r || sel.selectedOptions[0].dataset.r;
    if (s.a) amt.value = s.a;
    const mode = seg($('#mode'), run);
    if (s.m) mode.set(s.m);
    sel.addEventListener('change', () => { rate.value = sel.selectedOptions[0].dataset.r; run(); });
    function run() {
      const r = N(rate), v = N(amt), add = mode.get() === 'add';
      $('#amt-lbl').textContent = add ? 'Net amount (before VAT)' : 'Gross amount (VAT included)';
      if (isNaN(v) || amt.value.trim() === '') return hide();
      if (!(r >= 0 && r <= 50)) return bad('Enter a VAT rate between 0 and 50%.');
      const net = add ? v : v / (1 + r / 100), gross = add ? v * (1 + r / 100) : v, vat = gross - net;
      set(add ? 'Gross amount (VAT included)' : 'Net amount (before VAT)', money(add ? gross : net), `VAT ${f(r, r % 1 ? 1 : 0)}%: ${money(vat)}`,
        [['Net', money(net)], [`VAT (${r}%)`, money(vat)], ['Gross', money(gross), true]],
        `${money(net)} + ${r}% VAT (${money(vat)}) = ${money(gross)}`);
      saveState({c: sel.value, r: r == sel.selectedOptions[0].dataset.r ? '' : r, a: v, m: add ? '' : 'remove'});
    }
    curSeg(run);
    [rate, amt].forEach(e => e.addEventListener('input', run));
    run();
  };

  // ---------- Compound interest ----------
  C.compound = () => {
    const P = $('#p'), M = $('#pm'), R = $('#rate'), Y = $('#years');
    if (s.p) P.value = s.p; if (s.pm) M.value = s.pm; if (s.r) R.value = s.r; if (s.y) Y.value = s.y;
    const freq = seg($('#freq'), run); if (s.f) freq.set(s.f);
    function run() {
      const p = N(P) || 0, m = N(M) || 0, r = N(R), y = N(Y);
      if (!p && !m) return hide();
      if (!(r >= -10 && r <= 50) || !(y > 0 && y <= 100)) return bad('Enter a rate between −10% and 50% and a period of up to 100 years.');
      const n = Math.round(y * 12), k = +freq.get();            // k: compounding periods per year
      const im = Math.pow(1 + r / 100 / k, k / 12) - 1;          // equivalent monthly rate
      let bal = p, rows = [];
      for (let i = 1; i <= n; i++) { bal = bal * (1 + im) + m; if (i % 12 === 0) rows.push([i / 12, bal]); }
      const paid = p + m * n, gain = bal - paid;
      const pick = rows.filter(([yr]) => yr === 1 || yr === 5 || yr % 10 === 0 || yr === rows.length).slice(0, 6);
      set(null, money(bal), `after ${f(y, y % 1 ? 1 : 0)} years at ${r}% a year`,
        [['Money you put in', money(paid)], ['Interest earned', money(gain), true], ...pick.map(([yr, b]) => [`Balance after year ${yr}`, money(b)]),
         ...(r > 0 ? [['Time to double (no deposits)', f(Math.log(2) / Math.log(1 + im) / 12, 1) + ' years']] : [])],
        `${money(paid)} grows to ${money(bal)} in ${y} years at ${r}% (interest ${money(gain)})`);
      saveState({p: p || '', pm: m || '', r, y, f: freq.get() === '12' ? '' : freq.get()});
    }
    curSeg(run);
    [P, M, R, Y].forEach(e => e.addEventListener('input', run));
    $$('[data-y]').forEach(b => b.addEventListener('click', () => { Y.value = b.dataset.y; run(); }));
    run();
  };

  // ---------- Loan / mortgage ----------
  C.loan = () => {
    const P = $('#p'), R = $('#rate'), Y = $('#years');
    if (s.p) P.value = s.p; if (s.r) R.value = s.r; if (s.y) Y.value = s.y;
    function run() {
      const p = N(P), r = N(R), y = N(Y);
      if (isNaN(p) || !p) return hide();
      if (!(r >= 0 && r <= 50) || !(y > 0 && y <= 50)) return bad('Enter a rate between 0 and 50% and a term of up to 50 years.');
      const n = Math.round(y * 12), i = r / 100 / 12, pay = i ? p * i / (1 - Math.pow(1 + i, -n)) : p / n;
      const total = pay * n, int = total - p, firstInt = p * i;
      set(null, money(pay), `a month for ${n} months`,
        [['Loan amount', money(p)], ['Total interest', money(int)], ['Total you pay back', money(total), true],
         ['First payment: interest / principal', `${money(firstInt)} / ${money(pay - firstInt)}`],
         ['Interest as share of the loan', f(int / p * 100, 1) + '%']],
        `Loan ${money(p)} at ${r}% over ${y} years: ${money(pay)} a month, ${money(int)} interest in total`);
      saveState({p, r, y});
    }
    curSeg(run);
    [P, R, Y].forEach(e => e.addEventListener('input', run));
    $$('[data-y]').forEach(b => b.addEventListener('click', () => { Y.value = b.dataset.y; run(); }));
    run();
  };

  // ---------- Age ----------
  C.age = () => {
    const b = $('#dob'), t = $('#on'), today = new Date();
    b.value = s.b || '1995-06-15'; t.value = s.t || iso(today);
    function run() {
      const a = parse(b.value), z = parse(t.value);
      if (!a || !z) return hide();
      if (z < a) return bad('The date of birth is after the "age on" date.');
      let y = z.getFullYear() - a.getFullYear(), m = z.getMonth() - a.getMonth(), d = z.getDate() - a.getDate();
      if (d < 0) { m--; d += new Date(z.getFullYear(), z.getMonth(), 0).getDate(); }
      if (m < 0) { y--; m += 12; }
      let next = new Date(z.getFullYear(), a.getMonth(), a.getDate());
      if (a.getMonth() === 1 && a.getDate() === 29 && next.getMonth() !== 1) next = new Date(z.getFullYear(), 2, 1);   // 29 Feb birthdays: 1 Mar in non-leap years
      if (next < z) next = new Date(z.getFullYear() + 1, a.getMonth(), a.getDate());
      const left = dd(z, next), days = dd(a, z);
      set(null, `${y} years`, `${m} months and ${d} days`,
        [['Next birthday', left ? `in ${left} days (${long(next)}, turning ${y + 1})` : 'today! 🎉'],
         ['Born on a', a.toLocaleDateString('en-GB', {weekday: 'long'})],
         ['Total days', f0(days)], ['Total weeks', f0(Math.floor(days / 7))], ['Total months', f0(y * 12 + m)]],
        `I am ${y} years, ${m} months and ${d} days old (${f0(days)} days)`);
      saveState({b: b.value, t: t.value === iso(today) ? '' : t.value});
    }
    [b, t].forEach(e => e.addEventListener('input', run));
    run();
  };

  // ---------- Days between dates ----------
  C.days = () => {
    const a = $('#d1'), b = $('#d2'), inc = $('#inc'), today = new Date();
    a.value = s.a || iso(today); b.value = s.b || iso(new Date(today.getFullYear(), 11, 25) < today ? new Date(today.getFullYear() + 1, 11, 25) : new Date(today.getFullYear(), 11, 25));
    if (s.i === '1') inc.checked = true;
    function run() {
      const x = parse(a.value), y = parse(b.value);
      if (!x || !y) return hide();
      const [p, q] = x <= y ? [x, y] : [y, x];
      const n = dd(p, q) + (inc.checked ? 1 : 0);
      let work = 0; for (let d = new Date(p), k = 0; k < n; k++, d.setDate(d.getDate() + 1)) if (d.getDay() % 6) work++;
      let mo = (q.getFullYear() - p.getFullYear()) * 12 + q.getMonth() - p.getMonth(); if (q.getDate() < p.getDate()) mo--;
      const fromToday = dd(new Date(today.getFullYear(), today.getMonth(), today.getDate()), y);
      set(null, `${f0(n)} days`, `${long(p)} → ${long(q)}${inc.checked ? ' (end date counted)' : ''}`,
        [['Weeks and days', n >= 7 ? `${Math.floor(n / 7)} weeks ${n % 7} days` : `${n} days`], ['Whole months', `${mo} months`], ['Weekdays (Mon–Fri)', f0(work)], ['Weekend days', f0(n - work)],
         ['End date from today', fromToday === 0 ? 'today' : fromToday > 0 ? `in ${f0(fromToday)} days` : `${f0(-fromToday)} days ago`]],
        `${f0(n)} days from ${long(p)} to ${long(q)}`);
      saveState({a: a.value, b: b.value, i: inc.checked ? 1 : ''});
    }
    [a, b, inc].forEach(e => e.addEventListener('input', run));
    $$('[data-add]').forEach(btn => btn.addEventListener('click', () => { const d = parse(a.value) || today; d.setDate(d.getDate() + +btn.dataset.add); b.value = iso(d); run(); }));
    run();
  };

  // ---------- Split the bill with tip ----------
  C.split = () => {
    const bill = $('#bill'), tip = $('#tip'), round = $('#round');
    if (s.b) bill.value = s.b; if (s.t) tip.value = s.t;
    const ppl = stepper($('#ppl'), 1, 50, run); if (s.n) ppl.set(+s.n);
    function chips() { $$('[data-tip]').forEach(c => c.setAttribute('aria-pressed', c.dataset.tip === String(N(tip)))); }
    function run() {
      chips();
      const b = N(bill), t = N(tip) || 0, n = ppl.get();
      if (isNaN(b) || !b) return hide();
      if (t < 0 || t > 100) return bad('Enter a tip between 0 and 100%.');
      const tipAmt = b * t / 100, total = b + tipAmt, each = total / n, up = Math.ceil(each);
      const lines = [['Bill', money(b)], [`Tip (${t}%)`, money(tipAmt)], ['Total with tip', money(total), true]];
      if (round.checked && n > 1) lines.push(['Rounded up, each pays', money(up)], ['Extra for the tip jar', money(up * n - total)]);
      set(null, money(round.checked ? up : each), n > 1 ? `each, for ${n} people` : 'to pay', lines,
        `Bill ${money(b)} + ${t}% tip = ${money(total)}${n > 1 ? `, ${money(round.checked ? up : each)} each for ${n} people` : ''}`);
      saveState({b, t, n: n === 2 ? '' : n});
    }
    curSeg(run);
    [bill, tip, round].forEach(e => e.addEventListener('input', run));
    $$('[data-tip]').forEach(c => c.addEventListener('click', () => { tip.value = c.dataset.tip; run(); }));
    run();
  };

  C[app.dataset.calc] && C[app.dataset.calc]();
})();
