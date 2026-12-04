"""매일 환율을 받아 data/에 저장합니다. 출처: ExchangeRate-API 공개 API (키 없음, 하루 1회 갱신)."""
import json, urllib.request, datetime, pathlib, sys

DATA = pathlib.Path(__file__).parent / "data"
URL = "https://open.er-api.com/v6/latest/KRW"
KST = datetime.timezone(datetime.timedelta(hours=9))

def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "rates-fetcher/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        j = json.load(r)
    if j.get("result") != "success":
        sys.exit(f"환율 응답 오류: {j.get('error-type')}")
    # KRW 1원당 외화 → 외화 1단위당 원화로 뒤집기
    rates = {c: round(1 / v, 6) for c, v in j["rates"].items() if v}
    updated = datetime.datetime.fromtimestamp(j["time_last_update_unix"], KST)
    day = updated.date().isoformat()
    DATA.mkdir(exist_ok=True)
    (DATA / "rates.json").write_text(json.dumps(
        {"date": day, "updated": updated.isoformat(), "rates": rates}, ensure_ascii=False))
    hp = DATA / "history.json"
    hist = json.loads(hp.read_text()) if hp.exists() else {}
    hist[day] = rates
    hist = dict(sorted(hist.items())[-400:])
    hp.write_text(json.dumps(hist, ensure_ascii=False))
    print(f"환율 저장: {day} (USD {rates['USD']:.2f}원)")

if __name__ == "__main__":
    main()
