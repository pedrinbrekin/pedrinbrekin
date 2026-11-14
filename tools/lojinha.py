"""Desenha assets/lojinha.svg: a fachada da loja, de noite, embaixo do cupom.

Tudo em SVG com animacao em CSS, sem nada de fora. Dois dados mudam todo dia:
a senha no painel (o numero do cupom) e o aviso escrito na lousa da calcada.
"""
from __future__ import annotations

import random

W, H = 840, 380

NOITE = "#070A1F"
ESPACO = "#0D1230"
PREDIO = "#0B0F30"
PAREDE = "#1B2356"
BORDA = "#2A3373"
ACO = "#3A4590"
LILAS = "#8B93C9"
LUZ = "#E9ECFF"
AMBAR = "#FFB547"
ACESO = "#FFE2A6"
AZUL = "#4F8CFF"
PORTA = "#2F6BE0"
PAPEL = "#F3F2EC"
TINTA = "#1F2233"
MADEIRA = "#7A4A1E"
GATO = "#E8973A"
VERMELHO = "#FF5A4E"
FOLHA = "#3C7A5B"
BANCO = "#A8642A"

# O mini dono da loja, sentado no banco. Troque aqui para ficar com a sua cara.
PELE = "#E8B48C"
CABELO = "#2B1D14"
MOLETOM = AZUL
CAPUZ = PORTA
OCULOS = False

ESTILO = """
text{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono","Courier New",monospace}
.estrela{animation:cintila 3.2s ease-in-out infinite}
.nuvem{animation:deriva 46s ease-in-out infinite alternate}
.cadente{opacity:0;animation:cai 11s linear infinite}
.janelinha{animation:cintila 7s steps(1) infinite}
.brilho{animation:pulsa 3.4s ease-in-out infinite}
.orbita{transform-origin:176px 172px;animation:gira 2.6s linear infinite}
.orbita2{transform-origin:176px 172px;animation:gira 1.9s linear infinite reverse}
.lampada{animation:cintila 2.4s ease-in-out infinite}
.neon{animation:falha 6s linear infinite}
.toldo{transform-origin:420px 156px;animation:balanca 4.6s ease-in-out infinite alternate}
.cod{transform-box:fill-box;transform-origin:left center}
.cursor{animation:cintila 1s steps(1) infinite}
.vapor{opacity:0;animation:sobe 2.8s ease-out infinite}
.cupominho{transform-box:fill-box;transform-origin:center bottom;animation:sai 5s linear infinite}
.led{animation:cintila .7s steps(1) infinite}
.painel{animation:chama 2.4s steps(1) infinite}
.rabo-p{transform-box:fill-box;transform-origin:left top;animation:abana 1.8s ease-in-out infinite alternate}
.rabo-c{transform-box:fill-box;transform-origin:left bottom;animation:abana 2.1s ease-in-out infinite alternate}
.rabo-d{transform-box:fill-box;transform-origin:right top;animation:abana 2.6s ease-in-out infinite alternate}
.espia{transform-box:fill-box;transform-origin:center bottom;animation:espia 2.6s ease-in-out infinite alternate}
.zz{opacity:0;animation:sono 3.6s ease-out infinite}
.nota{opacity:0;animation:som 3s ease-out infinite}
.cabeca-eu{animation:ritmo .55s ease-in-out infinite alternate}
.olho{animation:piscada 4.4s linear infinite}
.placa-cafe{transform-origin:640px 166px;animation:pendula 3s ease-in-out infinite alternate}
.caminhao{animation:passa 18s linear infinite}
@keyframes cintila{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes deriva{to{transform:translateX(70px)}}
@keyframes cai{0%{opacity:0;transform:translate(660px,26px)}1%{opacity:1}7%{opacity:0;transform:translate(480px,84px)}100%{opacity:0;transform:translate(480px,84px)}}
@keyframes pulsa{0%,100%{opacity:1}50%{opacity:.7}}
@keyframes gira{to{transform:rotate(360deg)}}
@keyframes falha{0%,40%,44%,47%,100%{opacity:1}42%,45.5%{opacity:.3}}
@keyframes balanca{from{transform:skewX(-1.3deg)}to{transform:skewX(1.3deg)}}
@keyframes sobe{0%{opacity:0;transform:translateY(3px)}30%{opacity:.85}100%{opacity:0;transform:translateY(-9px)}}
@keyframes sai{0%{transform:scaleY(0);opacity:1}55%,85%{transform:scaleY(1);opacity:1}96%,100%{transform:scaleY(1);opacity:0}}
@keyframes chama{0%,100%{opacity:1}80%{opacity:.3}}
@keyframes abana{from{transform:rotate(-10deg)}to{transform:rotate(12deg)}}
@keyframes piscada{0%,93%,100%{opacity:1}95%,98%{opacity:0}}
@keyframes espia{from{transform:rotate(-9deg)}to{transform:rotate(9deg)}}
@keyframes sono{0%{opacity:0;transform:translate(0,0)}25%{opacity:.9}100%{opacity:0;transform:translate(6px,-8px)}}
@keyframes som{0%{opacity:0;transform:translate(0,0)}20%{opacity:1}100%{opacity:0;transform:translate(4px,-12px)}}
@keyframes ritmo{to{transform:translateY(1.4px)}}
@keyframes pendula{from{transform:rotate(-5deg)}to{transform:rotate(5deg)}}
@keyframes passa{0%{transform:translateX(-150px)}50%,100%{transform:translateX(880px)}}
__DIGITA__
@media (prefers-reduced-motion:reduce){*{animation:none!important}.vapor{opacity:.6}}
"""


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def txt(x, y, s, tamanho, cor, cw, peso=400, ancora="middle", cls="") -> str:
    classe = f' class="{cls}"' if cls else ""
    return (f'<text x="{x}" y="{y}"{classe} font-size="{tamanho}" font-weight="{peso}" fill="{cor}" text-anchor="{ancora}" '
            f'textLength="{len(s) * cw:.1f}" lengthAdjust="spacingAndGlyphs">{esc(s)}</text>')


