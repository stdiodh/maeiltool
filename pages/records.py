"""게임 주간 기록 쪽 (/games/<이름>/records/): 랭킹 DB를 읽기만 해서 지난 7일을 모음."""
import datetime, pathlib, sqlite3
from html import escape as esc

ROOT = pathlib.Path(__file__).resolve().parent.parent

# 오늘의 판 주간 기록 쪽. asc=True면 시간(초)이 짧을수록 좋은 게임. how: '이렇게 셉니다'의 게임별 줄
RECORD_GAMES = [
    dict(g="make10", path="/games/make-10/", name="10 만들기", asc=False,
         how="점수는 서버가 움직임 기록으로 다시 계산해 확인한 값입니다. 다 지우면 남은 시간(초)이 보너스로 더해집니다."),
    dict(g="blocks", path="/games/blocks/", name="블록 채우기", asc=False,
         how="점수는 서버가 놓은 순서를 처음부터 다시 두어 계산한 값입니다."),
    dict(g="merge", path="/games/merge/", name="숫자 합치기", asc=False,
         how="점수는 서버가 민 방향 기록을 처음부터 다시 두어 계산한 값입니다."),
    dict(g="nono", path="/games/nonogram/", name="네모 로직", asc=True,
         how="기록은 푼 시간이고, 칸을 잘못 칠한 실수 1번마다 20초가 더해집니다. 서버가 답과 칠한 기록을 확인합니다."),
    dict(g="stroke", path="/games/one-stroke/", name="한붓그리기", asc=True,
         how="기록은 오늘의 세 판을 모두 푼 시간을 합친 값입니다. 서버가 그은 길이 맞는지 확인합니다."),
    dict(g="words-ko", path="/games/word-search/", name="단어 찾기", asc=True,
         how="기록은 오늘의 낱말을 모두 찾은 시간입니다. 서버가 찾은 낱말이 맞는지 확인합니다."),
]

def game_records(G, NOW):
    """오늘의 판 주간 기록: 서버 랭킹 DB(data/games.db, 최근 30일)를 읽기 전용으로 모아 지난 7일 통계.
    참여가 적은 주(30명 미만)에는 검색에서 빼 둠 (얇은 쪽을 검색에 내지 않게)"""
    db = ROOT / "data" / "games.db"
    g, asc = G["g"], G["asc"]
    days = [(NOW - datetime.timedelta(days=k)).strftime("%Y%m%d") for k in range(7)]
    rows = []
    if db.exists():
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        for d in days:
            n, avg, top = c.execute(f"SELECT COUNT(*), AVG(score), {'MIN' if asc else 'MAX'}(score) FROM scores WHERE g=? AND day=?", (g, d)).fetchone()
            first = c.execute(f"SELECT name FROM scores WHERE g=? AND day=? ORDER BY score {'ASC' if asc else 'DESC'}, t ASC LIMIT 1", (g, d)).fetchone()
            rows.append((d, n, avg, top, first[0] if first else ""))
        c.close()
    else:
        rows = [(d, 0, None, None, "") for d in days]
    total = sum(r[1] for r in rows)
    played = [r for r in rows if r[1]]
    fd = lambda d: f"{int(d[4:6])}월 {int(d[6:])}일"
    fv = (lambda v: f"{int(v) // 60}분 {int(v) % 60:02d}초") if asc else (lambda v: f"{v:.1f}점" if v % 1 else f"{int(v)}점")
    trs = "".join(f'<tr><td>{fd(d)}</td><td>{n}명</td><td>{fv(a) if n else "-"}</td><td>{fv(t) if n else "-"}</td><td>{esc(nm) if n else "-"}</td></tr>' for d, n, a, t, nm in rows)
    if played:
        best = (min if asc else max)(played, key=lambda r: r[3]); hard = (max if asc else min)(played, key=lambda r: r[2])
        summary = (f'<ul><li>지난 7일 동안 <b>{total}명</b>이 오늘의 판을 끝냈습니다.</li>'
                   f'<li>가장 {"빠른 기록" if asc else "높은 점수"}: <b>{fv(best[3])}</b> ({fd(best[0])}, {esc(best[4])})</li>'
                   + (f'<li>평균 {"기록이 가장 길었던" if asc else "점수가 가장 낮았던"} 판: <b>{fd(hard[0])}</b> (평균 {fv(hard[2])}). 이날 판이 가장 어려웠던 셈입니다.</li>' if len(played) > 1 else "") + '</ul>')
    else:
        summary = "<p>지난 7일 동안 끝낸 오늘의 판이 아직 없습니다. 오늘의 판을 끝내면 여기에 기록됩니다.</p>"
    word = "기록" if asc else "점수"
    body = (f'<div class="prose card"><p>매일 자정(한국 시간)에 모두에게 같은 판이 나오는 <a href="{G["path"]}">{G["name"]}</a> 오늘의 판의 지난 7일 기록입니다. '
            f'매일 아침 랭킹 서버의 기록으로 새로 만듭니다.</p>{summary}'
            f'<h2>날짜별 기록</h2><div class="tscroll"><table><tr><th>날짜</th><th>참여</th><th>평균</th><th>{"최고 기록" if asc else "최고"}</th><th>1위</th></tr>{trs}</table></div>'
            f'<h2>이렇게 셉니다</h2><ul><li>기기 하나당 하루 한 기록(그날 가장 좋은 {word})만 셉니다. 연습 판은 넣지 않습니다.</li>'
            f'<li>{G["how"]}</li>'
            '<li>닉네임은 랭킹에 올릴 때 직접 정한 이름이며, 그 밖의 정보는 모으지 않습니다. 랭킹은 30일이 지나면 지웁니다.</li></ul>'
            f'<p class="note">마지막 갱신: {NOW.year}년 {NOW.month}월 {NOW.day}일</p></div>')
    return dict(path=G["path"] + "records/", h1=f'{G["name"]} 주간 기록',
                title=f'{G["name"]} 주간 기록 – 지난 7일 오늘의 판 평균·{"최고 기록" if asc else "최고 점수"}',
                desc=f'{G["name"]} 오늘의 판을 지난 7일 동안 몇 명이 끝냈는지, 날짜별 평균과 {"가장 빠른 기록" if asc else "최고 점수"}, 가장 어려웠던 판을 매일 아침 새로 모아 보여 줍니다.',
                body=body, crumbs=[("/", "홈"), ("/games/", "게임"), (G["path"], G["name"])], section="/games/", noindex=total < 30)
