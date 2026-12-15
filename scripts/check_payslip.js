// 월급 명세서 검사기 계산 확인: node scripts/check_payslip.js (실패하면 assert가 멈춤)
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const ctx = {window: {TAXTABLE: JSON.parse(fs.readFileSync(__dirname + '/../data/taxtable.json'))},
  T: {comma: n => Math.round(n).toLocaleString('ko-KR')}, console};
vm.createContext(ctx);
for (const f of ['salarycalc.js', 'payslip.js']) vm.runInContext(fs.readFileSync(__dirname + '/../assets/' + f, 'utf8'), ctx);
const run = (code) => vm.runInContext(code, ctx);
run('R = RATES[2026]');
const law = run('salary({monthly: 3500000, nontax: 200000, fam: 1, kids: 0})');
console.log('월 350만·비과세 20만·1명 2026:', law);
const slip = o => Object.assign({pension: law.pension, health: law.health, ltc: law.ltc, employ: law.employ, tax: law.tax, local: law.local}, o);
const chk = (s, opt) => run(`checkSlip(${JSON.stringify(Object.assign({pay: 3500000, nontax: 200000, fam: 1, kids: 0}, opt))}, ${JSON.stringify(s)})`).rows;
// 1) 명세서가 법정값과 같으면 모두 맞음, 원 단위 끝수(+7원)도 맞음
assert(chk(slip({})).every(r => r.ok));
assert(chk(slip({health: law.health + 7})).find(r => r.key === 'health').ok);
// 2) 소득세 120% 선택
const t120 = Math.floor(law.tax * 1.2 / 10) * 10;
let r = chk(slip({tax: t120, local: Math.floor(t120 * 0.1 / 10) * 10}));
assert(/120%/.test(r.find(x => x.key === 'tax').why), r.find(x => x.key === 'tax').why);
assert(/10%로는 맞습니다/.test(r.find(x => x.key === 'local').why));
// 3) 회사에 부양가족 2명으로 신고
const t2 = run('incomeTaxMonthly(3300000, 2, 0)');
r = chk(slip({tax: t2, local: Math.floor(t2 * 0.1 / 10) * 10}));
assert(/부양가족 2명/.test(r.find(x => x.key === 'tax').why), r.find(x => x.key === 'tax').why);
// 4) 식대를 과세로 처리 (비과세 없이 계산)
const all = run('salary({monthly: 3500000, nontax: 0, fam: 1, kids: 0})');
r = chk(slip({employ: all.employ}));
assert(/비과세/.test(r.find(x => x.key === 'employ').why));
// 5) 빈 줄은 비교에서 빠짐
r = chk({pension: law.pension, health: null, ltc: null, employ: null, tax: null, local: null});
assert(r.filter(x => x.slip != null).length === 1);
console.log('120%:', t120, '가족2명:', t2, '비과세 없이 고용보험:', all.employ);
console.log('모든 확인 통과');
