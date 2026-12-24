"""오늘의 도전: 매일 새 판이 나오는 게임 목록과 하루 3개 고르기, 도장 칭호.
순서가 중요합니다. 화면(pages/games.py DAILY_SET → site.js)과 서버(api/ranking.py 도장 확인)가 같은 순서로 같은 3개를 고릅니다"""
import datetime

KEYS = ["make10", "sudoku", "sort", "blocks", "merge", "nono", "stroke", "match", "words-ko", "typing", "reaction"]

# 도장 수에 따른 칭호 (site.js TITLES와 같게). 배지 단계 = 이 목록에서 몇 번째인지 (첫 도장은 배지 없음)
TIERS = [3, 7, 14, 30, 100]
FLAME = 14   # 희귀 칭호 '꺼지지 않는 불꽃': 하루도 빠짐없이 이어 받은 도장 날 수

def picks(day):
    """YYYYMMDD(한국 날짜) → 그날의 3개. site.js: (dnum(kday) * 3 + i) % N"""
    d = (datetime.date(int(day[:4]), int(day[4:6]), int(day[6:])) - datetime.date(1970, 1, 1)).days
    return [KEYS[(d * 3 + i) % len(KEYS)] for i in range(3)]

def matches(key, g):
    """랭킹 기록 이름(scores.g)이 도전 게임 key에 해당하는지 (스도쿠는 난이도별, 단어 찾기·타자는 한/영)"""
    if key == "sudoku": return g.startswith("sudoku-")
    if key == "words-ko": return g in ("words-ko", "words-en")
    if key == "typing": return g in ("typing-ko", "typing-en")
    return g == key

def tier(n):
    return sum(1 for t in TIERS if (n or 0) >= t)
