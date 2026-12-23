// 자리 바꾸기 확인: node scripts/check_seats.js (실패하면 assert가 멈춤)
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const ctx = vm.createContext({}); vm.runInContext(fs.readFileSync(__dirname + '/../assets/seats.js', 'utf8'), ctx);
const run = c => vm.runInContext(c, ctx), rnd = n => Math.floor(Math.random() * n);
Object.assign(ctx, {rnd});
const names = Array.from({length: 27}, (_, i) => '학생' + i), base = {names, cols: 6, pair: true, front: [], apart: [], last: new Set()};
const go = o => { ctx.o = {...base, ...o}; return run('seatDraw(o, rnd)'); };
// 1) 모두 한 번씩, 빈자리는 맨 뒤
let r = go({});
assert.deepStrictEqual([...r.seats].filter(x => x >= 0).sort((a, b) => a - b), names.map((_, i) => i));
assert(r.seats.slice(27).every(x => x === -1) && r.seats.length === 30);
// 2) 조건: 앞자리 5명, 떨어뜨리기 4쌍, 지난번 짝 13쌍을 200번 모두 지킴
const last = new Set(Array.from({length: 13}, (_, i) => run(`pairKey('학생${i * 2}', '학생${i * 2 + 1}')`)));
for (let i = 0; i < 200; i++) assert.strictEqual(go({front: [0, 1, 2, 3, 4], apart: [[0, 1], [2, 3], [5, 6], [7, 8]], last}).bad.cost, 0);
// 3) 지킬 수 없는 조건은 숨기지 않고 알림
assert.strictEqual(go({names: ['가', '나'], cols: 2, apart: [[0, 1]]}).bad.apart.length, 1);
assert.strictEqual(go({names: names.slice(0, 6), cols: 1, pair: false, front: [0, 1, 2]}).bad.front.length, 1);
// 4) 짝: 6칸이면 (0,1)(2,3)(4,5), 5칸이면 마지막 칸은 혼자
assert.deepStrictEqual([run('seatMate(0,6,true)'), run('seatMate(5,6,true)'), run('seatMate(4,5,true)'), run('seatMate(5,5,true)')], [1, 4, -1, 6]);
// 5) 조건이 없으면 누구나 어느 자리든 같은 확률 (12명, 6만 번, 기대 5,000번에서 ±6%)
const cnt = Array(12).fill(0); for (let i = 0; i < 60000; i++) cnt[go({names: names.slice(0, 12)}).seats.indexOf(0)]++;
assert(cnt.every(c => Math.abs(c - 5000) < 300), cnt.join());
// 6) 깨진 링크는 거절
for (const v of ['null', '[]', '[99,1,["가","나"],""]', '[2,1,["가",3],""]', '[3,1,["가","나"],""]']) assert.strictEqual(run(`seatUnpack(${v})`), null);
assert(run('seatUnpack([2,1,["가","나"],""])'));
console.log('ok', cnt.join());
