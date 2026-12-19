"""assets/icons.svg 만들기: 도구 아이콘 (직접 그린 원본).
계산기·생활 도구는 선 + 옅은 면(두 톤), 게임·놀이는 색을 꽉 채운 앱 아이콘 모양(흰색·밝은 색 조각을 진한 바탕 위에 얹음).
실행: .venv/bin/python scripts/make_icons.py"""
import pathlib

LINE = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
FILL = 'viewBox="0 0 24 24" fill="none" stroke="none" stroke-linecap="round" stroke-linejoin="round"'
T = 'fill="currentColor" fill-opacity=".2" stroke="none"'        # 옅은 면
S = 'fill="currentColor" stroke="none"'                          # 진한 면
W = "#FFFFFF"; Y = "#FDE047"; R = "#FB7185"; G = "#34D399"; B = "#60A5FA"; P = "#F9A8D4"; O = "#FDBA74"; C = "#67E8F9"

line = {
"salary": f'<rect x="2.5" y="6" width="19" height="12" rx="2.5" {T}/><rect x="2.5" y="6" width="19" height="12" rx="2.5"/><circle cx="12" cy="12" r="2.8" {S}/><path d="M6 12h.01M18 12h.01" stroke-width="2.6"/>',
"payday": f'<rect x="3.5" y="5" width="17" height="15.5" rx="2.5" {T}/><rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 9.8h17M8 3v4M16 3v4"/><circle cx="12" cy="15.2" r="3" {S}/>',
"deadline": f'<path d="M6 3.5h12M6 20.5h12" stroke-width="2"/><path d="M7.5 3.5c0 4 4.5 5.5 4.5 8.5s-4.5 4.5-4.5 8.5h9c0-4-4.5-5.5-4.5-8.5s4.5-4.5 4.5-8.5z" {T}/><path d="M7.5 3.5c0 4 4.5 5.5 4.5 8.5s-4.5 4.5-4.5 8.5M16.5 3.5c0 4-4.5 5.5-4.5 8.5s4.5 4.5 4.5 8.5"/><path d="M9 20.5c.6-1.8 1.8-2.8 3-3.2 1.2.4 2.4 1.4 3 3.2z" {S}/>',
"loan": f'<path d="M3.5 9 12 4l8.5 5z" {T}/><path d="M3.5 9 12 4l8.5 5z"/><path d="M4 20.5h16M6.5 11.5v6M10.2 11.5v6M13.8 11.5v6M17.5 11.5v6"/><circle cx="12" cy="7.2" r="1" {S}/>',
"savings": f'<path d="M5 14v4c0 1.4 3.1 2.6 7 2.6s7-1.2 7-2.6v-4z" {T}/><ellipse cx="12" cy="6" rx="7" ry="2.6" {S} fill-opacity=".45"/><ellipse cx="12" cy="6" rx="7" ry="2.6"/><path d="M5 6v4c0 1.4 3.1 2.6 7 2.6s7-1.2 7-2.6V6M5 10v4c0 1.4 3.1 2.6 7 2.6s7-1.2 7-2.6v-4M5 14v4c0 1.4 3.1 2.6 7 2.6s7-1.2 7-2.6v-4"/>',
"yearend": f'<path d="M6 3h9l4 4v14H6z" {T}/><path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4M9 9h4M9 12.5h6"/><circle cx="14.5" cy="17" r="2.6" {S}/><path d="M8.6 16.6h2.2"/>',
"severance": f'<rect x="3" y="7" width="18" height="13" rx="2.5" {T}/><rect x="3" y="7" width="18" height="13" rx="2.5"/><path d="M9 7V5.5A1.5 1.5 0 0 1 10.5 4h3A1.5 1.5 0 0 1 15 5.5V7M3 12.5h18"/><rect x="10.3" y="10.8" width="3.4" height="3.4" rx=".8" {S}/>',
"rent": f'<path d="M5.5 9.3 12 4.2l6.5 5.1V20h-13z" {T}/><path d="M3.5 10.5 12 3.8l8.5 6.7"/><path d="M5.5 9v11h13V9"/><path d="M10 20v-5.5h4V20z" {S}/>',
"payslip": f'<path d="M5 3h11v18l-1.8-1.3-1.9 1.3-1.8-1.3-1.9 1.3-1.8-1.3L5 21z" {T}/><path d="M5 3h11v18l-1.8-1.3-1.9 1.3-1.8-1.3-1.9 1.3-1.8-1.3L5 21z"/><path d="M8 7.5h5M8 11h3"/><circle cx="17" cy="15.5" r="4.3" fill="var(--card,#fff)"/><circle cx="17" cy="15.5" r="4.3"/><path d="M15.1 15.6l1.3 1.3 2.5-2.7" stroke-width="2"/>',
"joboffer": f'<rect x="2.5" y="5" width="8.5" height="14" rx="2" {T}/><rect x="2.5" y="5" width="8.5" height="14" rx="2"/><rect x="13" y="5" width="8.5" height="14" rx="2" {S} fill-opacity=".35"/><rect x="13" y="5" width="8.5" height="14" rx="2"/><path d="M5 9h3.5M5 12h2.5M15.5 9h3.5M15.5 12h2.5M6.5 16h11M15 14l2.5 2-2.5 2"/>',
"vat": f'<path d="M6 3h12v18l-2-1.4-2 1.4-2-1.4-2 1.4-2-1.4L6 21z" {T}/><path d="M6 3h12v18l-2-1.4-2 1.4-2-1.4-2 1.4-2-1.4L6 21z"/><path d="M9 8h6M9 11.5h6M9 15h3.5"/>',
"age": f'<path d="M5 13a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v7.5H5z" {T}/><path d="M3.5 20.5h17M5 20.5V13a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v7.5"/><path d="M5 15.2c1.2.9 2.3.9 3.5 0s2.3-.9 3.5 0 2.3.9 3.5 0 2.3-.9 3.5 0M9 11V8.5M15 11V8.5"/><path d="M9 3.6c.9 1 .9 2 0 2.7-.9-.7-.9-1.7 0-2.7zM15 3.6c.9 1 .9 2 0 2.7-.9-.7-.9-1.7 0-2.7z" {S}/>',
"dday": f'<path d="M3.5 7.5A2.5 2.5 0 0 1 6 5h12a2.5 2.5 0 0 1 2.5 2.5v2.3h-17z" {S} fill-opacity=".35"/><rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 9.8h17M8 3v4M16 3v4"/><path d="m9 15 2 2 4-4"/>',
"wage": f'<circle cx="12" cy="12" r="8.5" {T}/><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/><circle cx="12" cy="12" r="1.1" {S}/>',
"percent": f'<path d="M18.5 5.5 5.5 18.5"/><circle cx="7.2" cy="7.2" r="2.6" {S}/><circle cx="16.8" cy="16.8" r="2.6" {S}/>',
"dutch": f'<circle cx="12" cy="12" r="8.5" {T}/><path d="M12 12V3.5a8.5 8.5 0 0 1 7.4 12.8z" {S} fill-opacity=".55"/><circle cx="12" cy="12" r="8.5"/><path d="M12 12V3.5M12 12l7.4 4.3M12 12l-7.4 4.3"/>',
"unit": f'<path d="M3 17 17 3l4 4L7 21z" {T}/><path d="M3 17 17 3l4 4L7 21z"/><path d="M7 13l2 2M10 10l1.4 1.4M13 7l2 2"/>',
"pyeong": f'<path d="M11 11.5h9.5v7a2 2 0 0 1-2 2H11z" {T}/><rect x="3.5" y="3.5" width="17" height="17" rx="2"/><path d="M11 3.5V8M11 11.5v9M3.5 11.5H7M11 11.5h9.5"/>',
"bmi": f'<rect x="3.5" y="3.5" width="17" height="17" rx="4" {T}/><rect x="3.5" y="3.5" width="17" height="17" rx="4"/><path d="M7.5 11a4.5 4.5 0 0 1 9 0"/><path d="M12 11l2.2-2.6" stroke-width="2.2"/><circle cx="12" cy="11" r="1.2" {S}/>',
"leave": f'<path d="M12 3.5a8 8 0 0 1 8 8H4a8 8 0 0 1 8-8z" {T}/><path d="M12 3.5a8 8 0 0 0-3 8h6a8 8 0 0 0-3-8z" {S} fill-opacity=".5"/><path d="M12 3.5a8 8 0 0 1 8 8H4a8 8 0 0 1 8-8z"/><path d="M12 11.5v6"/><path d="M3 20.5c1.5-1 3-1 4.5 0s3 1 4.5 0 3-1 4.5 0 3 1 4.5 0"/>',
"counter": f'<path d="M4 6h12M4 10.5h8M4 15h4"/><path d="m11 20.5.6-3.1 6.8-6.8a1.8 1.8 0 0 1 2.5 2.5l-6.8 6.8z" {S} fill-opacity=".35"/><path d="m11 20.5.6-3.1 6.8-6.8a1.8 1.8 0 0 1 2.5 2.5l-6.8 6.8z"/>',
"qr": f'<rect x="3.5" y="3.5" width="6.5" height="6.5" rx="1.4"/><rect x="14" y="3.5" width="6.5" height="6.5" rx="1.4"/><rect x="3.5" y="14" width="6.5" height="6.5" rx="1.4"/><rect x="5.6" y="5.6" width="2.3" height="2.3" rx=".4" {S}/><rect x="16.1" y="5.6" width="2.3" height="2.3" rx=".4" {S}/><rect x="5.6" y="16.1" width="2.3" height="2.3" rx=".4" {S}/><path d="M14 14h2.8v2.8M20.5 14v.01M14 20.5h.01M17.5 20.5h3v-3"/>',
"timer": f'<circle cx="12" cy="13" r="7.5" {T}/><circle cx="12" cy="13" r="7.5"/><path d="M12 9.5V13l2.4 1.6M10 2.5h4M12 2.5v3"/><path d="m17.6 4.4 2.2 2.2-1.3 1.3-2.2-2.2z" {S}/>',
"image": f'<rect x="3" y="4.5" width="18" height="15" rx="2.5" {T}/><path d="M21 15.5l-5-5-9.5 9H18.5a2.5 2.5 0 0 0 2.5-2.5z" {S} fill-opacity=".45"/><rect x="3" y="4.5" width="18" height="15" rx="2.5"/><circle cx="8.5" cy="9.5" r="1.9" {S}/><path d="m21 15.5-5-5-9.5 9"/>',
"quote": f'<rect x="4.5" y="3" width="15" height="18" rx="2.5" {T}/><path d="M4.5 8.5h15" {S} stroke-width="0"/><rect x="4.5" y="3" width="15" height="18" rx="2.5"/><path d="M4.5 8h15M8 11.5h8M8 15h4.5"/><circle cx="15.8" cy="17" r="2.2" {S}/>',
"pdf": f'<path d="M14 3H7.5A2.5 2.5 0 0 0 5 5.5v13A2.5 2.5 0 0 0 7.5 21h9a2.5 2.5 0 0 0 2.5-2.5V8z" {T}/><path d="M14 3v5h5z" {S} fill-opacity=".5"/><path d="M14 3H7.5A2.5 2.5 0 0 0 5 5.5v13A2.5 2.5 0 0 0 7.5 21h9a2.5 2.5 0 0 0 2.5-2.5V8z"/><path d="M14 3v5h5M9 13h6M9 16.5h4"/>',
"gif": f'<rect x="3" y="4.5" width="18" height="15" rx="2.5" {T}/><rect x="3" y="4.5" width="18" height="15" rx="2.5"/><path d="M7 4.5v15M17 4.5v15M3 9.5h4M3 14.5h4M17 9.5h4M17 14.5h4"/><path d="M10.3 9.6v4.8l3.8-2.4z" {S}/>',
"compound": f'<path d="M7 15.5l4-4 3 3 5.5-6.5v12.5H7z" {T}/><path d="M3.5 3.5v17h17"/><path d="m7 15.5 4-4 3 3 5.5-6.5M15.5 8h4v4"/>',
"rates": f'<circle cx="7" cy="16" r="3.6" {T}/><circle cx="17" cy="8" r="3.6" {T}/><path d="M4 8h15l-3.5-3.5M20 16H5l3.5 3.5"/>',
"salary-table": f'<path d="M3.5 6.5A2.5 2.5 0 0 1 6 4h12a2.5 2.5 0 0 1 2.5 2.5V9h-17z" {S} fill-opacity=".35"/><rect x="3.5" y="4" width="17" height="16" rx="2.5"/><path d="M3.5 9h17M3.5 14.5h17M10 9v11"/>',
}

