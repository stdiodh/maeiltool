"""사이트 목록: 어떤 페이지가 어느 묶음에, 어떤 순서로 나오는지와 '함께 쓰면 좋은 도구' 연결을 한곳에 둡니다.
새 페이지를 만들면 여기 묶음에 넣어야 홈·모음 페이지·사이트맵에 나옵니다. (GUIDE.md)"""
from config import VALUE_PAGES
from pages.calc_money import SALARY, PAYSLIP, JOBOFFER, PAYDAY, LOAN, SEVERANCE, UNEMP, RENT, YEAREND, VAT, SAVINGS
from pages.calc_life import AGE, DDAY, WAGE, PERCENT, DUTCH, UNIT, PYEONG, BMI, LEAVE, GPA, ELECTRIC, FUEL, SLEEP
from pages.tools_daily import COUNTER, DEADLINE, LADDER, SEATS, RANDOM, ROULETTE, QR, TIMER, WORLDTIME
from pages.tools_play import REACTION, TYPING, MEME
from pages.tools_file import IMAGE, RESIZE, CONVERT, PDF, PDFSPLIT, GIF, QUOTE
from pages.games import GAMES, EN_GAMES, DAILY_SET

# 묶음 (화면에 나오는 순서 그대로)
CALCS = [SALARY, PAYSLIP, JOBOFFER, PAYDAY, LOAN, SEVERANCE, UNEMP, RENT, YEAREND, VAT, SAVINGS]        # 계산기 › 돈 계산
LIFE = [AGE, DDAY, WAGE, PERCENT, DUTCH, UNIT, PYEONG, LEAVE]    # 계산기 › 날짜·생활 계산
DAILY = [COUNTER, DEADLINE, LADDER, SEATS, RANDOM]                # 도구 › 매일 쓰는 도구
PLAY = [REACTION, TYPING, MEME]                                       # 도구 › 기록 깨기·만들기
TOOLS = [IMAGE, RESIZE, CONVERT, PDF, PDFSPLIT, QUOTE, GIF]                  # 도구 › 파일 도구
# GAMES: 게임 (/games/), 순서는 pages/games.py

# 애드센스 승인 전에는 숨기는 페이지: 주소로만 열리고 목록·검색·광고에서 빠짐.
# 승인 뒤 config.VALUE_PAGES = True로 바꾸면 각 묶음 끝에 붙어 공개됨
# BMI·룰렛·QR·타이머는 어디에나 있는 흔한 도구라 검토 중에는 검색에서 뺌 (2026-12-15 설계, docs/superpowers/specs)
HIDDEN_LIFE = [GPA, ELECTRIC, FUEL, SLEEP, BMI]
HIDDEN_DAILY = [WORLDTIME, ROULETTE, QR, TIMER]
if VALUE_PAGES:
    LIFE += HIDDEN_LIFE; DAILY += HIDDEN_DAILY
    HIDDEN_LIFE, HIDDEN_DAILY = [], []

# 결과 아래 '이어서 쓰기'에 나오는 도구 3개 (slug → slug). 없으면 같은 묶음에서 고름
NEXT = {
    # 돈 계산
    "salary": ["payslip", "payday", "yearend"], "payslip": ["salary", "yearend", "payday"], "joboffer": ["salary", "severance", "leave"], "payday": ["yearend", "loan", "savings"], "yearend": ["salary", "savings", "rent"], "loan": ["rent", "salary", "percent"],
    "severance": ["unemp", "payday", "salary"], "unemp": ["severance", "leave", "payday"], "rent": ["pyeong", "loan", "percent"], "vat": ["quote", "percent", "salary"], "savings": ["loan", "salary", "percent"],
    # 날짜·생활 계산
    "age": ["dday", "reaction", "unit"], "dday": ["deadline", "age", "payday"], "wage": ["salary", "severance", "percent"],
    "percent": ["dutch", "unit", "salary"], "dutch": ["ladder", "random", "percent"], "unit": ["pyeong", "percent", "age"], "pyeong": ["rent", "unit", "loan"],
    "bmi": ["age", "dday", "unit"], "leave": ["severance", "unemp", "payday"], "gpa": ["dday", "deadline", "counter"],
    "electric": ["percent", "unit", "vat"], "fuel": ["dutch", "unit", "percent"], "sleep": ["age", "dday", "deadline"],
    # 매일 쓰는 도구
    "counter": ["deadline", "typing", "dday"], "deadline": ["dday", "typing", "reaction"], "ladder": ["seats", "random", "dutch"], "seats": ["random", "ladder", "deadline"], "random": ["seats", "ladder", "dutch"], "roulette": ["ladder", "random", "dutch"],
    "qr": ["counter", "meme", "image"], "timer": ["deadline", "typing", "reaction"], "worldtime": ["dday", "unit", "age"],
    # 기록 깨기·만들기
    "reaction": ["make10", "typing", "ladder"], "typing": ["reaction", "counter", "deadline"], "meme": ["gif", "image", "resize"],
    # 파일 도구
    "image": ["resize", "convert", "pdf"], "resize": ["image", "convert", "pdf"], "convert": ["image", "resize", "pdf"],
    "pdf": ["pdfsplit", "image", "counter"], "pdfsplit": ["pdf", "image", "convert"], "quote": ["vat", "pdf", "percent"], "gif": ["meme", "image", "resize"],
    # 게임
    "make10": ["sort", "reaction", "typing"], "sort": ["blocks", "make10", "merge"], "blocks": ["merge", "sort", "make10"],
    "merge": ["blocks", "sudoku", "make10"], "sudoku": ["nono", "make10", "merge"], "nono": ["sudoku", "make10", "sort"],
    "jamo": ["words", "make10", "typing"], "tiles": ["reaction", "make10", "match"],
}

