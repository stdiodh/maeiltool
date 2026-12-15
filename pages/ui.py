"""여러 페이지가 함께 쓰는 화면 조각. 새 페이지는 HTML을 직접 쓰기 전에 여기 있는 조각부터 씁니다. (GUIDE.md)

- 입력: money_field(금액), num_field(숫자+단위), text_field(영문 페이지용 숫자칸, 통화 기호), date_field, seg(고르기 단추),
  stepper(− 숫자 +), check(체크 상자), DROP(파일 놓는 곳)
- 결과: result(결과 상자+공유, src=기준 한 줄), opts(접는 조건), check_warn(입력 실수 안내), SHARE·SHARE_LATER(공유 단추만), versus_box(A/B 비교)
- 게임: rank_board(랭킹), rec_board(내 기록), g_vs, g_mode, g_top·g_stat, g_cover, g_live, g_btn, g_tools, g_result (id 앞머리 p로 assets/<게임>.js와 이어짐)

lang="en"을 주면 단추·읽어 주는 글이 영어로 나옵니다. id는 assets/site.js·각 페이지 JS가 찾는 이름이라 바꾸면 안 됩니다."""

import re

_T = {"ko": dict(share="결과 공유", less="줄이기", more="늘리기"),
      "en": dict(share="Share result", less="Fewer", more="More")}


# ---------- 입력 ----------
def money_field(id_, label, unit="원", value="", hint=True, extra=""):
    """금액 칸: 쉼표가 붙고, hint 줄에 '3,000만 원'처럼 읽기 쉬운 금액이 나옴 (site.js)"""
    return (f'<div class="field"><label for="{id_}" id="{id_}-lbl">{label}</label><div class="inp">'
            f'<input id="{id_}" class="has-unit" inputmode="numeric" autocomplete="off" value="{value}" placeholder="0">'
            f'<span class="unit">{unit}</span></div>' + (f'<div class="hint" data-hint-for="{id_}"></div>' if hint else "") + extra + '</div>')

def num_field(id_, label, unit, value, step="any", mode="decimal"):
    """숫자+단위 칸 (한국어 페이지)"""
    return (f'<div class="field"><label for="{id_}">{label}</label><div class="inp">'
            f'<input id="{id_}" class="has-unit" type="text" inputmode="{mode}" autocomplete="off" value="{value}">'
            f'<span class="unit">{unit}</span></div></div>')

def text_field(id_, label, unit="", value="", mode="decimal", cur=False):
    """숫자 칸 (영문 페이지): 단위는 없어도 되고, cur=True면 고른 통화 기호(€·£·$)가 붙음"""
    u = f'<span class="unit cur-sym">€</span>' if cur else (f'<span class="unit">{unit}</span>' if unit else "")
    return (f'<div class="field"><label for="{id_}" id="{id_}-lbl">{label}</label><div class="inp">'
            f'<input id="{id_}" class="{"has-unit" if u else ""}" type="text" inputmode="{mode}" autocomplete="off" value="{value}">{u}</div></div>')

def date_field(id_, label, ids=True):
    """날짜 칸. ids=True면 칸(f-<id>)과 이름표(<id>-lbl)에도 id를 붙여 JS가 숨기거나 이름을 바꿀 수 있음"""
    if not ids:
        return f'<div class="field"><label for="{id_}">{label}</label><div class="inp"><input type="date" id="{id_}"></div></div>'
    return f'<div class="field" id="f-{id_}"><label for="{id_}" id="{id_}-lbl">{label}</label><div class="inp"><input type="date" id="{id_}"></div></div>'

def seg(id_, opts, label=None):
    """고르기 단추 묶음. opts = [(값, 글자), ...]. 고른 값은 site.js T.seg로 읽음"""
    btns = "".join(f'<button type="button" data-v="{v}">{t}</button>' for v, t in opts)
    lab = f'<span class="lbl">{label}</span>' if label else ""
    return f'<div class="field" id="{id_}-field">{lab}<div class="seg" id="{id_}" role="group">{btns}</div></div>'

def stepper(id_, label, value, lang="ko"):
    """− 숫자 + 단추 (인원 수 등)"""
    t = _T[lang]
    name = re.sub(r"\s*\(.*?\)", "", label)   # 읽어 주는 이름: '부양가족 수 줄이기' / 'Fewer: People' (괄호 설명은 뺌)
    lab = lambda verb: f"{name} {verb}" if lang == "ko" else f"{verb}: {name}"
    return (f'<div class="field"><span class="lbl">{label}</span><div class="stepper" id="{id_}" data-value="{value}">'
            f'<button type="button" aria-label="{lab(t["less"])}">−</button><output>{value}</output><button type="button" aria-label="{lab(t["more"])}">+</button></div></div>')