def quebrar(texto: str, largura: int = 14, max_linhas: int = 4) -> list[str]:
    linhas, atual = [], ""
    for palavra in texto.split():
        if atual and len(atual) + 1 + len(palavra) > largura:
            linhas.append(atual)
            atual = palavra
        else:
            atual = f"{atual} {palavra}".strip()
    if atual:
        linhas.append(atual)
    return linhas[:max_linhas]


def gato_sentado(x, y, cor, escala=1.0, olhos=TINTA, rabo="chao", espelho=False, cabeca="", mancha="",
                 atraso=0.0, olho_r=1.1) -> str:
    """Gato sentado; (x, y) e o ponto do chao embaixo dele. `rabo` no chao ou pendurado da beirada."""
    sx = -escala if espelho else escala
    forma = "M7 -4q11 3 9 18" if rabo == "pendurado" else "M7 -3q13 0 12 -11"
    cauda = (f'<path class="{"rabo-p" if rabo == "pendurado" else "rabo-c"}" style="animation-delay:-{atraso:.1f}s" '
             f'd="{forma}" fill="none" stroke="{cor}" stroke-width="3.2" stroke-linecap="round"/>')
    orelha = f'<polygon points="6.6,-32 5.4,-40.5 0,-34.5" fill="{mancha}"/>' if mancha else ""
    pinta = f'<ellipse cx="4" cy="-9" rx="4" ry="5" fill="{mancha}"/>' if mancha else ""
    classe = f' class="{cabeca}"' if cabeca else ""
    return (
        f'<g transform="translate({x} {y}) scale({sx} {escala})">{cauda}'
        f'<ellipse cx="0" cy="-12" rx="9" ry="12" fill="{cor}"/>{pinta}'
        f'<g{classe}><circle cx="0" cy="-29" r="7.5" fill="{cor}"/>'
        f'<polygon points="-6.6,-32 -5.4,-40.5 0,-34.5" fill="{cor}"/><polygon points="6.6,-32 5.4,-40.5 0,-34.5" fill="{cor}"/>{orelha}'
        f'<g class="olho" style="animation-delay:-{atraso * 2:.1f}s" fill="{olhos}">'
        f'<circle cx="-2.7" cy="-29.4" r="{olho_r}"/><circle cx="2.7" cy="-29.4" r="{olho_r}"/></g></g></g>'
    )