# 홈 검색에서 도구 이름 말고 사람들이 실제로 치는 말 (예: 휴가 → 연차)
KW = {"payday": "월급날 월급 디데이 급여일 첫 월급 월급 언제 퇴사 퇴직금 연차", "deadline": "과제 마감 리포트 레포트 자소서 시험 공부 계획 플래너 하루 분량 공부 계획표 벼락치기", "image": "사진 용량 줄이기 사진 압축 이미지 압축 heic 아이폰 사진 용량 webp 변환 첨부 용량", "pdf": "pdf 병합 사진 pdf 변환 jpg pdf 이미지 pdf 만들기 서류 제출", "resize": "사진 자르기 이미지 크기 조절 픽셀 리사이즈 증명사진 크기 프로필 사진 썸네일 크롭",
      "convert": "heic jpg 변환 아이폰 사진 변환 png jpg webp 확장자 바꾸기", "pdfsplit": "pdf 분할 pdf 페이지 삭제 pdf 쪽 추출 pdf 자르기",
      "electric": "전기세 누진제 한전 kwh", "fuel": "기름값 유류비 연비 휘발유 경유", "worldtime": "시차 해외 시간 미국 시간 서머타임", "sleep": "수면 주기 잠 기상 시간",
      "gpa": "학점 평점 대학교 성적", "yearend": "연말정산 환급 13월의 월급 세금 소득공제 세액공제 원천징수", "leave": "휴가 월차 연차수당", "vat": "부가가치세 세금계산서 공급가액 vat", "quote": "견적서 양식 견적서 만들기 거래명세서 양식 거래명세표 납품서 청구서 인보이스 invoice", "savings": "이자율 금리 예금 적금 만기 저축 이자",
      "salary": "월급 세후 4대보험 연봉", "joboffer": "이직 연봉 협상 처우 협의 오퍼 연봉 비교 퇴직금 포함 연봉", "payslip": "급여명세서 월급명세서 공제 내역 4대보험 확인 소득세 확인 원천징수", "wage": "알바 월급 최저임금 최저시급 시급", "bmi": "비만도 몸무게 키 체중 다이어트",
      "roulette": "돌림판 점심 메뉴 추첨 벌칙", "ladder": "내기 순서 당번", "seats": "자리바꾸기 자리 뽑기 자리배치 교실 짝 바꾸기 좌석 배치 선생님 학교", "random": "추첨 제비뽑기 로또 번호 경품 팀 나누기 팀짜기 편 가르기 편나누기 5대5 내전",
      "dday": "디데이 기념일 100일 날짜 며칠", "age": "나이 생일 띠 몇살", "severance": "퇴사 퇴직 퇴직소득세 세후 퇴직금 실수령", "unemp": "실업급여 구직급여 퇴사 권고사직 계약만료 고용보험 이직확인서 실업 급여", "loan": "대출 이자율 금리 주택담보 원리금",
      "rent": "월세 전세 보증금", "dutch": "n빵 엔빵 정산 회식 모임 정산 1차 2차", "counter": "자소서 글자 수 바이트", "timer": "알람 스톱워치 뽀모도로",
      "unit": "단위 인치 센치 파운드", "pyeong": "제곱미터 평수 아파트", "percent": "할인 퍼센트 비율 증가율",
      "make10": "게임 미니게임 숫자 퍼즐 덧셈 두뇌 심심풀이 사과게임 사과 게임 합 10",
      "sort": "물 정렬 볼 소트 공 정렬 워터 소트 색깔 퍼즐", "blocks": "블록 퍼즐 블록 맞추기 줄 지우기",
      "merge": "2048 숫자 퍼즐 합치기", "sudoku": "수도쿠 넘버 플레이스 숫자 퍼즐", "nono": "노노그램 일러스트 로직 그림 로직",
      "onestroke": "한 붓 그리기 원 라인 선 잇기", "match": "메모리 게임 카드 뒤집기 같은 그림 찾기 기억력", "words": "낱말 찾기 워드 서치 단어 퍼즐", "jamo": "단어 맞추기 낱말 맞추기 자음 모음 한글 단어 게임 오늘의 단어",
      "tiles": "타일 게임 터치 게임 손가락 순발력 빠르게 누르기 검은 칸 미니게임"}
