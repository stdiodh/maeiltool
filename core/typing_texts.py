"""타자 연습 '오늘의 글' (랭킹). 날마다 서버가 하나를 골라 모두에게 같은 글을 줌.
assets/typing.js의 긴 글과 같은 글이며, 글을 고치면 두 곳을 같이 고칩니다."""
KO = [
    ['봄이 오면 동네 하천을 따라 벚꽃이 핀다.', '퇴근길에 일부러 한 정거장 먼저 내려서', '꽃잎이 날리는 길을 천천히 걸어 본다.', '바쁜 하루였어도 그 십 분 동안은', '마음이 조금 느긋해지는 것을 느낀다.', '내일도 이 길로 걸어가야겠다고 생각했다.'],
    ['처음 자취를 시작했을 때는 요리가 막막했다.', '계란 프라이 하나에도 기름이 사방으로 튀었고', '밥은 늘 질거나 설익었다.', '그래도 매일 한 가지씩 해 보다 보니', '이제는 된장찌개 정도는 눈대중으로 끓인다.', '서툰 것도 반복하면 결국 손에 익는다.'],
    ['회의 시간을 줄이려면 목적부터 정해야 한다.', '무엇을 결정할 자리인지 미리 알리고', '필요한 자료는 하루 전에 나눠 두면 좋다.', '회의가 끝나면 누가 무엇을 언제까지 할지', '한 줄로 정리해서 모두에게 보낸다.', '이것만 지켜도 다음 회의가 훨씬 짧아진다.'],
    ['주말 아침에는 휴대폰을 잠시 내려놓는다.', '창문을 열고 물을 한 잔 마신 뒤', '읽다 만 책을 몇 쪽이라도 펼쳐 본다.', '알림 없이 보내는 한 시간이 생각보다 길어서', '머릿속이 정리되는 기분이 든다.', '작은 쉼이 한 주를 버티는 힘이 된다.'],
    ['여행 가방은 전날 밤에 미리 싸 두는 편이다.', '갈아입을 옷과 세면도구를 먼저 넣고', '충전기와 상비약은 작은 주머니에 따로 담는다.', '여권이나 신분증은 마지막에 한 번 더 확인한다.', '이렇게 해 두면 아침에 허둥대지 않고', '가벼운 마음으로 집을 나설 수 있다.'],
    ['운동을 꾸준히 하는 비결은 거창하지 않다.', '처음부터 한 시간을 하려고 하면 금방 지친다.', '하루 십 분이라도 정해 둔 시간에 몸을 움직이고', '그날 한 것을 달력에 작게 표시해 둔다.', '빈칸 없이 이어지는 표시를 보면', '내일도 쉬지 말아야겠다는 마음이 생긴다.'],
]
EN = [
    ['Every morning I make a cup of tea before I open my laptop.', 'It takes about five minutes, and I use that time to think', 'about the one thing I want to finish before lunch.', 'Some days I get it done, and some days I do not,', 'but starting with a clear goal always helps me focus.'],
    ['Our team moved to a new office on the fourth floor last month.', 'The windows are bigger, and the afternoon light is lovely.', 'We still get lost looking for the meeting rooms,', 'and the coffee machine takes a while to warm up,', 'but most of us agree that the change was worth it.'],
    ['Learning to cook is mostly about making the same dish again.', 'The first try is rarely good, and that is perfectly fine.', 'You notice what went wrong and adjust a little each time.', 'After a few weeks, you stop checking the recipe at all,', 'and the kitchen starts to feel like a place to relax.'],
    ['When I travel, I like to walk around a city without a plan.', 'I pick a direction, follow the small streets, and stop', 'whenever something looks interesting, like a bakery or a park.', 'Getting a little lost is part of the fun for me,', 'and the best memories usually come from those surprises.'],
    ['A good email is short, clear, and easy to answer.', 'Put the main question in the first line so it is not missed.', 'Add only the details the reader needs to decide,', 'and say when you need a reply if there is a deadline.', 'People will thank you for saving them time.'],
]
POOL = {"ko": KO, "en": EN}

# 두벌식 자판 수 (assets/typing.js keys()와 같은 규칙)
_V2 = {9, 10, 11, 14, 15, 16, 19}
_J2 = {3, 5, 6, 9, 10, 11, 12, 13, 14, 15, 18}

def keys(s):
    n = 0
    for ch in s:
        c = ord(ch) - 0xAC00
        if 0 <= c < 11172:
            v, j = c % 588 // 28, c % 28
            n += 1 + (2 if v in _V2 else 1) + ((2 if j in _J2 else 1) if j else 0)
        else:
            n += 1
    return n

def correct_part(v, text):
    return "".join(text[i] for i in range(min(len(v), len(text))) if v[i] == text[i])

# 사람이 낼 수 있는 속도 위쪽 (넘으면 랭킹에 넣지 않음)
CAP = {"ko": 1300, "en": 220}

def score(lang, lines, typed, ms):
    """(속도, 정확도%) — typing.js finish()와 같은 계산. 맞지 않으면 None"""
    if not isinstance(typed, list) or len(typed) != len(lines) or type(ms) is not int or ms < 1000: return None
    k = ok = total = 0
    for v, t in zip(typed, lines):
        if not isinstance(v, str) or len(v) > len(t) + 2: return None
        cp = correct_part(v[:len(t)], t); k += keys(cp); ok += len(cp); total += len(t)
    acc = round(ok / total * 100)
    sp = round((k - 1 if lang == "ko" else (ok - 1) / 5) / (ms / 60000))
    return sp, acc