def gato_deitado(x, y, cor, escala=1.0, dormindo=True, atraso=0.0) -> str:
    """Gato em formato de pao; (x, y) e o meio da base. O rabo cai pela beirada da esquerda."""
    if dormindo:
        olhos = f'<path d="M7.2 -8.6q1 1 2 0M10.8 -8.6q1 1 2 0" fill="none" stroke="{TINTA}" stroke-width=".9" stroke-linecap="round"/>'
    else:
        olhos = (f'<g class="olho" style="animation-delay:-{atraso * 2:.1f}s" fill="{TINTA}">'
                 '<circle cx="8.2" cy="-8.8" r=".9"/><circle cx="11.8" cy="-8.8" r=".9"/></g>')
    return (
        f'<g transform="translate({x} {y}) scale({escala})">'
        f'<path class="rabo-d" style="animation-delay:-{atraso:.1f}s" d="M-12 -4q-6 1 -5 12" fill="none" stroke="{cor}" '
        'stroke-width="3" stroke-linecap="round"/>'
        f'<g fill="{cor}"><ellipse cx="0" cy="-5.5" rx="13" ry="5.5"/><circle cx="10" cy="-8.5" r="5.2"/>'
        '<polygon points="6,-11.5 6.8,-16.5 10,-12.8"/><polygon points="14,-11.5 13.2,-16.5 10,-12.8"/></g>'
        f'{olhos}</g>'
    )


def banco_com_o_dono() -> list[str]:
    """O mini dono no banco da calcada: moletom, fone, notebook no colo e o filhote do lado."""
    oculos = (f'<g fill="none" stroke="{TINTA}" stroke-width=".9"><circle cx="61.8" cy="256.5" r="3.3"/>'
              '<circle cx="70.2" cy="256.5" r="3.3"/><path d="M65.1 256.5h1.8"/></g>') if OCULOS else ""
    return [
        # encosto do banco
        f'<rect x="34" y="276" width="3" height="42" fill="{MADEIRA}"/><rect x="121" y="276" width="3" height="42" fill="{MADEIRA}"/>',
        f'<rect x="30" y="278" width="98" height="5" rx="1.5" fill="{BANCO}"/><rect x="30" y="287" width="98" height="5" rx="1.5" fill="{BANCO}"/>',
        # corpo
        f'<circle cx="66" cy="258" r="14.5" fill="{CAPUZ}"/>',
        f'<rect x="53" y="268" width="26" height="32" rx="9" fill="{MOLETOM}"/>',
        # a elipse no peito do moletom
        f'<ellipse cx="66" cy="275.4" rx="6.6" ry="2.9" fill="none" stroke="{PAPEL}" stroke-width="1.7"/>',
        f'<path d="M55 274q-5 9 0 17M77 274q5 9 0 17" fill="none" stroke="{MOLETOM}" stroke-width="6" stroke-linecap="round"/>',
        # assento, pernas e tenis
        f'<rect x="28" y="297" width="102" height="5" rx="1.5" fill="{BANCO}"/>',
        f'<rect x="36" y="302" width="3" height="16" fill="{MADEIRA}"/><rect x="119" y="302" width="3" height="16" fill="{MADEIRA}"/>',
        f'<rect x="56" y="296" width="8" height="18" rx="3" fill="{ACO}"/><rect x="68" y="296" width="8" height="18" rx="3" fill="{ACO}"/>',
        f'<rect x="54.5" y="312" width="11" height="6" rx="3" fill="{PAPEL}"/><rect x="66.5" y="312" width="11" height="6" rx="3" fill="{PAPEL}"/>',
        # notebook no colo, visto por tras
        '<rect x="52" y="281" width="28" height="18" rx="2" fill="#C9CCE0"/>',
        f'<text class="brilho" x="66" y="293.5" font-size="9" font-weight="700" fill="{AMBAR}" text-anchor="middle">@</text>',
        f'<circle cx="53.5" cy="291.5" r="2.6" fill="{PELE}"/><circle cx="78.5" cy="291.5" r="2.6" fill="{PELE}"/>',
        # cabeca, balancando no ritmo do fone
        '<g class="cabeca-eu">'
        f'<circle cx="66" cy="255" r="11.5" fill="{PELE}"/>'
        f'<path d="M54.5 255a11.5 11.5 0 0 1 23 0q-3-7.5-11.5-6q-8.500-1.500-11.500 6z" fill="{CABELO}"/>'
        f'<path d="M53 256a13 13 0 0 1 26 0" fill="none" stroke="{TINTA}" stroke-width="2.4"/>'
        f'<rect x="50.5" y="251" width="5" height="10" rx="2.4" fill="{AMBAR}"/><rect x="76.5" y="251" width="5" height="10" rx="2.4" fill="{AMBAR}"/>'
        '<circle cx="59.6" cy="260.4" r="1.7" fill="#FF8A7A" opacity=".4"/><circle cx="72.4" cy="260.4" r="1.7" fill="#FF8A7A" opacity=".4"/>'
        f'<g class="olho" fill="{TINTA}"><circle cx="61.8" cy="256.5" r="1.2"/><circle cx="70.2" cy="256.5" r="1.2"/></g>{oculos}'
        f'<path d="M63.2 260.8q2.800 2.300 5.600 0" fill="none" stroke="{TINTA}" stroke-width=".9" stroke-linecap="round"/>'
        '</g>',
        # notas saindo do fone
        f'<g class="nota" fill="{AMBAR}" stroke="{AMBAR}"><ellipse cx="86" cy="246" rx="2" ry="1.5"/><path d="M88 246v-8l4-1" fill="none" stroke-width="1.1"/></g>',
        f'<g class="nota" style="animation-delay:-1.5s" fill="{AZUL}" stroke="{AZUL}"><ellipse cx="44" cy="249" rx="2" ry="1.5"/>'
        '<path d="M46 249v-8l4-1" fill="none" stroke-width="1.1"/></g>',
        # o filhote, de olho no notebook
        gato_sentado(104, 297.5, PAPEL, .62, mancha=GATO, atraso=.9),
    ]


