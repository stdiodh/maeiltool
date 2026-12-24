"""공유 미리보기 이미지와 아이콘 그림 (dist/og/*.png, 파비콘). Pillow가 없으면 건너뜀."""
from config import SITE_NAME
from pages.en import SITE_NAME_EN

def og_images(pages, DIST, ASSETS):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("Pillow가 없어 공유 이미지를 건너뜁니다 (.venv/bin/python build.py 로 실행하세요)")
        return
    font = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
    def F(size, bold=True):
        return ImageFont.truetype(font, size, index=6 if bold else 0)   # 6 = Bold
    (DIST / "og").mkdir(parents=True, exist_ok=True)
    DF = lambda size: ImageFont.truetype(str(ASSETS / "fonts" / "BlackHanSans-sub.woff2"), size)
    Y, INK, PAPER, MUTE = "#FFD21F", "#141414", "#FBFAF6", "#5B5B57"
    for p in pages:
        # 공유 이미지 = 노란 바탕 위 영수증 한 장 (사이트 디자인과 같은 모양)
        im = Image.new("RGB", (1200, 630), Y)
        d = ImageDraw.Draw(im)
        L, R, T, B = 120, 1080, 56, 586
        d.rectangle((L, T, R, B), fill=PAPER)
        for x in range(L, R, 24):   # 아래 톱니
            d.polygon([(x, B), (x + 12, B + 14), (x + 24, B)], fill=PAPER)
        en = p.get("lang") == "en"
        d.rounded_rectangle((L + 48, T + 36, L + 100, T + 88), 10, fill=INK)
        d.text((L + 74, T + 63), "M", font=DF(34), fill=Y, anchor="mm")
        d.text((L + 116, T + 62), SITE_NAME_EN if en else SITE_NAME, font=DF(36), fill=INK, anchor="lm")
        d.text((R - 48, T + 62), "maeiltool.com", font=F(24), fill=MUTE, anchor="rm")
        for x in range(L + 48, R - 48, 18):   # 점선
            d.line((x, T + 120, x + 9, T + 120), fill="#CFCFC9", width=3)
        lines, cur = [], ""
        for w in ([] if "\n" in p["og_big"] else p["og_big"].split(" ")):   # 줄을 직접 나눈 제목(\n)은 그대로
            t = (cur + " " + w).strip()
            if d.textlength(t, font=DF(78)) > 860 and cur:
                lines.append(cur); cur = w
            else:
                cur = t
        lines.append(cur)
        if "\n" in p["og_big"]: lines = p["og_big"].split("\n")
        y = 200 if len(lines) == 1 else 168
        for ln in lines[:2]:
            d.text((L + 48, y), ln, font=DF(78), fill=INK); y += 96
        d.text((L + 48, y + 24), p["og_small"], font=F(34, False), fill=MUTE)
        for x in range(L + 48, R - 48, 18):
            d.line((x, 470, x + 9, 470), fill="#CFCFC9", width=3)
        badge = "Free · No sign-up" if en else "무료 · 설치 없이 바로"
        d.text((L + 48, 520), badge, font=F(30), fill=INK, anchor="lm")
        x = R - 48   # 바코드
        for k, w in enumerate([3, 1, 2, 1, 4, 1, 1, 3, 2, 1, 3, 1, 2, 4, 1, 2, 1, 3, 1, 2] * 2):
            x -= w * 3
            if k % 2 == 0: d.rectangle((x, 496, x + w * 3 - 1, 544), fill=INK)
        im.save(DIST / "og" / f'{p["og"]}.png', optimize=True)
    # 파비콘
    im = Image.new("RGB", (180, 180), Y); d = ImageDraw.Draw(im)
    d.text((90, 92), "M", font=DF(118), fill=INK, anchor="mm")
    im.save(DIST / "apple-touch-icon.png")
    for n in (192, 512):   # 홈 화면 앱 아이콘 (가장자리를 잘라도 되게 여백 둠)
        im = Image.new("RGB", (n, n), Y); d = ImageDraw.Draw(im)
        d.text((n / 2, n / 2 + n * .02), "M", font=DF(int(n * .5)), fill=INK, anchor="mm")
        im.save(DIST / f"icon-{n}.png")
    # 검색 결과 왼쪽 아이콘: 구글은 48px 배수 크기의 정사각 아이콘을 쓰고 /favicon.ico도 찾아봄 (SVG 글자는 렌더링이 불안정)
    def mark(n):
        im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, n - 1, n - 1), int(n * .22), fill=Y)
        d.text((n / 2, n / 2 + n * .02), "M", font=DF(int(n * .64)), fill=INK, anchor="mm")
        return im
    for n in (48, 96, 192):
        mark(n).save(DIST / f"favicon-{n}.png", optimize=True)
    mark(256).save(DIST / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
