"""여러 페이지가 함께 쓰는 화면 조각: 입력칸, 고르기 단추, 결과 상자, 공유 단추, 파일 놓는 곳 등.
새 페이지는 HTML을 직접 쓰기 전에 여기에 있는 조각부터 씁니다. (GUIDE.md)"""


def money_field(id_, label, unit="원", value="", hint=True, extra=""):
    return (f'<div class="field"><label for="{id_}" id="{id_}-lbl">{label}</label><div class="inp">'
            f'<input id="{id_}" class="has-unit" inputmode="numeric" autocomplete="off" value="{value}" placeholder="0">'
            f'<span class="unit">{unit}</span></div>' + (f'<div class="hint" data-hint-for="{id_}"></div>' if hint else "") + extra + '</div>')

def num_field(id_, label, unit, value, step="any", mode="decimal"):
    return (f'<div class="field"><label for="{id_}">{label}</label><div class="inp">'
            f'<input id="{id_}" class="has-unit" type="text" inputmode="{mode}" autocomplete="off" value="{value}">'
            f'<span class="unit">{unit}</span></div></div>')

def seg(id_, opts, label=None):
    btns = "".join(f'<button type="button" data-v="{v}">{t}</button>' for v, t in opts)
    lab = f'<span class="lbl">{label}</span>' if label else ""
    return f'<div class="field" id="{id_}-field">{lab}<div class="seg" id="{id_}" role="group">{btns}</div></div>'

def stepper(id_, label, value):
    return (f'<div class="field"><span class="lbl">{label}</span><div class="stepper" id="{id_}" data-value="{value}">'
            f'<button type="button" aria-label="줄이기">−</button><output>{value}</output><button type="button" aria-label="늘리기">+</button></div></div>')

def versus_box(what):
    """결과 비교 상자 (assets/site.js T.versus). what: '연봉', '대출' 등"""
    return (f'<section class="vs" id="vs" hidden aria-label="{what} 비교"><div class="vs-h"><h3>A와 지금(B) 비교</h3>'
            '<button type="button" class="btn ghost sm" id="vs-x">비교 끝내기</button></div>'
            '<div class="tscroll"><table class="vs-t"><thead><tr><th></th><th scope="col">A (고정)</th><th scope="col">B (지금)</th></tr></thead>'
            '<tbody id="vs-body"></tbody></table></div><p class="hint" id="vs-note"></p></section>')

def result(extra=""):
    return (f'<div class="result" id="out" hidden><div class="k" id="k">{extra}</div><div class="big" id="big"></div>'
            '<div class="sub" id="sub"></div><div class="lines" id="lines"></div></div>'
            '<div class="btns"><button class="btn ghost" id="share" data-share="">결과 공유</button></div>')

def date_field(id_, label):
    return f'<div class="field" id="f-{id_}"><label for="{id_}" id="{id_}-lbl">{label}</label><div class="inp"><input type="date" id="{id_}"></div></div>'

SHARE = '<div class="btns"><button class="btn ghost" id="share" data-share="">결과 공유</button></div>'

SHARE_LATER = SHARE.replace('<div class="btns">', '<div class="btns" id="share-box" hidden>')   # 결과가 나온 뒤에만 보임

DROP = ('<div class="drop" id="drop" role="button" tabindex="0"><b>{t}</b><span>{s}</span></div>'
        '<input type="file" id="pick" {a} hidden>')