def gatos_da_rua() -> list[str]:
    """Os gatos soltos pela calcada e pelos telhados (os da vitrine e do caminhao ficam junto de cada um)."""
    return [
        gato_sentado(204, 319, "#C9CCE0", .95, rabo="chao", espelho=True, cabeca="espia", atraso=.4),   # cacando os mosquitos do poste
        gato_sentado(622, 319, PAPEL, .9, rabo="chao", espelho=True, atraso=1.3),                        # ao lado da lousa
        gato_sentado(806, 198.5, PREDIO, .42, olhos=AMBAR, rabo="pendurado", atraso=2.1, olho_r=1.9),    # la longe, no predio
    ]


def ceu(rnd: random.Random) -> list[str]:
    el = [f'<rect width="{W}" height="{H}" fill="url(#ceu)"/>']
    for i in range(54):
        x, y = rnd.uniform(10, 830), rnd.uniform(8, 210)
        r, op = rnd.uniform(.5, 1.3), rnd.uniform(.45, .9)
        extra = f' class="estrela" style="animation-delay:-{rnd.uniform(0, 3):.1f}s"' if i % 3 == 0 else ""
        el.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{LUZ}" opacity="{op:.2f}"{extra}/>')
    el += [
        f'<circle cx="706" cy="72" r="46" fill="url(#halo-lua)"/>',
        f'<circle cx="706" cy="72" r="24" fill="{PAPEL}"/>',
        '<circle cx="698" cy="64" r="5" fill="#DEDDD4"/><circle cx="714" cy="80" r="3.4" fill="#DEDDD4"/>'
        '<circle cx="712" cy="62" r="2" fill="#DEDDD4"/>',
        f'<g class="nuvem" fill="{PAREDE}" opacity=".75"><ellipse cx="96" cy="74" rx="34" ry="9"/><ellipse cx="118" cy="66" rx="22" ry="9"/>'
        '<ellipse cx="74" cy="68" rx="16" ry="7"/></g>',
        f'<g class="nuvem" style="animation-duration:62s" fill="{PAREDE}" opacity=".6"><ellipse cx="596" cy="44" rx="30" ry="7"/>'
        '<ellipse cx="614" cy="38" rx="18" ry="7"/></g>',
        f'<g class="cadente"><line x1="0" y1="0" x2="46" y2="-14" stroke="url(#rastro)" stroke-width="1.8" stroke-linecap="round"/></g>',
    ]
    return el