def check(id_, text):
    """체크 상자 한 줄 (칸으로 감쌀 때는 '<div class="field">' + check(...) + '</div>')"""
    return f'<label class="ck-row"><input type="checkbox" id="{id_}"> {text}</label>'

DROP = ('<div class="drop" id="drop" role="button" tabindex="0"><b>{t}</b><span>{s}</span></div>'
        '<input type="file" id="pick" {a} hidden>')   # DROP.format(t=큰 글, s=작은 글, a='accept="image/*" multiple')


# ---------- 결과 ----------
def share_box(lang="ko", later=False):
    """결과 공유 단추. later=True면 결과가 나온 뒤에만 보임 (id="share-box")"""
    box = '<div class="btns" id="share-box" hidden>' if later else '<div class="btns">'
    return box + f'<button class="btn ghost" id="share" data-share="">{_T[lang]["share"]}</button></div>'

SHARE, SHARE_LATER = share_box(), share_box(later=True)
SHARE_EN, SHARE_LATER_EN = share_box("en"), share_box("en", later=True)

def result(extra="", lang="ko", src=""):
    """계산 결과 상자 (k 제목, big 큰 숫자, sub 한 줄, lines 자세히) + 공유 단추.
    k·big·sub는 바뀔 때 화면 읽기 프로그램이 읽어 줌. src: 결과 아래 '무엇을 기준으로 계산했는지' 한 줄"""
    s = f'<p class="note src">{src}</p>' if src else ""
    return (f'<div class="result" id="out" hidden><div aria-live="polite" aria-atomic="true"><div class="k" id="k">{extra}</div><div class="big" id="big"></div>'
            f'<div class="sub" id="sub"></div></div><div class="lines" id="lines"></div>{s}</div>' + share_box(lang))

def opts(inner, summary, id_="opts"):
    """자주 안 바꾸는 조건을 한 줄 요약으로 접어 둠 → 결과가 첫 화면에 보이게. 요약은 페이지 JS에서 T.opts(함수)로 갱신"""
    return (f'<details class="opts" id="{id_}"><summary><b>조건 바꾸기</b><span id="{id_}-sum">{summary}</span></summary>'
            f'<div class="opts-in">{inner}</div></details>')

def how_box():
    """결과 아래 접힌 '어떻게 계산했나': 실제 입력값으로 푼 계산 단계와 근거 (assets/site.js T.how가 채움)"""
    return ('<details class="how" id="how"><summary>어떻게 계산했나</summary>'
            '<ol class="how-steps" id="how-steps"></ol><p class="note" id="how-src"></p></details>')

def check_warn(id_="chk"):
    """입력 실수 안내 한 줄 (JS가 글을 넣고 hidden을 풂)"""
    return f'<p class="warn" id="{id_}" hidden></p>'

def versus_box(what):
    """결과 비교 상자 (assets/site.js T.versus). what: '연봉', '대출' 등"""
    return (f'<section class="vs" id="vs" hidden aria-label="{what} 비교"><div class="vs-h"><h2>A와 지금(B) 비교</h2>'
            '<button type="button" class="btn ghost sm" id="vs-x">비교 끝내기</button></div>'
            '<div class="tscroll"><table class="vs-t"><thead><tr><th></th><th scope="col">A (고정)</th><th scope="col">B (지금)</th></tr></thead>'
            '<tbody id="vs-body"></tbody></table></div><p class="hint" id="vs-note"></p></section>')


# ---------- 게임 (p = id 앞머리, 예: "nn" → nn-vs, nn-mode, nn-cover, nn-out ...) ----------
def g_vs(p):
    """친구 도전장 한 줄 (링크로 들어오면 site.js T.challenge가 채움)"""
    return f'<p class="challenge" id="{p}-vs" hidden></p>'

def g_mode(p, t):
    """오늘의 판(모두 같은 판, 랭킹) / 자유 플레이(내 기록만). t에 daily·free 글자"""
    return seg(f"{p}-mode", [("daily", t["daily"]), ("free", t["free"])])

def g_stat(label, id_, value, label_id=None):
    """윗줄 숫자 하나: 작은 이름표 + 큰 숫자. label_id를 주면 이름표를 JS가 바꿈"""
    lab = f'<small id="{label_id}"></small>' if label_id else f'<small>{label}</small>'
    return f'{lab}<b id="{id_}">{value}</b>'

