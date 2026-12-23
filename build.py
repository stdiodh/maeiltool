"""사이트 전체를 dist/에 만듭니다. python3 build.py"""
import json, hashlib, shutil, pathlib, datetime, html, re
from config import SITE_NAME, SITE_URL, ADSENSE_CLIENT, ADSENSE_SLOTS, ADS_PREVIEW, CONTACT_EMAIL, VERIFY, DAUM_VERIFY, INDEXNOW_KEY, VALUE_PAGES
# 페이지 묶음·순서·연결은 pages/catalog.py, 각 페이지의 문구와 화면은 pages/*.py (GUIDE.md)
from pages.catalog import CALCS, LIFE, DAILY, PLAY, TOOLS, GAMES, EN_GAMES, DAILY_SET, HIDDEN_LIFE, HIDDEN_DAILY, NEXT, KW
from pages.icons import svg, ikey, attrs
from pages.en import EN_TOOLS, EN_HIDDEN, en_home, SITE_NAME_EN, EN_STATIC_PAGES
from pages.value_pages import salary_pages, age_pages, SALARY_AMOUNTS, BIRTH_YEARS, salary_path, age_path, man_label
from pages.calc_money import SALARY, salary_table_page
from pages.calc_life import AGE
from pages.rates import CURRENCIES, fx_page, fx_index
from pages.static import STATIC_PAGES, HUB_GUIDE, CHANGES_2027
# 계산기 설명 끝에 금액·연도별 페이지로 가는 길을 둠 (검색엔진이 따라 들어올 수 있게)
if VALUE_PAGES:   # 검토 중에는 계산기 설명에서 개별 페이지 목록을 빼 둠
  SALARY["content"] += ('<h2>연봉별 실수령액 바로 보기</h2><div class="related">' +
                      "".join(f'<a href="{salary_path(m)}">{man_label(m)}</a>' for m in SALARY_AMOUNTS if m % 500 == 0 or m in (2400, 2800, 3200, 3800, 4200)) +
                      '<a href="/calc/salary-table/">전체 표</a></div>')
  AGE["content"] += ('<h2>출생 연도별 나이</h2><div class="related">' +
                   "".join(f'<a href="{age_path(y)}">{y}년생</a>' for y in reversed(BIRTH_YEARS)) + '</div>')

ROOT = pathlib.Path(__file__).parent
LIVE = ROOT / "dist"
DIST = ROOT / "dist.new"   # 여기에 만든 뒤 마지막에 dist와 바꿔치기 (빌드 중에도 사이트가 끊기지 않게)
ASSETS = ROOT / "assets"
KST = datetime.timezone(datetime.timedelta(hours=9))
NOW = datetime.datetime.now(KST)
esc = html.escape

CSS = (ASSETS / "site.css").read_text()
def ver(name):
    f = ASSETS / name if (ASSETS / name).exists() else ROOT / "data" / "taxtable.json"
    return hashlib.md5(f.read_bytes()).hexdigest()[:8]

def ad(pos, en=False):
    """광고 자리. top: 결과 아래, mid: 설명 중간, side: PC 오른쪽 칸. 실제로 보일지는 기기마다 adShow()가 정함"""
    if ADS_PREVIEW and not ADSENSE_CLIENT:
        return f'<div class="ad ad-{pos} preview">광고 영역 ({pos})</div>'
    slot = ADSENSE_SLOTS.get(pos)
    if not (ADSENSE_CLIENT and slot):
        return ""
    return (f'<div class="ad ad-{pos}"><div class="ad-label">{"Advertisement" if en else "광고"}</div><ins class="adsbygoogle" style="display:block" '
            f'data-ad-client="{ADSENSE_CLIENT}" data-ad-slot="{slot}" data-ad-format="{"vertical" if pos == "side" else "auto"}" '
            f'data-full-width-responsive="true"></ins><script>adShow("{pos}")</script></div>')

# 받은 사다리·자리표의 이름이 광고 요청 주소에 실리지 않게, 광고 코드보다 먼저 주소에서 떼어 이 탭에만 보관 (ladder.js, seats.js 가 읽음)
_hash_js = lambda k, var, key: (f"<script>if(location.hash.slice(0,3)=='#{k}='){{window.{var}=location.hash.slice(3);"
             f"try{{sessionStorage.setItem('{key}',{var})}}catch(e){{}}history.replaceState(history.state,'',location.pathname+location.search)}}</script>")
HASH_JS = {"ladder.js": _hash_js("l", "LADDER", "maeiltool.ladder"), "seats.js": _hash_js("s", "SEATS", "maeiltool.seats.link")}
# 기기에 맞춰 광고 수를 줄임: 홈 화면 앱으로 연 사람·휴대폰은 덜, PC 넓은 화면만 옆 광고
AD_JS = ("<script>function adShow(p){var s=document.currentScript,w=matchMedia('(min-width:1040px)').matches,"
         "app=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;"
         "if((p==='side'&&!w)||(p==='top'&&app)){s.parentNode.remove();return}"
         "(window.adsbygoogle=window.adsbygoogle||[]).push({})}</script>")