def predios(rnd: random.Random) -> list[str]:
    el = []
    for x, y, w in [(18, 236, 68), (82, 204, 58), (150, 252, 86), (606, 222, 84), (694, 248, 66), (762, 198, 62)]:
        el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{318 - y}" fill="{PREDIO}"/>')
        for jy in range(y + 10, 300, 14):
            for jx in range(x + 8, x + w - 8, 12):
                if rnd.random() < .24:
                    extra = f' class="janelinha" style="animation-delay:-{rnd.uniform(0, 7):.1f}s"' if rnd.random() < .3 else ""
                    el.append(f'<rect x="{jx}" y="{jy}" width="5" height="6" fill="{AMBAR}" opacity=".7"{extra}/>')
    return el


def rua() -> list[str]:
    el = [
        f'<rect y="344" width="{W}" height="36" fill="#0A0D24"/>',
        f'<path d="M0 363H{W}" stroke="{BORDA}" stroke-width="2" stroke-dasharray="22 16"/>',
        f'<rect y="318" width="{W}" height="26" fill="#262E63"/>',
        f'<path d="M0 318.5H{W}" stroke="{ACO}"/>',
    ]
    el.append(f'<path d="{"".join(f"M{x} 319V344" for x in range(30, W, 40))}" stroke="{NOITE}" opacity=".3"/>')
    return el


def poste() -> list[str]:
    el = [
        f'<polygon points="170,170 182,170 240,318 112,318" fill="{AMBAR}" opacity=".06"/>',
        f'<rect x="143" y="310" width="14" height="8" rx="1" fill="{ACO}"/>',
        f'<rect x="148" y="170" width="4" height="142" fill="{ACO}"/>',
        f'<path d="M150 172q0-12 14-12h8" fill="none" stroke="{ACO}" stroke-width="3"/>',
        f'<polygon points="166,160 186,160 182,168 170,168" fill="{ACO}"/>',
        f'<circle class="brilho" cx="176" cy="172" r="46" fill="url(#halo)"/>',
        f'<ellipse cx="176" cy="170" rx="5" ry="3" fill="{ACESO}"/>',
        f'<g class="orbita"><circle cx="191" cy="172" r="1.5" fill="{LUZ}"/></g>',
        f'<g class="orbita2"><circle cx="167" cy="176" r="1.2" fill="{LUZ}"/></g>',
    ]
    # varal de luzinhas do poste ate a quina da loja
    p0, p1, p2 = (152, 184), (194, 208), (230, 158)
    el.append(f'<path d="M{p0[0]} {p0[1]}Q{p1[0]} {p1[1]} {p2[0]} {p2[1]}" fill="none" stroke="{ACO}"/>')
    for i, cor in enumerate([AMBAR, AZUL, PAPEL, AMBAR, AZUL, PAPEL]):
        t = (i + 1) / 7
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        el.append(f'<circle class="lampada" style="animation-delay:-{i * .4:.1f}s" cx="{x:.1f}" cy="{y + 3:.1f}" r="2.6" fill="{cor}"/>')
    return el


def toldo() -> str:
    partes = []
    topo = 356 / 12
    for k in range(12):
        cor = AMBAR if k % 2 == 0 else PAPEL
        xb, xt = 228 + 32 * k, 242 + topo * k
        partes.append(f'<path fill="{cor}" d="M{xt:.1f} 156H{xt + topo:.1f}L{xb + 32} 182A16 16 0 0 1 {xb} 182Z"/>')
    return f'<g class="toldo">{"".join(partes)}<path d="M228 182H612" stroke="{TINTA}" opacity=".18"/></g>'


