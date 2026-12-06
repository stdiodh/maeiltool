"""랭킹 닉네임 검사.

check(n) → (이름, None) 또는 (None, 이유). 이유는 "form"(글자·길이), "word"(욕설·비하·사칭), "contact"(연락처·광고).
shown(n) → 랭킹에 보여 줄 이름. 지금 기준에 걸리는 예전 이름은 HIDDEN으로 바꿔 보여 줌.

우회를 막으려고 이름을 몇 가지 모양으로 펴서 봅니다.
- 띄어쓰기·밑줄·숫자를 뺀 모양 (씨 발, 시1발)
- 숫자를 비슷한 영문자로 바꾼 모양 (sh1t → shit)
- 된소리·비슷한 모음을 하나로 모은 한글 모양 (씨빨·싀발 → 시발, 새애끼 → 새끼)
초성만 쓰기(ㅅㅂ), 자모 쪼개기, 특수문자 끼우기, 전각·키릴 문자 같은 닮은 글자는 한글 완성자·영문·숫자만 받는 규칙에서 먼저 걸립니다.

운영자가 따로 막을 말은 data/name_block.txt에 한 줄에 하나씩 적습니다 (scripts/names.py block 말).
"""
import pathlib, re, unicodedata

HIDDEN = "숨긴 이름"
BLOCK_FILE = pathlib.Path(__file__).resolve().parent.parent / "data" / "name_block.txt"

# 한글: 펴진 모양(된소리·비슷한 모음을 모은 것)으로 비교하므로 변형은 한 번만 적으면 됨 (씨발·씨빨·싀발 → 시발)
KO = (
    # 욕설
    "시발", "시팔", "시펄", "십팔", "십새", "쓰발", "스발", "시방새", "병신", "븅신", "빙신", "병싄", "병쉰", "등신",
    "존나", "졸라", "조낸", "개새", "개쉐", "개색", "개섀", "새퀴", "색히",
    "지랄", "염병", "엠창", "앰창", "니미", "니애미", "니엄", "느금", "느그", "쌍놈", "쌍년", "닥쳐", "꺼져", "엿먹",
    "미친", "미틴", "또라이", "돌아이", "개같", "개좆", "개소리", "호로새", "후레자", "잡놈", "화냥",
    # 성적인 말
    "섹스", "섹수", "보지", "자지", "딸딸이", "야동", "강간", "성폭", "빨통", "보빨", "꼴려", "질싸", "얼싸", "노콘", "창녀", "걸레년",
    # 비하·혐오
    "찐따", "틀딱", "급식충", "한남충", "김치녀", "된장녀", "맘충", "짱깨", "쪽바리", "깜둥", "홍어", "운지", "일베", "메갈", "워마드", "트젠",
    # 죽음·범죄
    "자살", "살인마", "자해", "필로폰",
    # 사칭
    "운영자", "운영진", "관리자", "관리인", "매일툴", "공식계정", "고객센터",
    # 광고·도박
    "카지노", "바카라", "토토사이트", "먹튀", "대출", "카톡", "오픈톡", "오픈채팅", "텔레그램",
)
# 짧아서 펴면 다른 말과 겹치는 것은 적힌 그대로만 봄 (씹 ≠ 십)
KO_EXACT = ("씨바", "쓰바", "자위", "똥남아", "새끼", "쌔끼", "섀끼", "쌔기", "새꺄", "쌔꺄", "씹", "좆", "졷", "좃", "쉑", "썅", "애미", "애비", "애자", "병자", "디엠")
# 영문 (소문자, 숫자는 비슷한 글자로 바꿔서도 비교)
EN = (
    "fuck", "fvck", "fuxk", "fck", "phuck", "shit", "sht", "bitch", "biatch", "btch", "sex", "porn", "pussy", "dick", "cunt", "whore", "slut",
    "asshole", "bastard", "nigg", "nigr", "fag", "retard", "nazi", "hitler", "dildo", "penis", "vagina", "boob", "hentai", "milf", "jizz",
    "admin", "moderator", "official", "maeiltool",
    "casino", "telegram", "kakao", "http", "www",
    # 한글 욕을 영문으로 쓴 것
    "sibal", "shibal", "ssibal", "sival", "ssiba", "c8", "byungsin", "byeongsin", "jonna", "gaesaekki", "saekki", "jiral", "michin",
    # 한영 전환 없이 친 한글 욕 (시발 → tlqkf, 개새끼 → rotorl)
    "tlqkf", "tlqk", "qudtls", "whssk", "rotorl", "torl", "wlfkf", "alcls", "tprtm", "ekrcu", "whw",
)
# 숫자를 살려서 봐야 하는 것 (18 = 욕)
NUM = re.compile(r"(시|씨|개)18|18(놈|년|새)")

CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
JUNG = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
JONG = " ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"
F_CHO = str.maketrans("ㄲㄸㅃㅆㅉ", "ㄱㄷㅂㅅㅈ")
F_JUNG = str.maketrans("ㅒㅔㅖㅙㅚㅞㅢㅟ", "ㅐㅐㅐㅐㅐㅐㅣㅣ")
F_JONG = str.maketrans("ㄲㅆ", "ㄱㅅ")
LEET = str.maketrans("013457@$8", "oieastasb")

def _jamo(ch):
    i = ord(ch) - 0xAC00
    if not 0 <= i < 11172: return None
    return CHO[i // 588], JUNG[i % 588 // 28], JONG[i % 28].strip()

def _fold(s, merge=True):
    """한글을 자모로 풀어 된소리·비슷한 모음을 모으고(merge), 늘인 소리(새애끼, 시이발)를 줄인 문자열.
    merge=False면 늘인 소리만 줄이고 글자는 그대로 둠."""
    out, prev = [], None
    for ch in s:
        j = _jamo(ch)
        if not j:
            out.append(ch); prev = None; continue
        c, v, t = j[0], j[1], j[2]
        if merge: c, v, t = c.translate(F_CHO), v.translate(F_JUNG), t.translate(F_JONG)
        if c == "ㅇ" and not t and prev and prev[1].translate(F_JUNG) == v.translate(F_JUNG) and not prev[2]:
            continue   # 시이발, 새애끼: 앞 글자의 모음을 늘인 것
        prev = (c, v, t)
        out.append(c + v + (t or "_") if merge else ch)   # 글자마다 세 칸: 낱자 비교가 글자 경계를 넘지 않음 (시바 ≠ 씹)
    return "".join(out)

KO_F = tuple(_fold(w) for w in KO)
_extra = {"m": None, "words": ()}

def _extra_words():
    try:
        m = BLOCK_FILE.stat().st_mtime
    except OSError:
        return ()
    if _extra["m"] != m:
        words = []
        for line in BLOCK_FILE.read_text(encoding="utf-8").splitlines():
            w = re.sub(r"[\s_]", "", unicodedata.normalize("NFKC", line.split("#")[0])).lower()
            if w: words.append(w)
        _extra.update(m=m, words=tuple(words))
    return _extra["words"]

def check(n):
    if not isinstance(n, str): return None, "form"
    n = re.sub(r"\s+", " ", unicodedata.normalize("NFKC", n)).strip()
    if not re.fullmatch(r"[가-힣A-Za-z0-9 _]{2,10}", n): return None, "form"
    low = n.lower()
    bare = re.sub(r"[\s_]", "", low)                  # 띄어쓰기·밑줄만 뺌
    flat = re.sub(r"[0-9]", "", bare)                 # 숫자까지 뺌 (시1발)
    leet = bare.translate(LEET)                       # 숫자를 글자로 (sh1t)
    digits = len(re.findall(r"[0-9]", n))
    if digits >= 6: return None, "contact"           # 전화번호·계좌 같은 숫자 줄
    folded = (_fold(flat), _fold(bare))
    for w in KO_F:
        if any(w in f for f in folded): return None, "word"
    plain = _fold(flat, merge=False)
    for w in KO_EXACT:
        if w in flat or w in plain: return None, "word"
    for w in EN:
        if w in flat or w in leet or w in bare: return None, "word"
    if NUM.search(bare): return None, "word"
    for w in _extra_words():
        if w in bare or w in flat or _fold(w) in folded[0]: return None, "word"
    return n, None

def clean(n):
    return check(n)[0]

def shown(n):
    return n if check(n)[0] else HIDDEN
