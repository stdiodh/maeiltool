// 단위 변환: 값 하나를 넣으면 같은 종류의 모든 단위로 바로 보여 줌
(function(){
  const {$, seg, L, saveState, loadState} = T;
  // [이름, 영어 이름, 기준 단위로 바꾸는 배수, 'ko' = 한국에서만 쓰는 단위(영문 페이지에서는 숨김)]
  const U = {
    len: [['밀리미터 mm', 'millimeter mm', 1e-3], ['센티미터 cm', 'centimeter cm', 1e-2], ['미터 m', 'meter m', 1], ['킬로미터 km', 'kilometer km', 1e3],
          ['인치 in', 'inch in', 0.0254], ['피트 ft', 'foot ft', 0.3048], ['야드 yd', 'yard yd', 0.9144], ['마일 mi', 'mile mi', 1609.344], ['자 (尺)', 'ja (Korean)', 10 / 33, 'ko']],
    wt: [['밀리그램 mg', 'milligram mg', 1e-6], ['그램 g', 'gram g', 1e-3], ['킬로그램 kg', 'kilogram kg', 1], ['톤 t', 'tonne t', 1e3],
         ['온스 oz', 'ounce oz', 0.028349523125], ['파운드 lb', 'pound lb', 0.45359237], ['근 (600g)', 'geun (600g)', 0.6, 'ko'], ['돈 (3.75g)', 'don (3.75g)', 0.00375, 'ko']],
    area: [['제곱미터 ㎡', 'square meter ㎡', 1], ['평', 'pyeong', 400 / 121, 'ko'], ['제곱피트 ft²', 'square foot ft²', 0.09290304], ['에이커 ac', 'acre', 4046.8564224],
           ['헥타르 ha', 'hectare ha', 1e4], ['제곱킬로미터 ㎢', 'square km ㎢', 1e6]],
    vol: [['밀리리터 mL', 'milliliter mL', 1e-3], ['리터 L', 'liter L', 1], ['세제곱미터 ㎥', 'cubic meter ㎥', 1e3], ['컵 (200mL)', 'cup (KR 200mL)', 0.2, 'ko'],
          ['미국 갤런 gal', 'US gallon', 3.785411784], ['미국 액량 온스 fl oz', 'US fl oz', 0.0295735295625], ['되 (1.8L)', 'doe (1.8L)', 1.8, 'ko']],
    temp: [['섭씨 ℃', 'Celsius ℃', 'c'], ['화씨 ℉', 'Fahrenheit ℉', 'f'], ['켈빈 K', 'Kelvin K', 'k']],
    speed: [['km/h', 'km/h', 1 / 3.6], ['m/s', 'm/s', 1], ['mph', 'mph', 0.44704], ['노트 kn', 'knot kn', 1852 / 3600]],
    data: [['바이트 B', 'byte B', 1], ['킬로바이트 KB', 'kilobyte KB', 1024], ['메가바이트 MB', 'megabyte MB', 1024 ** 2], ['기가바이트 GB', 'gigabyte GB', 1024 ** 3], ['테라바이트 TB', 'terabyte TB', 1024 ** 4]],
  };
  if (L(0, 1)) for (const k in U) U[k] = U[k].filter(u => u[3] !== 'ko');
  const box = $('#unit-app'), fixed = box.dataset.cat, val = $('#val'), from = $('#from'), list = $('#conv');
  const s = loadState();
  const cat = fixed ? {get: () => fixed} : seg($('#cat'), () => { fill(); run(); });
  if (!fixed && s.c && U[s.c]) cat.set(s.c);
  const name = u => L(u[0], u[1]);
  function fill(sel) {
    from.innerHTML = U[cat.get()].map((u, i) => `<option value="${i}">${name(u)}</option>`).join('');
    from.value = sel ?? (cat.get() === 'temp' ? 0 : cat.get() === 'area' ? (box.dataset.from || 1) : Math.min(2, U[cat.get()].length - 1));
  }
  fill(s.f);
  if (s.v) val.value = s.v;
  const toC = (v, t) => t === 'c' ? v : t === 'f' ? (v - 32) * 5 / 9 : v - 273.15;
  const fromC = (c, t) => t === 'c' ? c : t === 'f' ? c * 9 / 5 + 32 : c + 273.15;
  const fmt = v => {
    if (!isFinite(v)) return '-';
    const a = Math.abs(v);
    if (a !== 0 && (a < 1e-9 || a >= 1e15)) return v.toExponential(4);
    if (a !== 0 && a < 1e-4) return v.toLocaleString(L('ko-KR', 'en-US'), {maximumSignificantDigits: 4});
    return (+v.toPrecision(8)).toLocaleString(L('ko-KR', 'en-US'), {maximumFractionDigits: 6});
  };
  function run() {
    const v = parseFloat(val.value.replace(/,/g, '')), us = U[cat.get()], src = us[+from.value];
    if (!isFinite(v)) { list.innerHTML = ''; return; }
    const base = typeof src[2] === 'string' ? toC(v, src[2]) : v * src[2];
    list.innerHTML = us.map((u, i) => {
      const r = typeof u[2] === 'string' ? fromC(base, u[2]) : base / u[2];
      return `<li${i === +from.value ? ' style="font-weight:700"' : ''}><span>${name(u)}</span><span>${fmt(r)}</span></li>`;
    }).join('');
    if (!fixed) saveState({c: cat.get(), v: val.value, f: from.value});
  }
  val.addEventListener('input', run); from.addEventListener('change', run);
  run();
})();