def vitrine() -> tuple[list[str], str]:
    """A janela com o que acontece la dentro; devolve tambem os keyframes da digitacao."""
    el = [
        f'<rect x="250" y="212" width="172" height="88" rx="3" fill="#0A0E28"/>',
        f'<rect x="255" y="217" width="162" height="78" fill="url(#aceso)"/>',
        f'<rect x="255" y="272" width="162" height="23" fill="{MADEIRA}"/>',
        f'<path d="M255 272.5H417" stroke="{ACESO}" opacity=".5"/>',
        # monitor com codigo sendo digitado
        f'<rect x="300" y="268" width="10" height="5" fill="{ESPACO}"/>',
        f'<rect x="274" y="230" width="62" height="40" rx="3" fill="{ESPACO}"/>',
    ]
    quadros = []
    for i, (larg, cor) in enumerate([(30, AZUL), (20, AMBAR), (38, LUZ), (14, AZUL), (26, AMBAR)]):
        ini = 6 + i * 13
        el.append(f'<rect class="cod" style="animation:digita{i} 7s steps(6) infinite" x="{279 + (6 if i in (1, 2) else 0)}" '
                  f'y="{237 + i * 6}" width="{larg}" height="2.6" rx="1" fill="{cor}"/>')
        quadros.append(f"@keyframes digita{i}{{0%,{ini}%{{transform:scaleX(0)}}{ini + 11}%,94%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}")
    el += [
        f'<rect class="cursor" x="307" y="260.6" width="3" height="3.4" fill="{LUZ}"/>',
        # gato dormindo em cima do monitor
        gato_deitado(304, 231, "#7C84B8", .95, dormindo=True, atraso=.3),
        txt(322, 222, "z", 6.5, TINTA, 4, 700, cls="zz"),
        f'<text class="zz" style="animation-delay:-1.8s" x="327" y="218" font-size="5" font-weight="700" fill="{TINTA}">z</text>',
        # caneca com vapor
        f'<path class="vapor" d="M351 259q-2-3 0-5q2-2 0-5" fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round"/>',
        f'<path class="vapor" style="animation-delay:-1.4s" d="M355 259q2-3 0-5q-2-2 0-5" fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round"/>',
        f'<rect x="348" y="262" width="10" height="10" rx="2" fill="{PAPEL}"/>',
        f'<path d="M358 264q5 3 0 6" fill="none" stroke="{PAPEL}" stroke-width="1.6"/>',
        # a termica do balcao, imprimindo em miniatura
        f'<g class="cupominho"><rect x="381" y="236" width="18" height="24" fill="{PAPEL}"/>'
        f'<path d="M384 241h12M384 245h8M384 249h12M384 253h6" stroke="{TINTA}" stroke-width="1.2"/></g>',
        f'<rect x="372" y="258" width="36" height="14" rx="3" fill="{ESPACO}"/>',
        f'<path d="M378 260.5H402" stroke="#05081A" stroke-width="2" stroke-linecap="round"/>',
        f'<circle class="led" cx="402" cy="267" r="1.5" fill="{AMBAR}"/>',
        # peitoril e a luz que vaza para a calcada
        f'<rect x="246" y="300" width="180" height="5" fill="{BORDA}"/>',
        # gato preto no peitoril, contra a luz
        gato_sentado(264, 301, "#0A0E28", 1.05, olhos=AMBAR, rabo="pendurado", atraso=.7),
    ]
    return el, "\n".join(quadros)