NAV = [("/calc/", "계산기"), ("/tools/", "도구"), ("/games/", "게임"), ("/rates/", "환율")]
NAV_EN = [("/en/games/", "Games"), ("/en/word-counter/", "Words"), ("/en/qr-code-generator/", "QR"), ("/en/online-timer/", "Timer")]
GLOBE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20"/></svg>'
MOON = '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'
SUN = '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'

def lang_menu(p, en):
    """위 오른쪽 언어 단추: 지금 언어(한국어/English)를 보여 주고, 누르면 두 언어 중 고름"""
    other = p.get("alt") or ("/" if en else "/en/")
    ko, enp = (other, p["path"]) if en else (p["path"], other)
    cur = lambda on: ' aria-current="page"' if on else ""
    return (f'<details class="lang"><summary class="ib" aria-label="{"Language: English" if en else "언어: 한국어"}">{GLOBE}<span>{"English" if en else "한국어"}</span></summary>'
            f'<div class="lang-menu"><a href="{ko}" hreflang="ko" lang="ko"{cur(not en)}>한국어</a>'
            f'<a href="{enp}" hreflang="en" lang="en"{cur(en)}>English</a></div></details>')

def layout(p):
    """p: path, title, desc, h1, lead, body, crumbs, scripts, og, jsonld, section"""
    url = SITE_URL + p["path"]
    en = p.get("lang") == "en"
    name = SITE_NAME_EN if en else SITE_NAME
    alts = ""
    if p.get("alt"):   # 한국어·영어 짝 페이지
        ko_p, en_p = (p["alt"], p["path"]) if en else (p["path"], p["alt"])
        alts = (f'<link rel="alternate" hreflang="ko" href="{SITE_URL}{ko_p}"><link rel="alternate" hreflang="en" href="{SITE_URL}{en_p}">'
                f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}{en_p}">')
    og_img = f'{SITE_URL}/og/{p.get("og", "default")}.png?v={NOW:%Y%m%d%H}'
    # 애드센스 사이트 확인: 공식 확인 방법인 메타 태그도 함께 둠 (광고 코드만으로도 되지만 확인이 더 확실해짐)
    head_ads = "" if p.get("noindex") else (f'<meta name="google-adsense-account" content="{ADSENSE_CLIENT}"><script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>' + AD_JS
                if ADSENSE_CLIENT else "")
    nav = "".join(f'<a href="{h}"{" aria-current=page" if p.get("section") == h else ""}>{t}</a>' for h, t in (NAV_EN if en else NAV))
    crumbs = ""
    if p.get("crumbs"):
        crumbs = '<div class="crumb">' + " › ".join(f'<a href="{h}">{esc(t)}</a>' for h, t in p["crumbs"]) + "</div>"
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, "item": SITE_URL + h}
        for i, (h, t) in enumerate([("/en/" if en else "/", name)] + (p.get("crumbs") or [])[1:] + [(p["path"], p["h1"])])]}]
    if p.get("app"):
        ld.append({"@context": "https://schema.org", "@type": "WebApplication", "name": p["h1"], "url": url,
                   "applicationCategory": p["app"], "operatingSystem": "All", "inLanguage": "en" if en else "ko",
                   "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD" if en else "KRW"}})
    if p.get("article"):   # 날짜가 있는 정리 글: 언제 쓰고 고쳤는지 검색엔진에 알림 (published, modified)
        ld.append({"@context": "https://schema.org", "@type": "Article", "headline": p["h1"], "description": p["desc"], "url": url,
                   "image": og_img, "inLanguage": "en" if en else "ko", "datePublished": p["article"][0], "dateModified": p["article"][1],
                   "author": {"@type": "Organization", "name": SITE_NAME, "url": SITE_URL + "/"},
                   "publisher": {"@type": "Organization", "name": SITE_NAME, "logo": {"@type": "ImageObject", "url": SITE_URL + "/icon-512.png"}}})
    if p["path"] in ("/", "/en/"):   # 검색 결과에 사이트 이름을 정확히 보여 주도록 (홈은 빵부스러기 대신)
        ld = []
        ld.append({"@context": "https://schema.org", "@type": "WebSite", "name": name, "alternateName": [SITE_NAME_EN if not en else SITE_NAME, "maeiltool", "메일툴"],
                   "url": SITE_URL + p["path"], "inLanguage": "en" if en else "ko"})
        ld.append({"@context": "https://schema.org", "@type": "Organization", "name": SITE_NAME, "alternateName": SITE_NAME_EN, "url": SITE_URL + "/",
                   "logo": SITE_URL + "/icon-512.png", "email": CONTACT_EMAIL})
    if p.get("faq"):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "en" if en else "ko", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r"<[^>]+>", "", a))}} for q, a in p["faq"]]})
    scripts = "".join(f'<script src="/assets/{s}?v={ver(s)}" defer></script>' for s in ["site.js"] + p.get("scripts", []))
    title = p["title"] if p["path"] in ("/", "/en/") else f'{p["title"]} | {name}'
    return f"""<!doctype html>
<html lang="{"en" if en else "ko"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(p['desc'])}">
{'<meta name="robots" content="noindex,follow">' if p.get("noindex") else '<meta name="robots" content="max-snippet:-1,max-image-preview:large">'}<link rel="canonical" href="{url}">{alts}{"".join(f'<meta name="{k}" content="{v}">' for k, v in VERIFY.items() if v) if p["path"] == "/" else ""}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{name}">
<meta property="og:locale" content="{"en_US" if en else "ko_KR"}">
<meta property="og:title" content="{esc(p.get('og_title', p['title']))}">
<meta property="og:description" content="{esc(p['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#EEEDE8" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0F0F0E" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/favicon.ico?v=2" sizes="48x48"><link rel="icon" href="/favicon-96.png?v=2" type="image/png" sizes="96x96"><link rel="icon" href="/favicon-192.png?v=2" type="image/png" sizes="192x192"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml">
{'<link rel="alternate" type="application/rss+xml" title="' + name + '" href="' + SITE_URL + '/rss.xml">' if p["path"] in ("/", "/en/") else ""}<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2"><link rel="manifest" href="/manifest.webmanifest">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>{"".join(HASH_JS.get(s, "") for s in p.get("scripts", []))}
<link rel="preload" href="/assets/fonts/BlackHanSans-sub.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style>
{head_ads}
<script type="application/ld+json">{json.dumps(ld if len(ld) > 1 else ld[0], ensure_ascii=False)}</script>
{scripts}
</head>
<body>
<a class="skip" href="#main">{"Skip to content" if en else "본문으로 건너뛰기"}</a>
<header class="top"><div class="wrap"><a class="logo" href="{"/en/" if en else "/"}" aria-label="{name}"><i>M</i><span>{name}</span></a><nav class="nav">{nav}</nav>
<div class="acts">{lang_menu(p, en)}
<button class="ib" type="button" id="theme" aria-label="{"Dark mode" if en else "다크 모드"}">{MOON}{SUN}</button></div></div></header>
<main id="main" tabindex="-1" class="{"wide" if p.get("wide") else "narrow"}"><div class="wrap">
{crumbs}{f'<div class="h1row"><h1>{esc(p["h1"])}</h1><button class="fav" id="fav" type="button" aria-pressed="false"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z" fill="currentColor" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg><span>즐겨찾기</span></button></div>' if p.get('fav') else '<h1>' + esc(p['h1']) + '</h1>'}
{f'<p class="lead">{p["lead"]}</p>' if p.get("lead") else ""}
{p['body']}
</div></main>
<footer><div class="wrap">
{FOOT_EN.format(alt=p.get("alt") or "/", year=NOW.year) if en else FOOT_KO.format(alt=(f'<a href="{p["alt"]}">English</a>' if p.get("alt") else ""), year=NOW.year)}
</div></footer>
</body>
</html>"""

