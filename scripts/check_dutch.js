// 1차·2차 정산 확인: node scripts/check_dutch.js (실패하면 assert가 멈춤)
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const ctx = vm.createContext({}); vm.runInContext(fs.readFileSync(__dirname + '/../assets/dutch.js', 'utf8'), ctx);
const go = (n, rounds, unit) => { Object.assign(ctx, {n, rounds, unit}); return JSON.parse(vm.runInContext('JSON.stringify(settle(n, rounds, unit))', ctx)); };
// 1) 설명에 실은 예: 민수 0, 지영 1, 현우 2, 수진 3
const r = go(4, [{amt: 87000, by: 0, who: [0, 1, 2, 3]}, {amt: 45000, by: 1, who: [0, 1, 2]}], 10);
assert.deepStrictEqual(r.share, [36750, 36750, 36750, 21750]);
assert.deepStrictEqual(r.sends, [{from: 2, to: 0, amt: 36750}, {from: 3, to: 0, amt: 13500}, {from: 3, to: 1, amt: 8250}]);
// 2) 한 사람이 다 냈고 모두 갔으면 나머지가 똑같이 (올림 단위)
assert.deepStrictEqual(go(3, [{amt: 10000, by: 0, who: [0, 1, 2]}], 100).sends.map(x => x.amt), [3400, 3400]);
// 3) 낸 사람이 그 자리에 없던 때, 혼자 쓴 돈
assert.deepStrictEqual(go(2, [{amt: 5000, by: 0, who: [1]}], 10).sends, [{from: 1, to: 0, amt: 5000}]);
assert.deepStrictEqual(go(2, [{amt: 5000, by: 0, who: [0]}], 10).sends, []);
// 4) 무작위 3천 번: 송금은 사람 수 - 1번 이하이고, 보내고 나면 모두 자기 몫만 냄 (올림 1원 단위 오차 안)
const rnd = k => Math.floor(Math.random() * k);
for (let t = 0; t < 3000; t++) {
  const n = 2 + rnd(10), rounds = Array.from({length: 1 + rnd(4)}, () => { const who = [...Array(n).keys()].filter(() => rnd(3)); return {amt: 1 + rnd(300000), by: rnd(n), who: who.length ? who : [0]}; });
  const x = go(n, rounds, 1), net = x.paid.slice(); x.sends.forEach(s => { net[s.from] += s.amt; net[s.to] -= s.amt; assert(s.from !== s.to && s.amt > 0); });
  assert(x.sends.length <= n - 1); net.forEach((v, i) => assert(Math.abs(v - x.share[i]) <= n, v + ' ' + x.share[i]));
}
console.log('ok');
