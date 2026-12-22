"""방문 기록 요약 (합계만 출력). python3 traffic.py [--days 7] [--file hits.jsonl]"""
import argparse, collections, datetime, json, pathlib, time

KST = datetime.timezone(datetime.timedelta(hours=9))
SEARCH = ("google.", "naver.com", "daum.net", "bing.com", "yahoo.", "duckduckgo.com", "zum.com")


def channel(r):
    if r.get("um") == "share": return "공유 링크"
    if r.get("um") == "app" or r.get("us") == "homescreen": return "홈 화면 앱"
    if r.get("us"): return "표시 링크 " + r["us"]
    host = r.get("r") or ""
    if "blog.naver.com" in host or "cafe.naver.com" in host: return host
    if any(s in host for s in SEARCH): return "검색"
    if "kakao" in host or r.get("ia") == "kakaotalk": return "카카오톡"
    return host or r.get("ia") or "출처 없음"


def entries(rows):
    """방문이 시작된 줄: 탭의 첫 쪽(l=1)이거나 그 방문자 번호의 첫 기록"""
    seen, out = set(), []
    for r in rows:
        if r["v"] not in seen or r.get("l") == 1: out.append(r)
        seen.add(r["v"])
    return out


def summary(rows, start, end):
    part = [r for r in rows if start <= r["t"] < end]
    kr = [r for r in part if r.get("c") == "KR"]
    return len({r["v"] for r in part}), len({r["v"] for r in kr}), entries(kr)


def test():
    row = lambda t, v, **k: dict(t=t, p="/", r="", v=v, c="KR") | k
    rows = [row(1, "a", l=1, r="www.google.com"), row(2, "a", l=0), row(3, "b", l=1, um="share", us="copy"), row(4, "c", c="US"), row(9, "d")]
    total, kr, ent = summary(rows, 0, 9)
    assert (total, kr) == (3, 2)
    assert [channel(r) for r in ent] == ["검색", "공유 링크"]


if __name__ == "__main__":
    test()
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--file", default=pathlib.Path(__file__).resolve().parents[3] / "logs" / "hits.jsonl")
    a = ap.parse_args()
    rows = []
    for line in open(a.file, encoding="utf-8"):
        try: rows.append(json.loads(line))
        except ValueError: pass   # 쓰는 도중 잘린 줄
    midnight = datetime.datetime.now(KST).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    span = a.days * 86400
    for name, end in (("이번", midnight), ("그 전", midnight - span)):
        total, kr, ent = summary(rows, end - span, end)
        day = lambda t: time.strftime("%m-%d", time.gmtime(t + 9 * 3600))
        print(f"\n{name} {a.days}일 ({day(end - span)}~{day(end - 1)}): 한국 방문자 {kr}, 전체 {total}, 한국 방문 시작 {len(ent)}")
        print("  통로:", ", ".join(f"{k} {n}" for k, n in collections.Counter(map(channel, ent)).most_common(8)) or "없음")
        print("  시작한 쪽:", ", ".join(f"{k} {n}" for k, n in collections.Counter(r["p"] for r in ent).most_common(8)) or "없음")