FOOT_KO = ('<nav><a href="/about/">소개</a><a href="/contact/">문의</a><a href="/privacy/">개인정보처리방침</a><a href="/calc/">계산기</a><a href="/tools/">도구</a><a href="/games/">게임</a>'
           '<a href="/rates/">환율</a>{alt}</nav><div>© {year} 매일툴. 계산 결과는 참고용이며 실제 금액과 다를 수 있습니다.</div>')
FOOT_EN = ('<nav><a href="/en/">Home</a><a href="/en/about/">About &amp; contact</a><a href="/en/privacy/">Privacy</a><a href="{alt}">한국어</a></nav>'
           '<div>© {year} MaeilTool. Free tools that run in your browser.</div>')

def faq_html(faq, en=False):
    if not faq:
        return ""
    return ("<h2>FAQ</h2>" if en else "<h2>자주 묻는 질문</h2>") + "".join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in faq)

def related_html(items, en=False):
    return ('<h2>More tools</h2>' if en else '<h2>함께 쓰면 좋은 도구</h2>') + '<div class="related">' + "".join(
        f'<a href="{i["path"]}">{svg(i)}{esc(i["short"])}</a>' for i in items) + "</div>"

def tool_page(t, group, crumbs, app):
    en = t.get("lang") == "en"
    ALL = CALCS + LIFE + DAILY + PLAY + TOOLS + GAMES
    # 같은 묶음에서 바로 다음 4개를 돌아가며 연결 (모든 페이지가 같은 앞쪽 4개만 가리키지 않게)
    ring = [x for x in group if x["path"] != t["path"]]   # 영어 페이지는 t가 복사본이라 경로로 비교
    at = next((i for i, x in enumerate(group) if x["path"] == t["path"]), -1)
    if at >= 0 and ring:
        ring = ring[at % len(ring):] + ring[:at % len(ring)]
    others = ring[:4] + ([] if en else [x for x in ALL if x not in group][:2])
    nxt = ""
    key = t.get("base_slug", t["slug"])   # 금액·연도별 페이지는 원래 계산기와 같은 이어서 쓰기
    if not en and key in NEXT:   # 결과를 본 뒤 바로 이어서 쓸 도구
        by = {x["slug"]: x for x in ALL}
        nxt = ('<nav class="next-tools" aria-label="이어서 쓰기"><b>이어서 쓰기 좋은 도구</b><div>' +
               "".join(f'<a href="{by[s]["path"]}">{svg(by[s])}{esc(by[s]["short"])}</a>' for s in NEXT[key]) + '</div></nav>')
    elif en and t.get("next"):
        nxt = ('<nav class="next-tools" aria-label="Try next"><b>Try next</b><div>' +
               "".join(f'<a href="{x["path"]}">{svg(x)}{esc(x["short"])}</a>' for x in t["next"]) + '</div></nav>')
    meta = "" if en else f' data-tool="{t["path"]}" data-icon="{ikey(t)}" data-short="{esc(t["short"])}"'
    hidden = t.get("value_page") and not VALUE_PAGES   # 검토 중인 개별 페이지: 광고 없음·검색 제외
    A = (lambda pos, en=False: "") if hidden else ad
    # 연달아 누르는 게임·타자 연습·사다리는 놀이 화면 가까이에 광고를 두지 않음 (잘못 누름 방지)
    game = t.get("game") or t["slug"] in ("reaction", "typing", "ladder", "seats", "en-reaction", "en-typing", "en-ladder")
    top = "" if game else A("top", en)
    board = t.get("board")
    if board:   # 게임: 이어서 쓰기 대신 랭킹·기록판 (넓은 화면에서는 판 왼쪽)
        nxt = f'<aside class="gb" aria-label="{"Ranking and records" if en else "랭킹과 기록"}">{board}{"" if en else daily_strip(t["path"])}</aside>'
    body = (f'<div class="page{" gp" if board else ""}"{meta}><div class="col"><div class="card">{t["ui"]}</div>{nxt}' + top if board else
            f'<div class="page"{meta}><div class="col"><div class="card">{t["ui"]}{nxt}</div>' + top) + (
            f'<section class="guide" aria-label="{"Guide" if en else "도움말"}"><div class="prose">{t["content"]}</div>' + A("mid", en) + faq_html(t.get("faq"), en) + '</section></div>'
            f'<aside class="side">{related_html(others[:6], en)}{"" if game else A("side", en)}</aside></div>')
    return dict(t, body=body, crumbs=crumbs, app=app, og=t["slug"], wide=True, noindex=hidden, fav=not en and not hidden)

