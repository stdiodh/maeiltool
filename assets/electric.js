// 전기요금(주택용) 계산: 누진 3단계 + 하계·동계 1,000kWh 초과(슈퍼유저), 기후환경·연료비조정요금, 부가세, 전력기금
// 기준: 한전 주택용 전력 요금 (2023.5.16 이후 단가), 기후환경요금 9.0원/kWh, 연료비조정요금 +5.0원/kWh (2026년 4분기)
(function(){
  const {$, seg, comma, saveState, loadState} = T;
  const R = {
    lo: {base: [910, 1600, 7300], rate: [120.0, 214.6, 307.3], sup: 736.2},
    hi: {base: [730, 1260, 6060], rate: [105.0, 174.0, 242.3], sup: 601.3},
  };
  const CLIMATE = 9.0, FUEL = 5.0;
  const s = loadState(), kwh = $('#kwh');
  if (s.k) kwh.value = s.k;
  const mon = new Date().getMonth() + 1, nowSeason = mon === 7 || mon === 8 ? 'sum' : mon === 12 || mon <= 2 ? 'win' : 'etc';
  const season = seg($('#season'), run), volt = seg($('#volt'), run);
  season.set(s.s || nowSeason); if (s.v) volt.set(s.v);
  const won = v => comma(v) + '원';
  // 사용량 u에 대한 청구 금액과 내역
  function bill(u, sea, v) {
    const r = R[v], edge = sea === 'sum' ? [300, 450] : [200, 400];
    const tier = u <= edge[0] ? 0 : u <= edge[1] ? 1 : 2;
    const base = r.base[tier];
    const parts = [Math.min(u, edge[0]), Math.max(0, Math.min(u, edge[1]) - edge[0]), Math.max(0, u - edge[1])];
    let energy = parts[0] * r.rate[0] + parts[1] * r.rate[1] + parts[2] * r.rate[2];
    const sup = sea !== 'etc' && u > 1000 ? u - 1000 : 0;
    if (sup) energy += sup * (r.sup - r.rate[2]);   // 1,000kWh 넘는 몫은 3단계 대신 슈퍼유저 단가
    energy = Math.floor(energy);
    const clim = Math.floor(u * CLIMATE), fuel = Math.floor(u * FUEL);
    const sub = base + energy + clim + fuel;                 // 전기요금계 (원 미만 버림)
    const vat = Math.round(sub * 0.1), fund = Math.floor(sub * 0.027 / 10) * 10;   // 부가세(반올림), 전력산업기반기금 2.7% (10원 미만 버림)
    const total = Math.floor((sub + vat + fund) / 10) * 10;  // 청구액 (10원 미만 버림)
    return {tier, base, energy, clim, fuel, vat, fund, total, edge, parts, sup, r};
  }
  function run() {
    const raw = String(kwh.value).replace(/[,\s]/g, ''), u = /^\d+(\.\d+)?$/.test(raw) ? Math.round(+raw) : NaN, out = $('#out');
    if (!(u >= 0 && u <= 100000)) { out.hidden = kwh.value === ''; if (!out.hidden) { $('#big').textContent = '-'; $('#sub').textContent = '사용량은 0~100,000kWh 사이로 넣어 주세요.'; $('#lines').innerHTML = ''; } return; }
    out.hidden = false;
    const sea = season.get(), v = volt.get(), b = bill(u, sea, v);
    $('#big').textContent = won(b.total);
    const next = b.tier < 2 ? b.edge[b.tier] - u : 0;
    $('#sub').textContent = `${comma(u)}kWh · 누진 ${b.tier + 1}단계` + (next > 0 ? ` · ${comma(next)}kWh 더 쓰면 ${b.tier + 2}단계` : b.sup ? ' · 1,000kWh 초과분은 최고 단가' : '');
    const L = [['기본요금', won(b.base)],
      ['전력량요금', won(b.energy)],
      ...b.parts.map((p, i) => p ? [`　${i + 1}단계 ${comma(p)}kWh × ${b.r.rate[i]}원`, ''] : null).filter(Boolean),
      ['기후환경요금', won(b.clim)], ['연료비조정요금', won(b.fuel)], ['부가가치세 (10%)', won(b.vat)], ['전력산업기반기금 (2.7%)', won(b.fund)]];
    $('#lines').innerHTML = L.map(([k, x]) => `<div class="line"><span>${k}</span><span>${x}</span></div>`).join('');
    const more = bill(u + 50, sea, v).total - b.total;
    $('#emore').textContent = `지금보다 50kWh 더 쓰면 약 ${won(more)} 늘어납니다.`;
    saveState({k: u, s: sea === nowSeason ? '' : sea, v: v === 'lo' ? '' : v});
    $('#share').dataset.share = `전기 ${comma(u)}kWh 쓰면 약 ${won(b.total)} (주택용 ${v === 'lo' ? '저압' : '고압'})`;
  }
  kwh.addEventListener('input', run);
  document.querySelectorAll('[data-kwh]').forEach(x => x.addEventListener('click', () => { kwh.value = x.dataset.kwh; run(); }));
  run();
})();