def loja(senha: int) -> tuple[list[str], str]:
    el = [
        f'<rect x="230" y="150" width="380" height="168" fill="{PAREDE}"/>',
        f'<path d="{"".join(f"M230 {y}H610" for y in range(162, 306, 12))}" stroke="{BORDA}" opacity=".55"/>',
        f'<rect x="230" y="306" width="380" height="12" fill="#141A45"/>',
        f'<rect x="230" y="182" width="380" height="20" fill="{NOITE}" opacity=".35"/>',
        # letreiro
        f'<rect x="326" y="138" width="8" height="8" fill="{ACO}"/><rect x="506" y="138" width="8" height="8" fill="{ACO}"/>',
        f'<rect x="300" y="94" width="240" height="48" rx="7" fill="{NOITE}"/>',
        f'<rect class="neon" x="302.5" y="96.5" width="235" height="43" rx="5" fill="none" stroke="{AZUL}" stroke-width="2"/>',
        f'<text x="420" y="122" font-size="20" font-weight="700" fill="{LUZ}" text-anchor="middle" textLength="140" '
        f'lengthAdjust="spacingAndGlyphs">pedro<tspan fill="{AMBAR}">@</tspan>breke</text>',
        txt(420, 134, "SISTEMAS · NOTAS · CAFÉ", 7.5, LILAS, 5.4),
        f'<rect x="222" y="142" width="396" height="10" rx="2" fill="{BORDA}"/>',
        toldo(),
    ]
    janela, quadros = vitrine()
    el += janela
    el += [
        # porta
        f'<rect x="444" y="210" width="72" height="108" fill="#0A0E28"/>',
        f'<rect x="449" y="215" width="62" height="103" fill="{PORTA}"/>',
        f'<rect x="456" y="222" width="48" height="46" rx="2" fill="url(#aceso)"/>',
        f'<rect x="456" y="276" width="48" height="34" rx="2" fill="none" stroke="#1E4FB3" stroke-width="2"/>',
        f'<circle cx="505" cy="272" r="2.4" fill="{AMBAR}"/>',
        f'<path d="M474 222V232M486 222V232" stroke="{TINTA}" stroke-width=".8"/>',
        f'<rect x="460" y="232" width="40" height="15" rx="3" fill="{ESPACO}"/>',
        txt(480, 243, "ABERTO", 8.5, AMBAR, 5.4, 700, cls="neon"),
        f'<rect x="440" y="314" width="80" height="5" fill="{ACO}"/>',
        # painel de senha e plaquinha
        f'<rect x="530" y="214" width="66" height="31" rx="3" fill="#05081A" stroke="{BORDA}"/>',
        txt(563, 223.5, "SENHA", 6.5, LILAS, 4.6),
        txt(563, 239, str(senha), 13.5, VERMELHO, 8.6, 700, cls="painel"),
        f'<rect x="530" y="254" width="66" height="26" rx="2" fill="{PAPEL}"/>',
        txt(563, 264.5, "ACEITAMOS", 6.5, TINTA, 4.4, 700),
        txt(563, 274, "PULL REQUEST", 6.5, TINTA, 4.4),
        # vaso
        f'<g fill="{FOLHA}"><ellipse cx="563" cy="296" rx="3.4" ry="9"/><ellipse cx="556" cy="299" rx="3" ry="8" transform="rotate(-28 556 299)"/>'
        '<ellipse cx="570" cy="299" rx="3" ry="8" transform="rotate(28 570 299)"/></g>',
        '<polygon points="553,304 573,304 570,318 556,318" fill="#A8642A"/>',
        # luz que vaza da vitrine e da porta
        f'<polygon points="255,319 417,319 446,344 228,344" fill="{AMBAR}" opacity=".09"/>',
        f'<polygon points="456,319 504,319 520,344 440,344" fill="{AMBAR}" opacity=".07"/>',
        # gato no beiral
        gato_sentado(585, 143, GATO, rabo="pendurado"),
        # placa do cafe, pendurada
        f'<path d="M610 166H646" stroke="{ACO}" stroke-width="3" stroke-linecap="round"/>',
        f'<g class="placa-cafe"><path d="M633 166V177M647 166V177" stroke="{LILAS}"/>'
        f'<circle cx="640" cy="190" r="15" fill="{ESPACO}" stroke="{AMBAR}" stroke-width="2"/>'
        f'<rect x="633.5" y="188" width="11" height="8.5" rx="2" fill="{PAPEL}"/>'
        f'<path d="M644.5 190q4.5 2.2 0 4.6" fill="none" stroke="{PAPEL}" stroke-width="1.4"/>'
        f'<path d="M637 185q-1.6-2 0-3.6M641.5 185q1.6-2 0-3.6" fill="none" stroke="{AMBAR}" stroke-width="1.1" stroke-linecap="round"/></g>',
    ]
    return el, quadros


