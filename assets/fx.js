// 환율 변환기: 외화 ↔ 원화 (페이지에 박힌 오늘 환율 사용)
(function(){
  const {$, num, comma, kor} = T;
  const box = $('#fx'); if (!box) return;
  const rate = +box.dataset.rate, per = +box.dataset.per, dec = +box.dataset.dec;   // per: 100엔처럼 단위
  const a = $('#fa'), k = $('#fk');
  const fmtF = v => v.toLocaleString('ko-KR', {maximumFractionDigits: dec});
  const clean = el => { const raw = el.value.replace(/[^\d.]/g, ''); return raw; };
  a.addEventListener('input', () => {
    const raw = clean(a); a.value = raw === '' ? '' : raw.endsWith('.') ? fmtF(+raw.slice(0, -1)) + '.' : fmtF(+raw);
    k.value = raw ? comma(+raw * rate / per) : ''; hint();
  });
  k.addEventListener('input', () => {
    const raw = clean(k).replace(/\./g, ''); k.value = raw ? comma(+raw) : '';
    a.value = raw ? fmtF(+raw / rate * per) : ''; hint();
  });
  function hint() { const v = num(k); $('#fkh').textContent = v >= 1e4 ? kor(v) : ''; }
  document.querySelectorAll('[data-fa]').forEach(b => b.addEventListener('click', () => { a.value = b.dataset.fa; a.dispatchEvent(new Event('input')); }));
  a.dispatchEvent(new Event('input'));
})();
