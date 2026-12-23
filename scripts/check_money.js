// 퇴직금 세금·실업급여 계산 확인: node scripts/check_money.js (실패하면 assert가 멈춤)
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const ctx = vm.createContext({console});
for (const f of ['severance.js', 'unemp.js']) vm.runInContext(fs.readFileSync(__dirname + '/../assets/' + f, 'utf8'), ctx);
const run = c => vm.runInContext(c, ctx), day = s => new Date(s + 'T00:00:00Z');
Object.assign(ctx, {day});
// 1) 국세청 계산 사례: 근속 20년, 퇴직급여 1억 원 → 산출세액 112만 원
let r = run('retireTax(1e8, 20)');
assert.deepStrictEqual([r.yd, r.conv, r.base, r.tax, r.local], [4e7, 36e6, 112e5, 1120000, 112000]);
// 2) 손으로 계산: 3년, 900만 원 → 공제 300만, 환산 2,400만, 공제 1,760만, 과표 640만 × 6% ÷ 12 × 3 = 96,000원
assert.strictEqual(run('retireTax(9e6, 3)').tax, 96000);
assert.strictEqual(run('retireTax(9e5, 1)').tax, 0);   // 공제보다 적은 퇴직금은 세금 없음
// 3) 구간 표가 경계에서 이어지는지
for (const t of ['RT_YEARS', 'RT_PAY']) run(`${t}.slice(0, -1).forEach((r, i) => { const v = r[1] + (r[0] - r[2]) * r[3], n = ${t}[i + 1]; if (Math.abs(v - n[1]) > 1 || n[2] !== r[0]) throw Error('${t} ' + i); })`);
run(`RT_RATE.slice(0, -1).forEach((r, i) => { const n = RT_RATE[i + 1]; if (Math.abs(r[0] * r[1] - r[2] - (r[0] * n[1] - n[2])) > 1) throw Error('RT_RATE ' + i); })`);
// 4) 근속연수: 딱 3년은 3, 하루 넘으면 4
assert.strictEqual(run("serviceYears(day('2023-03-02'), day('2026-03-02'))"), 3);
assert.strictEqual(run("serviceYears(day('2023-03-02'), day('2026-03-03'))"), 4);
assert.strictEqual(run("serviceYears(day('2025-01-02'), day('2025-06-01'))"), 1);
// 5) 실업급여: 2026 하한 66,048 상한 68,100, 2027 하한 68,480 (상한 개정 전이라 하한이 더 큼)
const d = (p, h, y) => run(`ubDaily(${p}, 92, ${h}, ${y})`);
assert.deepStrictEqual([d(2e6, 40, 2026).daily, d(1e7, 40, 2026).daily, d(1e7, 40, 2027).daily], [66048, 68100, 68480]);
assert.deepStrictEqual([d(2e6, 40, 2026).kind, d(1e7, 40, 2026).kind, d(1e7, 40, 2027).kind], ['min', 'cap', 'min']);
assert.strictEqual(d(3420000, 40, 2026).daily, Math.floor(3420000 * 3 / 92 * .6));   // 그 사이는 평균임금의 60%
assert.strictEqual(d(1e6, 20, 2027).daily, 34240);   // 주 20시간 = 하루 4시간
assert.strictEqual(d(3e5, 12, 2027).daily, 17120);   // 주 15시간 미만은 주휴 없이 12 ÷ 48 × 8 = 2시간
// 6) 늦어도 신청할 날: 신청일부터 대기 7일 + 150일이 수급기간 마지막 날에 끝남
const l = run("ubLastApply(day('2026-12-31'), 150)");
assert.strictEqual(l.end.toISOString().slice(0, 10), '2027-12-31');
assert.strictEqual((l.end - l.apply) / 864e5 + 1, 157);
assert.strictEqual(run("ubLastApply(day('2028-02-29'), 120)").end.toISOString().slice(0, 10), '2029-02-28');
console.log('ok');