def tiles(items):
    return '<div class="grid">' + "".join(
        f'<a class="tile" href="{i["path"]}" data-k="{esc((i["short"] + " " + i["blurb"] + " " + i["title"] + " " + i["slug"] + " " + KW.get(i["slug"], "")).lower())}" data-n="{esc(i["short"].replace("·", " ") + " " + KW.get(i["slug"], ""))}"><span class="ic" {attrs(i)}>{svg(i, "")}</span><b>{esc(i["short"])}</b><span>{esc(i["blurb"])}</span></a>'
        for i in items) + "</div>"

def daily_strip(here=""):
    """오늘의 도전: 매일 새 판이 나오는 게임 가운데 하루 3개만 보여 줌. 어느 3개인지는 site.js가 한국 날짜로 고르고, 그 전에는 숨김"""
    items = "".join(f'<li hidden><a href="{esc(href)}" data-dk="{k}"{' aria-current="page"' if p["path"] == here else ""}>'
                    f'<span class="ic" {attrs(p)}>{svg(p, "")}</span><b>{esc(p["short"])}</b><i class="dc-ok" aria-hidden="true">✓</i></a></li>'
                    for p, k, href in DAILY_SET)
    return (f'<section class="dc" hidden aria-labelledby="dc-h{here and "-g"}"><div class="dc-head"><h2 id="dc-h{here and "-g"}">오늘의 도전</h2><span class="dc-sub">매일 3개 · 자정에 바뀜</span></div>'
            '<p class="dc-msg" data-dc-msg></p><p class="dc-st" data-dc-st></p>'
            '<div class="dc-meter" aria-hidden="true"><i data-dc-bar></i></div>'
            f'<ul class="dc-list">{items}</ul>'
            + ("" if here else '<a class="btn block dc-go" data-dc-go hidden></a>') +
            '<button type="button" class="btn block dc-share" data-dc-share hidden>친구에게 자랑하기</button>'
            '<button type="button" class="dc-open" data-dc-open>칭호와 보상 보기</button></section>')

def hub_page(path, h1, title, desc, lead, sections, section, og, top="", guide=""):
    body = top + "".join(f'<div class="sec-h"><h2>{t}</h2></div>{tiles(items)}' for t, items in sections) + (f'<section class="guide hub-guide"><div class="prose">{guide}</div></section>' if guide else "")
    allitems = [i for _, items in sections for i in items]
    return dict(path=path, h1=h1, title=title, desc=desc, lead=lead, body=body, section=section, og=og, crumbs=[("/", "홈")], wide=True,
                og_big=h1 + " 모음", og_small=" · ".join(i["short"] for i in allitems[:5]))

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

def game_records(G):
    """오늘의 판 주간 기록: 서버 랭킹 DB(data/games.db, 최근 30일)를 읽기 전용으로 모아 지난 7일 통계.
    참여가 적은 주(30명 미만)에는 검색에서 빼 둠 (얇은 쪽을 검색에 내지 않게)"""
    import sqlite3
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