def g_top(left, right, mid=""):
    """판 위 숫자 줄: 왼쪽·가운데(선택)·오른쪽"""
    return f'<div class="g-top"><div>{left}</div>{mid}<div class="r">{right}</div></div>'

def g_cover(p, t):
    """시작 전 판을 가리는 덮개와 시작 단추 (p-cover-p에 JS가 안내를 넣음)"""
    return (f'<div class="mk-cover {p}-cover" id="{p}-cover"><button type="button" class="btn" id="{p}-start">{t["start"]}</button>'
            f'<p id="{p}-cover-p"></p></div>')

def g_live(p):
    """화면 읽기 프로그램용 알림 줄"""
    return f'<p class="sr" id="{p}-live" aria-live="polite"></p>'

def g_btn(id_, label="", ghost=True, hidden=False, cls="", attrs=""):
    return (f'<button type="button" class="btn{" ghost" if ghost else ""}{" " + cls if cls else ""}" id="{id_}"'
            f'{" " + attrs if attrs else ""}{" hidden" if hidden else ""}>{label}</button>')

def g_tools(*btns, cls="g-tools"):
    """판 아래 단추 줄"""
    return f'<div class="{cls}">{"".join(btns)}</div>'

def g_result(p, t, again=None, card=True, cls=""):
    """끝난 뒤 결과 상자: again(다시 하기, None이면 없음, ""면 JS가 글자를 넣음), 공유, 기록 카드 저장"""
    btns = (g_btn(f"{p}-again", again, ghost=False) if again is not None else "") + g_btn(f"{p}-share", t["share"])
    if card: btns += g_btn(f"{p}-card", t["card"], cls="card-btn")
    return (f'<div class="result g-win{" " + cls if cls else ""}" id="{p}-out" hidden><div class="k" id="{p}-k"></div><div class="big" id="{p}-big"></div>'
            f'<div class="sub" id="{p}-sub"></div><div class="btns">{btns}</div></div>')

def rank_board(t, p="mk"):
    """오늘의 랭킹·올해 최고 기록·내 닉네임 (넓은 화면에서는 판 왼쪽, 휴대폰에서는 판 아래). p는 id 앞머리, site.js W.rankBoard가 채움"""
    return (f'<section class="gb-box mk-rank" id="{p}-rank" aria-labelledby="{p}-rank-h"><h2 id="{p}-rank-h">{t["rankh"]}</h2>'
            f'<p class="gb-sub" id="{p}-rank-n">{t["loading"]}</p><p class="gb-strip" id="{p}-rank-y" hidden></p><ol id="{p}-rank-list"></ol>'
            f'<button type="button" class="btn ghost" id="{p}-rank-more" hidden>{t["more"]}</button>'
            # 올해 최고 기록 (기기마다 올해 가장 좋은 기록 하나, 1월 1일에 새로 시작)
            f'<div class="gb-year" id="{p}-yr" hidden><h3 id="{p}-yr-h"></h3><ol id="{p}-yr-list"></ol><p class="gb-sub" id="{p}-yr-me"></p>'
            f'<p class="gb-note">{"Yearly records reset on January 1 (KST)." if t["save"] == "Save" else "올해 기록은 1월 1일에 새로 시작합니다."}</p></div>'
            f'<div class="gb-nick"><small>{t["nickl"]}</small><div class="gb-nick-row"><b id="{p}-nick"></b>'
            f'<button type="button" class="btn ghost" id="{p}-rename"></button></div><p class="gb-me" id="{p}-rank-me"></p>'
            f'<form id="{p}-nick-form" hidden><label class="sr" for="{p}-nick-in">{t["nickl"]}</label><div class="mk-namerow">'
            f'<input id="{p}-nick-in" maxlength="10" autocomplete="nickname" enterkeyhint="done" placeholder="{t["nameph"]}">'
            f'<button class="btn">{t["save"]}</button></div><p class="hint" id="{p}-nick-err" role="alert"></p></form></div></section>')


def rec_board(h, note):
    """랭킹이 없는 게임: 이 기기에 저장된 내 기록"""
    return (f'<section class="gb-box" aria-labelledby="gb-h"><h2 id="gb-h">{h}</h2><dl class="gb-rec" id="gb-rec"></dl>'
            f'<p class="gb-note">{note}</p></section>')