def wedge(i, color):
    import math
    a0, a1 = math.radians(-90 + 60 * i), math.radians(-30 + 60 * i)
    cx, cy, r = 12, 12.8, 8.2
    p = lambda a: f"{cx + r * math.cos(a):.2f} {cy + r * math.sin(a):.2f}"
    return f'<path d="M{cx} {cy}L{p(a0)}A{r} {r} 0 0 1 {p(a1)}z" fill="{color}"/>'

play = {
# 10 만들기: 합이 10인 두 칸(1과 9)을 고른 선택 상자 + 아래 다른 색 칸
"make10": f'<rect x="3.2" y="4" width="7.6" height="7" rx="2" fill="{R}"/><rect x="13.2" y="4" width="7.6" height="7" rx="2" fill="{R}"/><rect x="3.2" y="14" width="7.6" height="7" rx="2" fill="{G}"/><rect x="13.2" y="14" width="7.6" height="7" rx="2" fill="{B}"/>'
          f'<path d="M7 5.8v3.4M6 6.6 7 5.8" stroke="{W}" stroke-width="1.5"/><circle cx="17" cy="6.6" r="1.1" stroke="{W}" stroke-width="1.4"/><path d="M18.1 6.6v.8c0 1-.6 1.6-1.7 1.8" stroke="{W}" stroke-width="1.4"/>'
          f'<rect x="1.6" y="2.4" width="20.8" height="10.2" rx="3" stroke="{W}" stroke-width="1.5" stroke-dasharray="2.6 1.8"/>',
# 색 정렬: 병 세 개와 색 공
"sort": f'<path d="M4.4 3.5h4.2v14.3a2.1 2.1 0 0 1-4.2 0zM9.9 3.5h4.2v14.3a2.1 2.1 0 0 1-4.2 0zM15.4 3.5h4.2v14.3a2.1 2.1 0 0 1-4.2 0z" fill="{W}" fill-opacity=".22" stroke="{W}" stroke-width="1.3"/>'
        f'<circle cx="6.5" cy="17.8" r="1.55" fill="{R}"/><circle cx="6.5" cy="14.4" r="1.55" fill="{R}"/><circle cx="6.5" cy="11" r="1.55" fill="{Y}"/><circle cx="12" cy="17.8" r="1.55" fill="{Y}"/><circle cx="12" cy="14.4" r="1.55" fill="{B}"/><circle cx="17.5" cy="17.8" r="1.55" fill="{B}"/><circle cx="17.5" cy="14.4" r="1.55" fill="{Y}"/><circle cx="17.5" cy="11" r="1.55" fill="{R}"/>',
# 블록 채우기: 바닥 줄 + 떨어지는 조각
"blocks": f'<rect x="2.5" y="14.5" width="6" height="6" rx="1.4" fill="{Y}"/><rect x="9" y="14.5" width="6" height="6" rx="1.4" fill="{C}"/><rect x="15.5" y="14.5" width="6" height="6" rx="1.4" fill="{Y}"/><rect x="9" y="8" width="6" height="6" rx="1.4" fill="{C}"/>'
          f'<rect x="15.5" y="2.5" width="6" height="6" rx="1.4" fill="{W}"/><path d="M18.5 9.8v1.6" stroke="{W}" stroke-width="1.4"/><path d="M4 16h2M10.5 9.5h2M10.5 16h2M17 16h2" stroke="{W}" stroke-opacity=".7" stroke-width="1.2"/>',
# 숫자 합치기: 작은 두 칸이 큰 칸으로 + 반짝
"merge": f'<rect x="2.5" y="3.5" width="6.5" height="6.5" rx="1.8" fill="{W}" fill-opacity=".9"/><rect x="2.5" y="14" width="6.5" height="6.5" rx="1.8" fill="{W}" fill-opacity=".9"/><path d="M10.4 7.5l2.2 4.5-2.2 4.5" stroke="{W}" stroke-width="1.6"/>'
         f'<rect x="13.5" y="7" width="8.5" height="10" rx="2.2" fill="{Y}"/><path d="M17.75 9.3l.75 1.9 1.9.75-1.9.75-.75 1.9-.75-1.9-1.9-.75 1.9-.75z" fill="{W}"/>',
# 스도쿠: 흰 판 + 색 칸
"sudoku": f'<rect x="3" y="3" width="18" height="18" rx="3" fill="{W}"/><rect x="3.7" y="3.7" width="4.9" height="4.9" rx="1.2" fill="{Y}"/><rect x="15.4" y="9.55" width="4.9" height="4.9" rx=".6" fill="{G}"/><rect x="9.55" y="15.4" width="4.9" height="4.9" rx=".6" fill="{P}"/>'
          f'<path d="M9 3.5v17M15 3.5v17M3.5 9h17M3.5 15h17" stroke="currentColor" stroke-width="1.2"/>',
# 네모 로직: 위·왼쪽 숫자 칸 + 흰 판에 칠한 칸(십자)과 ✕ 하나
"nono": f'<path d="M10.85 3v3.6M14.75 4.4v2.2M18.65 3v3.6M3 10.85h3.6M4.4 14.75h2.2M3 18.65h3.6" stroke="{W}" stroke-opacity=".75" stroke-width="1.6"/>'
        f'<rect x="8.4" y="8.4" width="13.1" height="13.1" rx="2.2" fill="{W}"/><rect x="13.1" y="9.2" width="3.3" height="3.3" rx=".7" fill="currentColor"/><rect x="9.2" y="13.1" width="3.3" height="3.3" rx=".7" fill="currentColor"/><rect x="13.1" y="13.1" width="3.3" height="3.3" rx=".7" fill="{Y}"/><rect x="17.0" y="13.1" width="3.3" height="3.3" rx=".7" fill="currentColor"/><rect x="13.1" y="17.0" width="3.3" height="3.3" rx=".7" fill="currentColor"/><path d="M17.6 17.6l2 2M19.6 17.6l-2 2" stroke="currentColor" stroke-width="1.2"/>',
# 한붓그리기: 흰 칸 점 위로 이어진 노란 길 + 출발 동그라미
"onestroke": "".join(f'<circle cx="{4.5 + 5 * c}" cy="{4.5 + 5 * r}" r="1.1" fill="{W}" fill-opacity=".55"/>' for r in range(4) for c in range(4))
             + f'<path d="M4.5 4.5h15v5h-15v5h15v5h-15" stroke="{Y}" stroke-width="2.6"/><circle cx="4.5" cy="4.5" r="2.4" fill="{W}"/><circle cx="4.5" cy="19.5" r="1.9" fill="{Y}"/>',
# 짝 맞추기: 엎어진 카드 한 장 + 앞면 두 장(같은 하트)
"match": f'<rect x="2.5" y="6" width="8" height="11" rx="1.8" fill="{W}" fill-opacity=".35"/><rect x="8" y="3.5" width="8" height="11" rx="1.8" fill="{W}"/><path d="M12 12.2c-2.3-1.6-3.1-2.9-2.5-4 .5-.9 1.8-.9 2.5 0 .7-.9 2-.9 2.5 0 .6 1.1-.2 2.4-2.5 4z" fill="{R}"/>'
         f'<rect x="13.5" y="9.5" width="8" height="11" rx="1.8" fill="{W}"/><path d="M17.5 18.2c-2.3-1.6-3.1-2.9-2.5-4 .5-.9 1.8-.9 2.5 0 .7-.9 2-.9 2.5 0 .6 1.1-.2 2.4-2.5 4z" fill="{R}"/><path d="M4.5 9.5l4 4M8.5 9.5l-4 4" stroke="{W}" stroke-opacity=".6" stroke-width="1"/>',
# 똑똑 타일: 4×4 옅은 칸 중 진한(노랑·흰) 칸 셋 + 누른 자리 물결
"tiles": "".join(f'<rect x="{2.5 + 4.9 * c:g}" y="{2.5 + 4.9 * r:g}" width="4.1" height="4.1" rx="1" fill="{col}"{op}/>'
                 for r in range(4) for c in range(4)
                 for col, op in [{(0, 2): (Y, ""), (1, 0): (W, ""), (3, 1): (Y, "")}.get((r, c), (W, ' fill-opacity=".3"'))])
         + f'<circle cx="17.25" cy="12.35" r="3.6" fill="none" stroke="{W}" stroke-width="1.3"/><circle cx="17.25" cy="12.35" r="1.4" fill="{W}"/>',
# 낱말 맞히기: 세 줄 칸 (초록·노랑·흰 칸), 맨 아랫줄은 모두 초록
"jamo": "".join(f'<rect x="{2.5 + 4.9 * c:g}" y="{3 + 6.3 * r:g}" width="4.1" height="5" rx="1" fill="{col}"/>'
                for r, row in enumerate([(W, Y, W, W), (G, W, Y, G), (G, G, G, G)]) for c, col in enumerate(row)),
# 단어 찾기: 흰 글자판 + 대각선으로 그은 노란 띠 + 돋보기
"words": f'<rect x="2.5" y="2.5" width="15.5" height="15.5" rx="2.6" fill="{W}"/><path d="M6 14.5l8-8" stroke="{Y}" stroke-width="3.6"/>'
         + "".join(f'<rect x="{4.6 + 4 * c}" y="{4.6 + 4 * r}" width="2.2" height="2.2" rx=".5" fill="currentColor" fill-opacity=".75"/>' for r in range(3) for c in range(3))
         + f'<circle cx="16.5" cy="16.5" r="3.6" fill="currentColor" stroke="{W}" stroke-width="1.8"/><path d="M19.2 19.2l2.6 2.6" stroke="{W}" stroke-width="2.2"/>',
# 반응속도: 번개 + 속도선
"reaction": f'<path d="M14 2.5 5.5 13.5h6l-1.5 8 9-11.5h-6z" fill="{Y}" stroke="{W}" stroke-width="1.2"/><path d="M2.5 8h3M2 12h2M18.5 17h3M19.5 20.5h2" stroke="{W}" stroke-width="1.5"/>',
# 타자: 흰 키보드 + 색 키
"typing": f'<rect x="2" y="6" width="20" height="12.5" rx="2.6" fill="{W}"/>' + "".join(f'<rect x="{x}" y="8.4" width="2.4" height="2.4" rx=".6" fill="{c}"/>' for x, c in ((4.4, B), (7.6, B), (10.8, Y), (14, B), (17.2, B))) +
          "".join(f'<rect x="{x}" y="11.8" width="2.4" height="2.4" rx=".6" fill="{B}"/>' for x in (5.8, 9, 12.2, 15.4)) + f'<rect x="7" y="15.2" width="10" height="1.9" rx=".9" fill="{R}"/>',
# 사다리타기: 기둥·가로대 + 노란 길
"ladder": f'<path d="M6 3.5v17M12 3.5v17M18 3.5v17M6 8h6M12 12h6M6 16h6" stroke="{W}" stroke-opacity=".6" stroke-width="1.8"/><path d="M6 3.5V8h6v4h6v8.5" stroke="{Y}" stroke-width="2.4"/><circle cx="6" cy="3.2" r="1.7" fill="{W}"/><path d="M18 18.2l.7 1.4 1.5.2-1.1 1 .3 1.5-1.4-.7-1.4.7.3-1.5-1.1-1 1.5-.2z" fill="{Y}" stroke="{Y}" stroke-width=".6"/>',
# 룰렛: 색 조각 돌림판 + 바늘
"roulette": "".join(wedge(i, c) for i, c in enumerate((R, Y, G, B, P, O))) + f'<circle cx="12" cy="12.8" r="8.2" stroke="{W}" stroke-width="1.5"/><circle cx="12" cy="12.8" r="1.8" fill="{W}"/><path d="M9.6 1.6h4.8L12 5.6z" fill="{W}"/>',
# 랜덤 뽑기: 기울어진 주사위 + 반짝
"random": f'<g transform="rotate(-12 11 13)"><rect x="3.5" y="5.5" width="15" height="15" rx="3.8" fill="{W}"/><g fill="currentColor"><circle cx="7.4" cy="9.4" r="1.4"/><circle cx="14.6" cy="9.4" r="1.4"/><circle cx="11" cy="13" r="1.4"/><circle cx="7.4" cy="16.6" r="1.4"/><circle cx="14.6" cy="16.6" r="1.4"/></g></g><path d="M19.5 1.8l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z" fill="{Y}"/>',
# 짤 만들기: 웃는 얼굴 + 눈물
"meme": f'<circle cx="12" cy="12.5" r="8.6" fill="{Y}"/><path d="M7.8 10.4c.9-1.4 2.3-1.4 3.1 0M13.1 10.4c.9-1.4 2.3-1.4 3.1 0" stroke="#78350F" stroke-width="1.5"/><path d="M7.6 13.4h8.8a4.4 4.4 0 0 1-8.8 0z" fill="#78350F"/><path d="M9.6 15.6a3.4 3.4 0 0 0 4.8 0z" fill="{R}"/>'
        f'<path d="M3.3 10.5c1 1.3 1.4 2.2.8 2.9a1.1 1.1 0 0 1-1.6 0c-.6-.7-.2-1.6.8-2.9zM20.7 10.5c1 1.3 1.4 2.2.8 2.9a1.1 1.1 0 0 1-1.6 0c-.6-.7-.2-1.6.8-2.9z" fill="{B}" stroke="{W}" stroke-width=".8"/>',
}

out = ['<svg xmlns="http://www.w3.org/2000/svg">', "<!-- 매일툴 도구 아이콘 (scripts/make_icons.py로 만듦, 직접 고치지 말 것) -->"]
out += [f'<symbol id="i-{k}" {LINE}>{v}</symbol>' for k, v in line.items()]
out += [f'<symbol id="i-{k}" {FILL}>{v}</symbol>' for k, v in play.items()]
pathlib.Path(__file__).resolve().parent.parent.joinpath("assets", "icons.svg").write_text("\n".join(out) + "\n</svg>\n")
print(len(line), "line +", len(play), "play =", len(line) + len(play))