POPULAR = ["/calc/salary/", "/games/make-10/", "/tools/ladder/", "/tools/counter/", "/calc/severance/", "/calc/age/"]

def home(rates):
    tick = ""
    if rates:
        cells = []
        for c in CURRENCIES[:6]:
            v = rates["rates"][c["code"]] * c["per"]
            ch = c.get("change")
            em = f'<em class="{"up" if ch > 0 else "down"}">{"▲" if ch > 0 else "▼"}{abs(ch):,.2f}</em>' if ch else ""
            cells.append(f'<a href="/rates/{c["code"].lower()}/"><small>{c["code"]} · {c["name"]}{" 100" if c["per"] > 1 else ""}</small><strong>{v:,.2f}</strong>{em}</a>')
        tick = (f'<div class="sec-h"><h2>오늘의 환율</h2><a href="/rates/">전체 보기 ›</a></div><div class="ticker">{"".join(cells)}</div>'
                f'<p class="note">{rates["date"]} 기준 · 원화 환산</p>')
    by = {i["path"]: i for i in CALCS + LIFE + DAILY + PLAY + TOOLS + GAMES}
    sec = lambda t, href, items, sid="": '<div class="sec-h"><h2' + (f' id="{sid}"' if sid else "") + f'>{t}</h2><a href="{href}">전체 ›</a></div>{tiles(items)}'
    body = ('<div class="search"><label class="sr" for="tool-q">도구 검색</label><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
            '<input id="tool-q" type="search" placeholder="무엇을 찾으세요? (예: 주휴수당)" autocomplete="off" enterkeyhint="go"></div>'
            '<div id="qres" hidden><div class="grid"></div><p class="note" id="qnone" hidden>찾는 도구가 없습니다. 다른 말로 찾아 보거나, 있었으면 하는 도구를 <a href="/contact/">문의</a>로 알려 주세요.</p></div><div id="home-list">' +
            # 다시 온 사람은 검색 바로 아래에서 하던 것을 이어서 함 (이 기기 기록, site.js가 채움).
            # 바로 뒤 스크립트는 채우기 전에 줄 수만큼 자리를 비워 두어 아래 목록이 밀리지 않게 함
            '<section class="recent again" id="recent" aria-labelledby="again-h" hidden><h2 id="again-h">이어서 하기</h2><div></div></section>'
            '<section class="recent" id="favs" aria-label="즐겨찾기" hidden><b>★ 즐겨찾기</b><div></div></section>'
            '<script>try{(function(L,r,f){var a=JSON.parse(L.getItem("maeiltool.recent"))||[],b=JSON.parse(L.getItem("maeiltool.fav"))||[],'
            'n=Math.min(3,a.filter(function(x){return!b.some(function(y){return y.p===x.p})}).length);'
            'if(n){r.hidden=false;r.style.minHeight=46+68*n+"px"}if(b.length){f.hidden=false;f.style.minHeight="76px"}'
            '})(localStorage,document.getElementById("recent"),document.getElementById("favs"))}catch(e){}</script>' +
            # 방문 기록에서 실제로 많이 연 것부터 (logs/hits.jsonl, 2026-12-15 기준). 학생·직장인 둘 다 바로 찾게 맨 위에
            '<div class="sec-h" id="popular"><h2>많이 쓰는 도구</h2></div>' + tiles([by[x] for x in POPULAR if x in by]) +
            # 휴대폰에서 긴 목록을 내려가지 않고 원하는 묶음으로 바로 (PC는 한 화면에 많이 보여 숨김)
            '<nav class="jump" aria-label="묶음 바로 가기"><a href="#s-money">돈 계산</a><a href="#s-life">날짜·생활</a><a href="#s-file">파일</a><a href="#s-game">게임</a><a href="#s-play">기록 깨기</a></nav>'
            '<section class="a2hs" id="a2hs" aria-label="홈 화면에 추가" hidden><p><b>매일툴을 앱처럼 쓰세요</b><span id="a2hs-t">홈 화면에 추가하면 아이콘 한 번으로 바로 열립니다.</span></p>'
            '<div class="btns"><button class="btn" id="a2hs-add" type="button">홈 화면에 추가</button><button class="btn ghost" id="a2hs-no" type="button">괜찮아요</button></div></section>' +
            # 학생·직장인이 검색해서 찾는 계산·도구를 먼저, 쉬는 시간 게임은 그 뒤 (PRODUCT.md)
            sec("매일 쓰는 도구", "/tools/", DAILY) +
            sec("돈 계산", "/calc/", CALCS + [dict(path="/calc/salary-table/", short="연봉별 실수령액 표", blurb="2027년과 2026년 월급을 나란히", title="연봉 실수령액 표 월급 2027", slug="salary-table"),
                                            dict(path="/rates/", short="오늘의 환율", blurb="달러·엔·유로 원화 환산", title="환율 계산기 달러 엔화 유로 위안", slug="rates")], "s-money") +
            sec("날짜·생활 계산", "/calc/", LIFE, "s-life") + sec("파일 도구", "/tools/", TOOLS, "s-file") +
            daily_strip() + sec("쉬는 시간 두뇌 게임", "/games/", GAMES, "s-game") + sec("기록 깨기·만들기", "/tools/", PLAY, "s-play") +
            '</div>' + tick + ad("top") +   # 도구 타일·오늘의 도전 사이가 아니라 목록이 다 끝난 뒤에 (잘못 누름 방지)
            '<h2>설치·가입 없이 바로</h2><div class="prose"><p>매일툴은 연봉 실수령액·대출 이자 같은 돈 계산기, 글자수 세기·D-day·만 나이 같은 생활 도구, 이미지·PDF 파일 도구, 매일 새 판이 나오는 두뇌 게임을 한곳에 모은 무료 사이트입니다. 과제나 업무 중에 필요한 계산을 바로 하고, 공강이나 점심시간에는 게임 한 판으로 머리를 식힐 수 있습니다. '
            '입력한 내용은 대부분 이 기기의 브라우저 안에서만 처리되고, 서버에 저장되지 않습니다.</p>'
            '<p>계산기마다 계산 방법과 기준이 되는 법령·요율을 함께 적었습니다. 결과는 참고용이며, 실제 금액은 회사·은행·관할 기관의 안내로 확인하세요.</p></div>')
    return dict(path="/", h1="매일 쓰는 계산기·도구·게임", title=f"{SITE_NAME} – 무료 계산기·생활 도구·파일 도구·두뇌 게임 모음",
                desc="연봉 실수령액·대출 이자 계산기, 글자수 세기·D-day·만 나이 같은 생활 도구, 이미지·PDF 파일 도구, 매일 새 판이 나오는 스도쿠·단어 찾기까지. 설치·가입 없이 무료로 바로 씁니다.",
                lead="자주 찾는 계산기와 도구, 머리 식히는 게임을 설치·가입 없이 무료로 씁니다.", body=body, section="/", og="default", wide=True,
                og_big="무료 계산기·생활 도구\n파일 도구·두뇌 게임 모음", og_small="실수령액 · 글자수 · D-day · PDF · 스도쿠", og_title=f"{SITE_NAME} – 무료 계산기·생활 도구·파일 도구·두뇌 게임 모음", alt="/en/")

