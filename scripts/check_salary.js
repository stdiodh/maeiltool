// 화면 계산(assets/salarycalc.js)과 미리 만드는 표 계산(core/salary.py)이 같은지 확인: node scripts/check_salary.js
const fs = require('fs'), vm = require('vm'), assert = require('assert'), {execFileSync} = require('child_process');
const root = __dirname + '/..';
const ctx = vm.createContext({window: {TAXTABLE: JSON.parse(fs.readFileSync(root + '/data/taxtable.json'))}});
vm.runInContext(fs.readFileSync(root + '/assets/salarycalc.js', 'utf8'), ctx);
const cases = [];
for (const year of [2026, 2027]) for (const fam of [1, 2, 4]) for (const nontax of [0, 200000])
  for (let m = 300000; m < 1e8; m = Math.floor(m * 1.07) + 137) cases.push([m, nontax, fam, year]);
const py = JSON.parse(execFileSync('python3', ['-c', 'import json,sys; sys.path.insert(0, sys.argv[1]); from core.salary import net_pay; print(json.dumps([net_pay(*c) for c in json.load(sys.stdin)]))', root], {input: JSON.stringify(cases)}));
cases.forEach(([monthly, nontax, fam, year], i) => {
  Object.assign(ctx, {q: {monthly, nontax, fam, kids: 0}, year});
  const js = vm.runInContext('R = RATES[year]; salary(q)', ctx);
  for (const k of ['pension', 'health', 'ltc', 'employ', 'tax', 'local', 'net']) assert.strictEqual(js[k], py[i][k], `${year}년 월 ${monthly}원 비과세 ${nontax} 가족 ${fam}명 ${k}: 화면 ${js[k]}, 표 ${py[i][k]}`);
});
console.log('ok', cases.length);
