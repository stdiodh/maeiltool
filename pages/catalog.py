"""사이트 목록: 어떤 페이지가 어느 묶음에, 어떤 순서로 나오는지와 '함께 쓰면 좋은 도구' 연결을 한곳에 둡니다.
새 페이지를 만들면 여기 묶음에 넣어야 홈·모음 페이지·사이트맵에 나옵니다. (GUIDE.md)"""
from config import VALUE_PAGES
from pages.calc_money import SALARY, LOAN, SEVERANCE, RENT, YEAREND, VAT, SAVINGS
from pages.calc_life import AGE, DDAY, WAGE, PERCENT, DUTCH, UNIT, PYEONG, BMI, LEAVE, GPA, ELECTRIC, FUEL, SLEEP
from pages.tools_daily import COUNTER, LADDER, RANDOM, ROULETTE, QR, TIMER, WORLDTIME
from pages.tools_play import REACTION, TYPING, MEME
from pages.tools_file import IMAGE, RESIZE, CONVERT, PDF, PDFSPLIT, GIF
from pages.games import GAMES, EN_GAMES, DAILY_SET

# 묶음 (화면에 나오는 순서 그대로)
CALCS = [SALARY, LOAN, SEVERANCE, RENT, YEAREND, VAT, SAVINGS]        # 계산기 › 돈 계산
LIFE = [AGE, DDAY, WAGE, PERCENT, DUTCH, UNIT, PYEONG, BMI, LEAVE]    # 계산기 › 날짜·생활 계산
DAILY = [COUNTER, LADDER, RANDOM, ROULETTE, QR, TIMER]                # 도구 › 매일 쓰는 도구
PLAY = [REACTION, TYPING, MEME]                                       # 도구 › 기록 깨기·만들기
TOOLS = [IMAGE, RESIZE, CONVERT, PDF, PDFSPLIT, GIF]                  # 도구 › 파일 도구
# GAMES: 게임 (/games/), 순서는 pages/games.py

# 애드센스 승인 전에는 숨기는 페이지: 주소로만 열리고 목록·검색·광고에서 빠짐.
# 승인 뒤 config.VALUE_PAGES = True로 바꾸면 각 묶음 끝에 붙어 공개됨
HIDDEN_LIFE = [GPA, ELECTRIC, FUEL, SLEEP]
HIDDEN_DAILY = [WORLDTIME]
if VALUE_PAGES:
    LIFE += HIDDEN_LIFE; DAILY += HIDDEN_DAILY
    HIDDEN_LIFE, HIDDEN_DAILY = [], []

# 결과 아래 '이어서 쓰기'에 나오는 도구 3개 (slug → slug). 없으면 같은 묶음에서 고름
NEXT = {
    # 돈 계산
    "salary": ["yearend", "loan", "severance"], "yearend": ["salary", "savings", "rent"], "loan": ["rent", "salary", "percent"],
    "severance": ["salary", "dday", "wage"], "rent": ["pyeong", "loan", "percent"], "vat": ["percent", "salary", "dutch"], "savings": ["loan", "salary", "percent"],
    # 날짜·생활 계산
    "age": ["dday", "reaction", "unit"], "dday": ["age", "timer", "counter"], "wage": ["salary", "severance", "percent"],
    "percent": ["dutch", "unit", "salary"], "dutch": ["ladder", "random", "percent"], "unit": ["pyeong", "percent", "age"], "pyeong": ["rent", "unit", "loan"],
    "bmi": ["age", "dday", "unit"], "leave": ["wage", "severance", "dday"], "gpa": ["dday", "timer", "counter"],
    "electric": ["percent", "unit", "vat"], "fuel": ["dutch", "unit", "percent"], "sleep": ["timer", "age", "bmi"],
    # 매일 쓰는 도구
    "counter": ["typing", "qr", "dday"], "ladder": ["random", "dutch", "reaction"], "random": ["ladder", "reaction", "dutch"], "roulette": ["ladder", "random", "dutch"],
    "qr": ["counter", "meme", "image"], "timer": ["typing", "reaction", "dday"], "worldtime": ["timer", "dday", "unit"],
    # 기록 깨기·만들기
    "reaction": ["make10", "typing", "ladder"], "typing": ["reaction", "counter", "timer"], "meme": ["gif", "image", "qr"],
    # 파일 도구
    "image": ["resize", "convert", "pdf"], "resize": ["image", "convert", "pdf"], "convert": ["image", "resize", "pdf"],
    "pdf": ["pdfsplit", "image", "counter"], "pdfsplit": ["pdf", "image", "convert"], "gif": ["meme", "image", "timer"],
    # 게임
    "make10": ["sort", "reaction", "typing"], "sort": ["blocks", "make10", "roulette"], "blocks": ["merge", "sort", "make10"],
    "merge": ["blocks", "sudoku", "make10"], "sudoku": ["nono", "make10", "merge"], "nono": ["sudoku", "make10", "sort"],
}