# ---------- 공유 미리보기 이미지 ----------
def og_images(pages):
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

def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(ASSETS, DIST / "assets", ignore=shutil.ignore_patterns("site.css"))
    (DIST / "assets" / "taxtable.js").write_text("window.TAXTABLE=" + (ROOT / "data" / "taxtable.json").read_text() + ";")
    rp = ROOT / "data" / "rates.json"
    rates = json.loads(rp.read_text()) if rp.exists() else None
    hist = json.loads((ROOT / "data" / "history.json").read_text()) if rates else {}
    if rates:   # 전일 대비 계산
        days = sorted(d for d in hist if d < rates["date"])
        prev = hist[days[-1]] if days else None
        for c in CURRENCIES:
            ch = (rates["rates"][c["code"]] - prev[c["code"]]) * c["per"] if prev and c["code"] in prev else None
            c["change"] = ch if ch is not None and abs(ch) >= 0.005 else None   # 0.00원으로 보이는 변동은 '변동 없음'으로

    # 영어 파일 도구 (한국어 짝 페이지에 alt로 연결)
    # 한쪽이 숨긴 페이지(검색 제외)면 짝을 잇지 않음: 검색에 나오는 쪽이 noindex 쪽을 hreflang으로 가리키지 않게
    hidden_ko = {k["path"] for k in HIDDEN_LIFE + HIDDEN_DAILY}
    for e in EN_TOOLS + EN_HIDDEN:
        if e in EN_HIDDEN or e["alt"] in hidden_ko:
            e.pop("alt", None); continue
        next(k for k in TOOLS + DAILY + LIFE + PLAY + CALCS + GAMES if k["path"] == e["alt"])["alt"] = e["path"]
    pages = [home(rates),
             hub_page("/calc/", "계산기", "계산기 모음 – 만 나이·D-day·주휴수당·실수령액·대출 이자", "만 나이, D-day, 주휴수당, 퍼센트, 더치페이, 평수부터 연봉 실수령액, 대출 이자, 퇴직금까지 자주 쓰는 계산기를 모았습니다.",
                      "날짜·생활 계산과 돈 계산을 바로 합니다.", [("날짜·생활 계산", LIFE), ("돈 계산", CALCS)], "/calc/", "calc", guide=HUB_GUIDE["calc"]),
             hub_page("/tools/", "도구", "도구 모음 – 글자수 세기·사다리타기·이미지 압축·PDF 합치기", "글자수 세기, 마감 플래너, 사다리타기, 랜덤 뽑기, 반응속도 테스트, 타자 연습, 밈 짤 만들기와 이미지 압축, PDF 합치기, 동영상 GIF 변환을 설치 없이 무료로 씁니다.",
                      "설치 없이 브라우저에서 바로 씁니다.", [("매일 쓰는 도구", DAILY), ("기록 깨기·만들기", PLAY), ("파일 도구", TOOLS)], "/tools/", "tools", guide=HUB_GUIDE["tools"]),
             hub_page("/games/", "쉬는 시간 두뇌 게임", "쉬는 시간 두뇌 게임 – 스도쿠·네모 로직·단어 찾기, 매일 새 판", "공강 시간, 점심 먹고 남은 10분, 퇴근길 지하철에서 설치·가입 없이 바로 하는 두뇌 게임입니다. 매일 자정 스도쿠·네모 로직·단어 찾기 새 판이 나옵니다.",
                      "한 판이 짧고 규칙이 간단해 공강·점심시간·퇴근길에 하기 좋습니다. 잠깐 머리를 식히세요.", [("모든 게임", GAMES)], "/games/", "games", daily_strip(), guide=HUB_GUIDE["games"]) | {"alt": "/en/games/"},
             hub_page("/en/games/", "Relaxing games", "Daily Puzzles – Sudoku, Nonogram, Word Search and More", "Make 10, color sort, block puzzle, number merge and a daily sudoku. Simple, calming mini games you can play for a long time, free and without sign-up.",
                      "Short rounds and simple rules, made for a coffee break or the ride home. Take a moment and clear your head.", [("Relaxing games", EN_GAMES)], "/en/games/", "games")
             | {"lang": "en", "crumbs": [("/en/", "Home")], "alt": "/games/", "og_big": "Relaxing games", "og_small": " · ".join(g["short"] for g in EN_GAMES)}]
    pages += [tool_page(t, CALCS, [("/", "홈"), ("/calc/", "계산기")], "FinanceApplication") | {"section": "/calc/"} for t in CALCS]
    pages += [tool_page(t, TOOLS, [("/", "홈"), ("/tools/", "도구")], "UtilitiesApplication") | {"section": "/tools/"} for t in TOOLS]
    pages += [tool_page(t, LIFE, [("/", "홈"), ("/calc/", "계산기")], "UtilitiesApplication") | {"section": "/calc/"} for t in LIFE]
    pages += [tool_page(t, DAILY, [("/", "홈"), ("/tools/", "도구")], "UtilitiesApplication") | {"section": "/tools/"} for t in DAILY]
    pages += [tool_page(t, PLAY, [("/", "홈"), ("/tools/", "도구")], "UtilitiesApplication") | {"section": "/tools/"} for t in PLAY]
    pages += [tool_page(t, GAMES, [("/", "홈"), ("/games/", "게임")], "GameApplication") | {"section": "/games/"} for t in GAMES]
    pages.append(salary_table_page(ad) | {"section": "/calc/"})
    # 사람들이 그대로 검색하는 값별 페이지 (연봉 3000 실수령액, 1995년생 나이)
    pages += [tool_page(t, CALCS, [("/", "홈"), ("/calc/", "계산기"), ("/calc/salary/", "연봉 실수령액")], "FinanceApplication") | {"section": "/calc/"} for t in salary_pages()]
    pages += [tool_page(t, LIFE, [("/", "홈"), ("/calc/", "계산기"), ("/calc/age/", "만 나이")], "UtilitiesApplication") | {"section": "/calc/"} for t in age_pages(NOW.date())]
    if not VALUE_PAGES:   # 승인 전: 주소로만 열리고 광고·검색·목록에서 빠짐
        pages += [tool_page(t | {"value_page": True}, LIFE, [("/", "홈"), ("/calc/", "계산기")], "UtilitiesApplication") | {"section": "/calc/"} for t in HIDDEN_LIFE]
        pages += [tool_page(t | {"value_page": True}, DAILY, [("/", "홈"), ("/tools/", "도구")], "UtilitiesApplication") | {"section": "/tools/"} for t in HIDDEN_DAILY]
    pages.append(en_home() | {"alt": "/"})
    pages += [tool_page(t | {"lang": "en"}, EN_TOOLS, [("/en/", "Home")], "UtilitiesApplication") | {"section": t["path"]} for t in EN_TOOLS if t not in EN_GAMES]
    pages += [tool_page(t | {"lang": "en", "value_page": True}, EN_TOOLS, [("/en/", "Home")], "UtilitiesApplication") | {"section": t["path"]} for t in EN_HIDDEN]
    pages += [tool_page(t | {"lang": "en"}, EN_GAMES, [("/en/", "Home"), ("/en/games/", "Games")], "GameApplication") | {"section": "/en/games/"} for t in EN_GAMES]
    if rates:
        pages.append(fx_index(rates, hist, ad))
        pages += [fx_page(c, rates, hist, ad) for c in CURRENCIES]
    pages += [dict(sp, crumbs=[("/", "홈")]) for sp in STATIC_PAGES(CONTACT_EMAIL)]
    pages.append(dict(CHANGES_2027, crumbs=[("/", "홈"), ("/calc/", "계산기")]))
    pages += [game_records(G) for G in RECORD_GAMES]
    pages += [dict(sp, crumbs=[("/en/", "Home")]) for sp in EN_STATIC_PAGES(CONTACT_EMAIL)]

    for p in pages:
        out = DIST / p["path"].strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(layout(p))
    NF_PICKS = {"/calc/salary/", "/tools/counter/", "/calc/dday/", "/calc/age/", "/tools/image-compress/", "/tools/pdf-merge/", "/games/sudoku/", "/games/make-10/"}
    nf = dict(path="/404/", h1="페이지를 찾을 수 없습니다", title="페이지를 찾을 수 없습니다", desc="", crumbs=None, noindex=True,
              body='<p>주소가 바뀌었거나 없는 페이지입니다. 많이 찾는 도구를 아래에 모았습니다.</p><p><a class="btn" href="/">홈으로 가기</a></p>'
                   + related_html([x for x in CALCS + LIFE + DAILY + PLAY + TOOLS + GAMES if x["path"] in NF_PICKS]).replace("함께 쓰면 좋은 도구", "많이 찾는 도구")
                   + '<p class="note" lang="en">Looking for the English pages? <a href="/en/">Go to MaeilTool in English</a>.</p>')
    (DIST / "404.html").write_text(layout(nf))  # 내용 없는 화면이라 광고 스크립트도 싣지 않음
    (DIST / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#FFD21F"/><text x="32" y="46" font-size="40" font-weight="900" text-anchor="middle" fill="#141414" font-family="-apple-system,Segoe UI,Arial Black,Arial,sans-serif">M</text></svg>')
    (DIST / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY)
    for f in (ROOT / "verify").glob("*.html"):   # 검색엔진 소유 확인 파일 (구글·네이버에서 받은 파일)
        shutil.copy(f, DIST / f.name)
    shutil.copy(ROOT / "sw.js", DIST / "sw.js")
    (DIST / "manifest.webmanifest").write_text(json.dumps({
        "name": SITE_NAME, "short_name": SITE_NAME, "description": "매일 쓰는 계산기·도구·게임", "lang": "ko",
        "start_url": "/?utm_source=homescreen&utm_medium=app", "scope": "/", "display": "standalone", "background_color": "#E9E9E6", "theme_color": "#EEEDE8",
        "icons": [{"src": f"/icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png", "purpose": "any maskable"} for n in (192, 512)]},
        ensure_ascii=False))
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {SITE_URL}/sitemap.xml\n\n{DAUM_VERIFY}\n")   # 다음 웹마스터도구 소유 확인 줄
    # 내용이 실제로 바뀐 날만 lastmod를 바꿈 (매번 오늘 날짜면 검색엔진이 lastmod를 믿지 않음)
    today = NOW.date().isoformat()
    mod_f = ROOT / "data" / "lastmod.json"
    try:
        mods = json.loads(mod_f.read_text())
    except (OSError, ValueError):
        mods = {}
    for p in pages:
        h = hashlib.sha256((p["title"] + p["desc"] + re.sub(r"\?v=[\w.]+", "", p["body"])).encode()).hexdigest()[:16]
        if mods.get(p["path"], {}).get("h") != h:
            mods[p["path"]] = {"h": h, "d": today}
    mod_f.parent.mkdir(exist_ok=True)
    mod_f.write_text(json.dumps(mods, ensure_ascii=False, indent=0))
    lm = lambda path: mods[path]["d"]
    def alt_links(p):
        if not p.get("alt"):
            return ""
        ko_p, en_p = (p["alt"], p["path"]) if p.get("lang") == "en" else (p["path"], p["alt"])
        return (f'<xhtml:link rel="alternate" hreflang="ko" href="{SITE_URL}{ko_p}"/><xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}{en_p}"/>'
                f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}{en_p}"/>')
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "".join(
        f"<url><loc>{SITE_URL}{p['path']}</loc><lastmod>{lm(p['path'])}</lastmod>{alt_links(p)}</url>\n" for p in pages if not p.get("noindex")) + "</urlset>\n")
    # 네이버 서치어드바이저에 제출하는 RSS: 한국어 도구·계산기 페이지
    rfc = lambda d: datetime.datetime.fromisoformat(d).strftime("%a, %d %b %Y 09:00:00 +0900")
    items = sorted([p for p in pages if p.get("app") and p.get("lang") != "en" and not p.get("noindex")], key=lambda p: lm(p["path"]), reverse=True)
    (DIST / "rss.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
        f"<title>{esc(SITE_NAME)}</title><link>{SITE_URL}/</link><description>매일 쓰는 계산기·도구·게임</description><language>ko</language>"
        f"<lastBuildDate>{rfc(max(lm(p['path']) for p in items))}</lastBuildDate>" + "".join(
        f"<item><title>{esc(p['title'])}</title><link>{SITE_URL}{p['path']}</link><guid>{SITE_URL}{p['path']}</guid>"
        f"<description>{esc(p['desc'])}</description><pubDate>{rfc(lm(p['path']))}</pubDate></item>" for p in items) + "</channel></rss>\n")
    if ADSENSE_CLIENT:
        (DIST / "ads.txt").write_text(f"google.com, {ADSENSE_CLIENT.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
    og_images([p for p in pages if p.get("og_big")])
    old = ROOT / "dist.old"
    if old.exists():
        shutil.rmtree(old)
    if LIVE.exists():
        LIVE.rename(old)
    DIST.rename(LIVE)
    if old.exists():
        shutil.rmtree(old)
    print(f"{len(pages)}개 페이지 생성 → {LIVE}")

if __name__ == "__main__":
    main()