def lousa(aviso: str) -> list[str]:
    el = [
        f'<path d="M640 326L648 300M712 326L704 300" stroke="{MADEIRA}" stroke-width="3" stroke-linecap="round"/>',
        f'<polygon points="642,252 710,252 716,324 636,324" fill="{MADEIRA}"/>',
        '<polygon points="647,257 705,257 710,319 642,319" fill="#0A0E28"/>',
        txt(676, 268, "HOJE", 8, AMBAR, 5.4, 700),
        f'<path d="M662 271.5H690" stroke="{AMBAR}" stroke-linecap="round" opacity=".8"/>',
    ]
    linhas = quebrar(aviso)
    y = 283 + (4 - len(linhas)) * 4.5
    for linha in linhas:
        el.append(txt(676, f"{y:.1f}", linha, 7, PAPEL, 4.3))
        y += 9.5
    return el


def caminhao() -> list[str]:
    return [
        '<g class="caminhao">',
        f'<polygon points="76,362 118,354 118,374" fill="{AMBAR}" opacity=".22"/>',
        f'<rect x="0" y="346" width="54" height="23" rx="2" fill="{PAPEL}"/>',
        txt(27, 361, "DEPLOY", 9, TINTA, 6, 700),
        gato_deitado(26, 346.5, GATO, .85, dormindo=False, atraso=1.1),   # carona
        f'<rect x="56" y="352" width="21" height="17" rx="3" fill="{AMBAR}"/>',
        f'<rect x="64" y="355" width="10" height="6" rx="1" fill="{ESPACO}"/>',
        f'<circle cx="14" cy="370" r="5" fill="#05081A" stroke="{LILAS}" stroke-width="1.5"/>',
        f'<circle cx="63" cy="370" r="5" fill="#05081A" stroke="{LILAS}" stroke-width="1.5"/>',
        "</g>",
    ]


def desenhar(senha: int, aviso: str) -> str:
    rnd = random.Random(2020)   # semente fixa: as estrelas ficam no mesmo lugar todo dia
    fachada, quadros = loja(senha)
    cena = ceu(rnd) + predios(rnd) + rua() + poste() + banco_com_o_dono() + fachada + lousa(aviso) + gatos_da_rua() + caminhao()
    corpo = "\n".join(cena)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="lt ld">
<title id="lt">A lojinha do pedro@breke, de noite</title>
<desc id="ld">Fachada de uma loja com toldo listrado e letreiro pedro@breke. Na vitrine, um monitor com código, uma caneca de café e uma impressora térmica imprimindo. Painel com a senha {senha}. No banco da calçada, o dono em miniatura, de moletom e fone, com o notebook no colo e um filhote do lado. Oito gatos espalhados pela cena, um poste com mosquitos em volta, a lousa com o aviso do dia ({esc(aviso.lower())}) e o caminhão do deploy passando na rua.</desc>
<defs>
<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NOITE}"/><stop offset=".85" stop-color="#151C4D"/></linearGradient>
<linearGradient id="aceso" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ACESO}"/><stop offset="1" stop-color="#F4B45A"/></linearGradient>
<linearGradient id="rastro" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{LUZ}"/><stop offset="1" stop-color="{LUZ}" stop-opacity="0"/></linearGradient>
<radialGradient id="halo"><stop offset="0" stop-color="{AMBAR}" stop-opacity=".5"/><stop offset="1" stop-color="{AMBAR}" stop-opacity="0"/></radialGradient>
<radialGradient id="halo-lua"><stop offset=".5" stop-color="{LUZ}" stop-opacity=".16"/><stop offset="1" stop-color="{LUZ}" stop-opacity="0"/></radialGradient>
<clipPath id="moldura"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<style>{ESTILO.replace("__DIGITA__", quadros)}</style>
<g clip-path="url(#moldura)">
{corpo}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="none" stroke="{BORDA}"/>
</svg>
'''
