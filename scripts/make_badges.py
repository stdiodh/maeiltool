"""assets/badges/*.svg 만들기: 오늘의 도전 칭호 배지 (직접 그린 원본).
등급이 오를수록 모양과 재질이 화려해집니다. 동판 원 → 은 육각 → 금 방패 → 비취 보석 → 왕관 메달. 희귀 칭호는 불꽃과 산봉우리.
그러데이션 없이 면 두세 톤으로 금속·보석 느낌을 냅니다 (밝은 반쪽 = 빛 받는 면). 랭킹 줄(18px)에서도 모양으로 구분되게 단순하게.
실행: .venv/bin/python scripts/make_badges.py"""
import pathlib

HEAD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">'

def star(cx, cy, r, k=.42, n=5, rot=-90):
    import math
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n)
        rr = r if i % 2 == 0 else r * k
        pts.append(f"{cx + rr * math.cos(a):.2f},{cy + rr * math.sin(a):.2f}")
    return " ".join(pts)

def poly(cx, cy, r, n, rot=-90):
    import math
    return " ".join(f"{cx + r * math.cos(math.radians(rot + i * 360 / n)):.2f},{cy + r * math.sin(math.radians(rot + i * 360 / n)):.2f}" for i in range(n))

BADGES = {
# 0. 첫 도장: 회색 인장 (랭킹 배지는 없고 칭호표에만)
"t0": f'<circle cx="24" cy="24" r="21" fill="#94A3B8"/><circle cx="24" cy="24" r="16.5" fill="#E2E8F0"/>'
      f'<path d="M16.5 24.5l5 5 10-10.5" fill="none" stroke="#64748B" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
# 1. 청동 도전자: 동판 메달, 위로 향한 꺾쇠 하나
"t1": f'<circle cx="24" cy="24" r="21.5" fill="#7C4320"/><circle cx="24" cy="24" r="18" fill="#B86B34"/>'
      f'<path d="M24 6a18 18 0 0 1 0 36z" fill="#C98048"/><circle cx="24" cy="24" r="13" fill="none" stroke="#E7A974" stroke-width="2"/>'
      f'<path d="M16 28.5 24 20.5l8 8" fill="none" stroke="#FBE0C3" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>',
# 2. 은빛 개근자: 은 육각, 꺾쇠 둘
"t2": f'<polygon points="{poly(24, 24, 23, 6)}" fill="#55657A"/><polygon points="{poly(24, 24, 19, 6)}" fill="#C3CDD9"/>'
      f'<path d="M24 5v38l16.45-9.5V14.5z" fill="#E3E9F0"/>'
      f'<path d="M16 25.5l8-7.5 8 7.5M16 33l8-7.5 8 7.5" fill="none" stroke="#3E4C5E" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>',
# 3. 황금 집념가: 금 방패, 별
"t3": '<path d="M24 2.5 43 9v14c0 11-8 19-19 23C13 42 5 34 5 23V9z" fill="#8A5A0B"/>'
      '<path d="M24 7 39 12.2V23c0 8.6-6.1 15-15 18.6C15.1 38 9 31.6 9 23V12.2z" fill="#E0A81E"/>'
      '<path d="M24 7 39 12.2V23c0 8.6-6.1 15-15 18.6z" fill="#F5C93A"/>'
      f'<polygon points="{star(24, 24.5, 10)}" fill="#FFF6CF"/>',
# 4. 비취 달인: 금테 팔각 보석, 깎은 면
"t4": f'<polygon points="{poly(24, 24, 23.5, 8, -112.5)}" fill="#A86E10"/>'
      f'<polygon points="{poly(24, 24, 19.5, 8, -112.5)}" fill="#0B8F6A"/>'
      '<polygon points="24,9 34.5,17 24,24 13.5,17" fill="#3FD3A4"/>'
      '<polygon points="34.5,17 34.5,31 24,24" fill="#16B386"/><polygon points="13.5,17 13.5,31 24,24" fill="#0E9E76"/>'
      '<polygon points="24,39 34.5,31 24,24 13.5,31" fill="#087A5A"/>'
      '<polygon points="24,9 34.5,17 24,24 13.5,17" fill="none" stroke="#9BF0D3" stroke-width="1.2" stroke-linejoin="round"/>'
      f'<polygon points="{star(31, 13.5, 4.2, .3, 4, -90)}" fill="#FFFFFF"/>',
# 5. 백일의 전설: 금테 남색 메달 위 왕관, 가운데 빛살
"t5": '<circle cx="24" cy="28" r="18.5" fill="#B07A12"/><circle cx="24" cy="28" r="15" fill="#1E293B"/>'
      '<path d="M24 13a15 15 0 0 1 0 30z" fill="#273449"/>'
      f'<polygon points="{star(24, 29, 10.5, .38, 8, -90)}" fill="#F7C948"/><circle cx="24" cy="29" r="3.2" fill="#FFF3C4"/>'
      '<path d="M10.5 14.5 9 3.8l7.8 5.4L24 1.5l7.2 7.7L39 3.8l-1.5 10.7z" fill="#F7C948" stroke="#8A5A0B" stroke-width="1.6" stroke-linejoin="round"/>'
      '<circle cx="24" cy="10" r="2.3" fill="#FB7185"/><circle cx="16" cy="11.4" r="1.6" fill="#60A5FA"/><circle cx="32" cy="11.4" r="1.6" fill="#60A5FA"/>',
# 희귀 1. 꺼지지 않는 불꽃: 14일 연속 도장
"f": '<circle cx="24" cy="24" r="22" fill="#7C2D12"/>'
     '<path d="M24 7c2 6 9 9 9 18.5A9 9 0 0 1 15 25.5c0-4 2-6.5 4-8.5 0 3 1.4 5 3 5.5C21 17 22 12 24 7z" fill="#F97316"/>'
     '<path d="M24 19c1.2 3.3 5 5 5 9.3a5 5 0 0 1-10 0c0-2.4 1.4-3.8 2.6-4.8.2 1.8 1 2.8 1.9 3.1-.4-2.8.2-5 .5-7.6z" fill="#FDE047"/>'
     '<path d="M14 37.5h20" stroke="#FDBA74" stroke-width="3" stroke-linecap="round"/>',
# 희귀 2. 그날의 정상: 하루를 1위로 마침
"c": '<circle cx="24" cy="24" r="22" fill="#312E81"/>'
     '<path d="M5.5 33 17 18l6 7.5 6-9.5L42.5 33A22 22 0 0 1 5.5 33z" fill="#A5B4FC"/>'
     '<path d="M29 16 42.5 33H35l-6-9.5z" fill="#818CF8"/>'
     '<path d="M29 16l-3.2 5 1.6 1.4L29 20.6l1.6 1.8 1.6-1.4z" fill="#FFFFFF"/>'
     '<path d="M29 16V6.5" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/><path d="M29 6.5h8.5l-2.4 2.6 2.4 2.6H29z" fill="#FB7185"/>'
     f'<polygon points="{star(12.5, 11.5, 3.4, .3, 4)}" fill="#FDE047"/>',
}

out = pathlib.Path(__file__).resolve().parent.parent / "assets" / "badges"
out.mkdir(exist_ok=True)
for k, v in BADGES.items():
    (out / f"{k}.svg").write_text(HEAD + v + "</svg>\n")
print("badges:", ", ".join(BADGES))
