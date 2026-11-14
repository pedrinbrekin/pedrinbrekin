"""Reimprime assets/cupom.svg, o cupom animado do README do perfil, e redesenha
assets/lojinha.svg, a fachada que fica embaixo dele (ver tools/lojinha.py).

Uso:
    pip install -r tools/requirements.txt
    python tools/gerar_cupom.py

Os numeros (contribuicoes, sequencias, linguagens) vem da API do GitHub:
  - com GH_TOKEN ou GITHUB_TOKEN no ambiente, usa o token;
  - sem token, tenta o `gh` ja autenticado na maquina;
  - sem nenhum dos dois, imprime o cupom sem a parte de movimento.
Para mudar o que sai impresso, edite os dados logo abaixo e rode de novo.
O SVG final nao depende de nada externo (sem fonte, script ou imagem de fora),
que e o que o GitHub exige para desenhar um SVG dentro do README.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import qrcode
from barcode import Code128

from lojinha import desenhar as desenhar_lojinha

# ----------------------------------------------------------------- dados
USUARIO = "pedrinbrekin"
ID_GITHUB = 68700135
NO_GITHUB_DESDE = date(2020, 7, 23)
URL = f"https://github.com/{USUARIO}"
TITULO = "PEDRO@BREKE"
CABECALHO = ["DESENVOLVEDOR DE SISTEMAS", "MONTE ALTO - SP · BRASIL", f"github.com/{USUARIO}"]

# (descricao, o que faco com isso, preco em cafes)
ITENS = [
    ("DELPHI 10 SEATTLE + FIREBIRD 5", "ERP desktop que roda na nuvem", 12.00),
    ("C# .NET 10 + POSTGRES", "fiscal NF-e/NFC-e, APIs e HUB de licenças", 9.50),
    ("REACT + TYPESCRIPT", "front web e desktop (Electron e Tauri)", 6.00),
    ("RUST + TAURI", "slicer próprio pra impressora 3D", 7.25),
    ("PYTHON", "automação, bots e ferramentas", 4.00),
    ("POWERSHELL + INNO SETUP", "deploy, túneis e instaladores", 3.25),
    ("SEGURANÇA OFENSIVA", "pentest e revisão de código, em laboratório", 5.00),
]

NO_BALCAO = [
    "modernizando módulos Delphi legados",
    "emissor fiscal NF-e / NFC-e em .NET 10",
    "HUB de licenças multi-tenant",
    "slicer em Rust pra impressora 3D",
]

# Uma por dia, na ordem. Cabe ate 44 letras por linha.
AVISOS_DO_DIA = [
    ("PROMOÇÃO: LEVE 2 BUGS, PAGUE 1 HOTFIX", "válida enquanto durarem os estoques"),
    ("TROCAS SOMENTE COM GIT REVERT", "e com o cupom em mãos"),
    ("NÃO ACEITAMOS DEPLOY NA SEXTA", "depois das 17h nem com gerente"),
    ("FUNCIONA NA MINHA MÁQUINA", "não é garantia estendida"),
    ("SORRIA, VOCÊ ESTÁ SENDO VERSIONADO", "git blame guarda tudo"),
    ("FIADO SÓ AMANHÃ", "merge sem review também"),
    ("CONFIRA SEU TROCO", "e o seu WHERE antes do UPDATE"),
    ("PREÇO DE HOJE: 1 CAFÉ POR FEATURE", "prazo apertado paga em dobro"),
    ("PROIBIDO ALIMENTAR O LEGADO", "ele já cresceu demais"),
    ("AQUI TEM TESTE", "pergunte ao caixa"),
    ("CÓDIGO SEM COMENTÁRIO PAGA MEIA", "mentira, paga inteira"),
    ("DEVOLUÇÃO EM ATÉ 7 COMMITS", "depois disso é feature"),
    ("NÃO TEMOS SACOLA", "leve o stack trace na mão"),
    ("ATENDIMENTO PREFERENCIAL", "para quem manda o log junto"),
]

# Linguagens que nao entram na composicao (marcacao, dado, arquivo gerado).
FORA_DA_COMPOSICAO = {"HTML", "CSS", "SCSS", "G-code", "Max", "Batchfile", "Inno Setup", "Dockerfile",
                      "Shell", "PLpgSQL", "TSQL", "Makefile", "Jupyter Notebook"}

DIAS_DA_SEMANA = ["DOMINGO", "SEGUNDA", "TERÇA", "QUARTA", "QUINTA", "SEXTA", "SÁBADO"]
MESES = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]
BRASILIA = timezone(timedelta(hours=-3))

CONSULTA = """
query($login:String!){ user(login:$login){
 repositories(ownerAffiliations:OWNER,isFork:false,first:100){ totalCount
  nodes{ isPrivate languages(first:10,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{name} } } } }
 contributionsCollection{ contributionCalendar{ totalContributions
  weeks{ contributionDays{ date contributionCount weekday } } } } } }
"""

# ----------------------------------------------------------------- medidas
W = 480                 # largura do desenho
CABECA = 86             # altura da impressora
PAPEL_X, PAPEL_W = 40, 400
X0, X1, XC = 60, 420, 240   # 48 colunas de 7,5 px, como bobina de 80 mm
COLUNAS = 48
CW = 7.5
LH = 17

TINTA = "#1F2233"
FRACA = "#62667F"
PAPEL = "#F3F2EC"
ESPACO = "#0D1230"
LUZ = "#E9ECFF"
AMBAR = "#FFB547"
AZUL = "#2F6BE0"
LASER = "#E5352B"
CAFE = "#7A4A1E"


# ----------------------------------------------------------------- numeros
def buscar() -> dict | None:
    """Traz o usuario da API do GitHub, ou None se nao houver como autenticar."""
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    try:
        if token:
            corpo = json.dumps({"query": CONSULTA, "variables": {"login": USUARIO}}).encode()
            req = urllib.request.Request(
                "https://api.github.com/graphql", data=corpo,
                headers={"Authorization": f"bearer {token}", "User-Agent": "cupom-do-perfil"},
            )
            with urllib.request.urlopen(req, timeout=30) as r:
                resposta = json.load(r)
        else:
            saida = subprocess.run(
                ["gh", "api", "graphql", "-f", f"query={CONSULTA}", "-f", f"login={USUARIO}"],
                capture_output=True, text=True, encoding="utf-8", check=True,
            ).stdout
            resposta = json.loads(saida)
        return resposta["data"]["user"]
    except Exception as erro:  # sem rede, sem gh, token sem permissao: imprime sem movimento
        print(f"aviso: sem numeros do GitHub ({type(erro).__name__}); cupom sai sem o movimento", file=sys.stderr)
        return None


def resumir(usuario: dict) -> dict:
    cal = usuario["contributionsCollection"]["contributionCalendar"]
    semanas = [[(d["date"], d["contributionCount"], d["weekday"]) for d in s["contributionDays"]] for s in cal["weeks"]]
    dias = [d for s in semanas for d in s]
    contagens = [c for _, c, _ in dias]

    maior = atual = corrida = 0
    for c in contagens:
        corrida = corrida + 1 if c else 0
        maior = max(maior, corrida)
    fim = contagens if contagens[-1] else contagens[:-1]   # hoje ainda pode estar em branco
    for c in reversed(fim):
        if not c:
            break
        atual += 1

    por_semana = Counter()
    for _, c, wd in dias:
        por_semana[wd] += c
    melhor_data, melhor = max(((d, c) for d, c, _ in dias), key=lambda x: x[1])

    repos = usuario["repositories"]
    partes = Counter()
    for r in repos["nodes"]:
        ling = {e["node"]["name"]: e["size"] for e in r["languages"]["edges"] if e["node"]["name"] not in FORA_DA_COMPOSICAO}
        soma = sum(ling.values())
        for nome, tam in ling.items():   # peso pela raiz do tamanho: repositorio gigante conta mais, mas nao engole o resto
            partes[nome] += tam / soma ** 0.5
    total = sum(partes.values()) or 1
    top = [(n, 100 * v / total) for n, v in partes.most_common(5)]
    resto = 100 - sum(p for _, p in top)
    if resto > 0.05:
        top.append(("OUTRAS", resto))

    return {
        "semanas": semanas,
        "total": cal["totalContributions"],
        "ativos": sum(1 for c in contagens if c),
        "melhor": melhor,
        "melhor_data": date.fromisoformat(melhor_data),
        "atual": atual,
        "maior": maior,
        "dia_forte": DIAS_DA_SEMANA[max(por_semana, key=por_semana.get)],
        "repos": repos["totalCount"],
        "publicos": sum(1 for r in repos["nodes"] if not r["isPrivate"]),
        "linguagens": top,
    }


def dv_mod11(digitos: str) -> int:
    soma, peso = 0, 2
    for d in reversed(digitos):
        soma += int(d) * peso
        peso = 2 if peso == 9 else peso + 1
    resto = soma % 11
    return 0 if resto in (0, 1) else 11 - resto


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def brl(v: float) -> str:
    return f"{v:.2f}".replace(".", ",")


def milhar(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def dias_txt(n: int) -> str:
    return f"{n} DIA" if n == 1 else f"{n} DIAS"


# ----------------------------------------------------------------- desenho
class Papel:
    def __init__(self, y: float):
        self.y = y
        self.el: list[str] = []

    def texto(self, x, s, ancora="start", cls="t", cw=CW, y=None):
        y = self.y if y is None else y
        self.el.append(
            f'<text x="{x}" y="{y:.1f}" class="{cls}" text-anchor="{ancora}" '
            f'textLength="{len(s) * cw:.1f}" lengthAdjust="spacingAndGlyphs">{esc(s)}</text>'
        )

    def centro(self, s, cls="t", cw=CW, avanca=LH):
        self.texto(XC, s, "middle", cls, cw)
        self.y += avanca

    def linha(self, esq, dir_, cls="t", avanca=LH):
        self.texto(X0, esq, "start", cls)
        if dir_:
            self.texto(X1, dir_, "end", cls)
        self.y += avanca

    def pontilhada(self, esq, dir_):
        pontos = "." * (COLUNAS - len(esq) - len(dir_) - 2)
        self.el.append(
            f'<text x="{X0}" y="{self.y:.1f}" class="t" textLength="{COLUNAS * CW:.0f}" lengthAdjust="spacingAndGlyphs">'
            f'{esc(esq)} <tspan class="p">{pontos}</tspan> <tspan class="b">{esc(dir_)}</tspan></text>'
        )
        self.y += LH

    def sub(self, s, x=X0 + 4 * CW):
        self.texto(x, s, "start", "s", 6.6)
        self.y += LH + 2

    def corte(self):
        y = self.y - 8
        self.el.append(f'<line x1="{X0}" x2="{X1}" y1="{y:.1f}" y2="{y:.1f}" class="corte"/>')
        self.y += 12


def fita_de_auditoria(p: Papel, semanas: list) -> None:
    """Calendario de contribuicoes em meio-tom: quanto mais movimento, maior o ponto."""
    passo = (X1 - X0) / len(semanas)
    positivos = sorted(c for s in semanas for _, c, _ in s if c)
    cortes = [positivos[int(len(positivos) * q)] for q in (0.25, 0.5, 0.75)] if positivos else [1, 2, 3]
    raios = [0.55, 1.25, 1.85, 2.45, 3.05]
    niveis: list[list[str]] = [[] for _ in raios]
    y0 = p.y - 8
    rotulos, ultimo_mes, ultimo_x = [], None, -99.0
    for i, semana in enumerate(semanas):
        mes = int(semana[0][0][5:7])
        x_sem = X0 + i * passo
        if mes != ultimo_mes and ultimo_mes is not None and x_sem - ultimo_x > 22 and x_sem + 16 <= X1:
            rotulos.append((x_sem, MESES[mes - 1]))
            ultimo_x = x_sem
        ultimo_mes = mes
        for _, c, wd in semana:
            nivel = 0 if not c else 1 + sum(c > k for k in cortes)
            niveis[nivel].append(f"M{x_sem + passo / 2:.1f} {y0 + (wd + .5) * passo:.1f}h0")
    for nivel, pontos in enumerate(niveis):
        if pontos:
            cls = "pt0" if nivel == 0 else "pt"
            p.el.append(f'<path class="{cls}" stroke-width="{raios[nivel] * 2:.2f}" d="{"".join(pontos)}"/>')
    p.y = y0 + 7 * passo + 12
    for x, nome in rotulos:
        p.texto(f"{x:.1f}", nome, "start", "m", 5.2)
    p.y += LH


def barras_de_linguagem(p: Papel, linguagens: list) -> None:
    gomos, larg, vao = 24, 6, 2
    x_barra = X0 + 13 * CW
    for nome, pct in linguagens:
        p.texto(X0, nome.upper()[:12], "start", "t")
        cheios = max(1, round(gomos * pct / 100))
        y = p.y - 9
        on = "".join(f"M{x_barra + g * (larg + vao):.1f} {y}h{larg}v9h-{larg}z" for g in range(cheios))
        off = "".join(f"M{x_barra + g * (larg + vao):.1f} {y + 7}h{larg}v2h-{larg}z" for g in range(cheios, gomos))
        p.el.append(f'<path class="tinta" d="{on}"/>')
        if off:
            p.el.append(f'<path class="tinta" opacity=".35" d="{off}"/>')
        p.texto(X1, f"{pct:.1f}%".replace(".", ","), "end", "t b")
        p.y += LH


def montar(resumo: dict | None, agora: datetime) -> tuple[str, str, int, str]:
    hoje = agora.date()
    numero = (hoje - NO_GITHUB_DESDE).days          # um cupom por dia de GitHub
    anos = hoje.year - NO_GITHUB_DESDE.year - ((hoje.month, hoje.day) < (NO_GITHUB_DESDE.month, NO_GITHUB_DESDE.day))
    aviso = AVISOS_DO_DIA[hoje.toordinal() % len(AVISOS_DO_DIA)]

    # Chave de acesso no formato da NF-e (44 digitos), so com dado publico:
    # cUF 35 (SP) + AAMM da emissao + "CNPJ" = id publico do GitHub + modelo 55
    # + serie 001 + numero do cupom + tpEmis 1 + cNF ("pedro" no teclado do
    # telefone) + digito verificador em modulo 11, como na nota de verdade.
    sem_dv = f"35{hoje:%y%m}{ID_GITHUB:014d}55001{numero:09d}100073376"
    chave = sem_dv + str(dv_mod11(sem_dv))
    assert len(chave) == 44

    p = Papel(CABECA + 46)

    # cabecalho
    p.texto(XC, TITULO, "middle", "titulo", 22)
    p.y += 24
    p.centro(CABECALHO[0], "t b")
    for linha in CABECALHO[1:]:
        p.centro(linha)
    p.y += 4
    p.corte()
    p.centro("DOCUMENTO AUXILIAR DO DESENVOLVEDOR", "t b")
    p.centro("*** NÃO É DOCUMENTO FISCAL ***")
    p.y += 4
    p.corte()
    p.linha(f"CUPOM Nº {numero:09d} · SÉRIE 001", "CAIXA 01")
    p.linha(f"EMISSÃO {agora:%d/%m/%Y %H:%M}", "VIA DO VISITANTE")
    p.linha("GITHUB DO CONSUMIDOR", "NÃO INFORMADO")
    p.y += 4
    p.corte()
    p.linha("#   DESCRIÇÃO", "CAFÉS", "t b")
    p.y += 4
    p.corte()

    # itens
    for i, (nome, uso, preco) in enumerate(ITENS, 1):
        p.linha(f"{i:03d} {nome}", brl(preco))
        p.sub(uso)
    p.y += 2
    p.corte()

    # totais (o carimbo cai aqui)
    subtotal = sum(preco for _, _, preco in ITENS)
    p.linha("QTD. TOTAL DE ITENS", str(len(ITENS)))
    p.linha(f"DESCONTO FIDELIDADE ({anos} ANOS)", f"-{brl(anos)}")
    p.linha("TOTAL EM CAFÉS", brl(subtotal - anos), "t b")
    y_carimbo = p.y - 2
    p.linha("FORMA DE PAGAMENTO", "PULL REQUEST")
    p.linha("TROCO", "0 BUGS*")
    p.texto(X1, "* assim espero", "end", "s", 6.6)
    p.y += LH + 2
    p.corte()

    # movimento do caixa: numeros reais do GitHub
    if resumo:
        p.linha("MOVIMENTO DO CAIXA", "ÚLTIMOS 12 MESES", "t b")
        p.pontilhada("CONTRIBUIÇÕES", milhar(resumo["total"]))
        p.pontilhada("DIAS COM MOVIMENTO", str(resumo["ativos"]))
        p.pontilhada(f"MELHOR DIA ({resumo['melhor_data']:%d/%m})", milhar(resumo["melhor"]))
        p.pontilhada("SEQUÊNCIA ATUAL", dias_txt(resumo["atual"]))
        p.pontilhada("MAIOR SEQUÊNCIA", dias_txt(resumo["maior"]))
        p.pontilhada("DIA MAIS FORTE", resumo["dia_forte"])
        p.pontilhada("REPOSITÓRIOS", f"{resumo['repos']} ({resumo['publicos']} PÚBLICOS)")
        p.y += 6
        p.linha("FITA DE AUDITORIA", f"{len(resumo['semanas'])} SEMANAS", "t b", avanca=LH + 2)
        fita_de_auditoria(p, resumo["semanas"])
        p.corte()
        p.linha("COMPOSIÇÃO APROX. DO CÓDIGO", "", "t b")
        barras_de_linguagem(p, resumo["linguagens"])
        p.sub("repositório gigante pesa menos · fonte: API do GitHub", x=X0)
        p.corte()

    # no balcao (a mancha de cafe cai aqui)
    y_mancha = p.y + 22
    p.linha("NO BALCÃO AGORA", "", "t b")
    for linha in NO_BALCAO:
        p.linha(f"> {linha}", "")
    p.y += 4
    p.corte()

    # chave de acesso + codigo de barras (Code 128, o mesmo do DANFE)
    rotulo = "CHAVE DE ACESSO"
    xk = XC - len(rotulo) * CW / 2 - 24
    yk = p.y - 4
    p.el.append(
        f'<g class="chavinha" transform="translate({xk:.1f},{yk:.1f})">'
        '<circle cx="4" cy="0" r="3.6"/><path d="M7.6 0H18M14 0v3.4M17.2 0v2.6"/></g>'
    )
    p.centro(rotulo, "t b")
    p.centro(" ".join(chave[i:i + 4] for i in range(0, 44, 4)), "t", 6.6, avanca=10)

    modulos = Code128(chave).build()[0]
    passo = (X1 - X0) / len(modulos)
    barras, i = [], 0
    while i < len(modulos):
        if modulos[i] == "1":
            j = i
            while j < len(modulos) and modulos[j] == "1":
                j += 1
            barras.append(f"M{X0 + i * passo:.2f} {p.y:.1f}h{(j - i) * passo:.2f}v40h-{(j - i) * passo:.2f}z")
            i = j
        else:
            i += 1
    p.el.append(f'<path class="tinta" d="{"".join(barras)}"/>')
    p.el.append(f'<rect class="laser" x="{X0 - 1}" y="{p.y - 4:.1f}" width="2" height="48" rx="1"/>')
    p.y += 40 + LH
    p.centro("chave válida, pode conferir o dígito verificador", "s", 6.6, avanca=LH + 4)
    p.centro("PROTOCOLO DE AUTORIZAÇÃO", "t b")
    p.centro("100 · AUTORIZADO O USO DO DEV")
    p.y += 4
    p.corte()

    # QR code de verdade, aponta para o perfil
    qr = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(URL)
    qr.make(fit=True)
    matriz = qr.get_matrix()
    lado = 3
    yq = p.y - 6
    quad = []
    for r, fileira in enumerate(matriz):
        c = 0
        while c < len(fileira):
            if fileira[c]:
                f = c
                while f < len(fileira) and fileira[f]:
                    f += 1
                quad.append(f"M{X0 + c * lado} {yq + r * lado:.1f}h{(f - c) * lado}v{lado}h-{(f - c) * lado}z")
                c = f
            else:
                c += 1
    p.el.append(f'<path class="tinta" d="{"".join(quad)}"/>')
    tam = len(matriz) * lado
    xt = X0 + tam + 18
    ym = yq + tam / 2
    p.texto(xt, "CONSULTE PELA CHAVE EM", "start", "t b", y=ym - 14)
    p.texto(xt, f"github.com/{USUARIO}", "start", "t", y=ym + 4)
    p.texto(xt, "ou aponte a câmera pro QR code", "start", "s", 6.6, y=ym + 22)
    p.y = yq + tam + 26
    p.corte()

    # aviso do dia, como plaquinha de balcao
    p.el.append(f'<rect x="{X0}" y="{p.y - 14:.1f}" width="{X1 - X0}" height="44" rx="3" class="placa-aviso"/>')
    p.y += 3
    p.centro(aviso[0], "t b")
    p.centro(aviso[1], "s", 6.6, avanca=LH + 16)
    p.centro("OBRIGADO PELA VISITA", "t b")
    p.centro("VOLTE SEMPRE :)")
    fim = p.y + 6

    # papel com a borda de baixo picotada
    topo = CABECA - 16
    dente = 8
    pts = [f"M{PAPEL_X} {topo}H{PAPEL_X + PAPEL_W}V{fim:.0f}"]
    for k in range(1, PAPEL_W // dente + 1):
        x = PAPEL_X + PAPEL_W - k * dente
        pts.append(f"L{x + dente / 2:.0f} {fim + 6:.0f}L{x} {fim:.0f}")
    pts.append("Z")
    contorno = "".join(pts)
    H = int(fim + 30)
    curso = fim + 10 - topo   # quanto o papel percorre ao sair

    carimbo = (
        f'<g transform="translate(262 {y_carimbo:.0f}) rotate(-8)"><g class="carimbo">'
        '<rect x="-63" y="-24" width="126" height="48" rx="6" fill="none" stroke-width="2.8"/>'
        '<rect x="-58" y="-19" width="116" height="38" rx="3.5" fill="none" stroke-width="1"/>'
        '<text y="2" text-anchor="middle" class="c1" textLength="102" lengthAdjust="spacingAndGlyphs">AUTORIZADO</text>'
        '<text y="13" text-anchor="middle" class="c2" textLength="92" lengthAdjust="spacingAndGlyphs">cStat 100 · uso do dev</text>'
        "</g></g>"
    )
    mancha = (
        f'<g clip-path="url(#folha)"><g class="mancha" transform="translate({PAPEL_X + PAPEL_W - 34} {y_mancha:.0f})" filter="url(#borrao)">'
        '<circle r="31" fill="none" stroke-width="5.5"/><circle r="26.5" fill="none" stroke-width="1.2" opacity=".6"/>'
        '<circle r="28" stroke="none" opacity=".16"/><circle cx="-44" cy="27" r="2.6" stroke="none"/>'
        '<circle cx="-50" cy="20" r="1.2" stroke="none"/></g></g>'
    )

    t_imp = round(curso / 210, 1)   # segundos de impressao, no ritmo de uma termica preguicosa
    atraso = 0.7
    fim_imp = atraso + t_imp

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="tt dd">
<title id="tt">Cupom do pedro@breke saindo de uma impressora térmica</title>
<desc id="dd">Desenvolvedor de sistemas em Monte Alto, SP. Itens: {"; ".join(n for n, _, _ in ITENS)}. Chave de acesso {chave}.</desc>
<!-- Achou o fonte do cupom. Pode conferir o digito verificador: modulo 11, pesos de 2 a 9. Obrigado pela visita. -->
<defs>
<linearGradient id="corpo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B2356"/><stop offset=".55" stop-color="{ESPACO}"/></linearGradient>
<linearGradient id="bobina" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#DEDDD4"/><stop offset=".06" stop-color="{PAPEL}"/><stop offset=".94" stop-color="{PAPEL}"/><stop offset="1" stop-color="#DEDDD4"/></linearGradient>
<linearGradient id="boca" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05081A" stop-opacity=".55"/><stop offset="1" stop-color="#05081A" stop-opacity="0"/></linearGradient>
<filter id="sombra" x="-10%" y="-2%" width="120%" height="106%"><feDropShadow dx="0" dy="5" stdDeviation="7" flood-color="#05081A" flood-opacity=".3"/></filter>
<filter id="borrao" x="-40%" y="-40%" width="180%" height="180%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="7"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>
<clipPath id="saida"><rect x="0" y="{CABECA - 13}" width="{W}" height="{H}"/></clipPath>
<clipPath id="folha"><path d="{contorno}"/></clipPath>
</defs>
<style>
text{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono","Courier New",monospace}}
.t{{font-size:12.5px;fill:{TINTA}}}
.b{{font-weight:700}}
.p{{fill:{FRACA};opacity:.6}}
.s{{font-size:11px;fill:{FRACA}}}
.m{{font-size:8.5px;fill:{FRACA}}}
.titulo{{font-size:30px;font-weight:700;fill:{TINTA}}}
.tinta{{fill:{TINTA}}}
.pt{{stroke:{TINTA};stroke-linecap:round;fill:none}}
.pt0{{stroke:{FRACA};stroke-linecap:round;fill:none;opacity:.5}}
.corte{{stroke:{TINTA};stroke-width:1;stroke-dasharray:5 3;opacity:.65}}
.placa-aviso{{fill:none;stroke:{TINTA};stroke-width:1.2;stroke-dasharray:2 3}}
.chavinha{{fill:none;stroke:{TINTA};stroke-width:1.6;stroke-linecap:round}}
.mancha{{stroke:{CAFE};fill:{CAFE};opacity:.17;mix-blend-mode:multiply}}
.marca{{font-size:22px;font-weight:700;fill:{LUZ}}}
.placa{{font-size:9.5px;fill:#8B93C9}}
.estado{{font-size:10px;font-weight:700;fill:{AMBAR}}}
.carimbo{{stroke:{AZUL};fill:{AZUL};opacity:.82;mix-blend-mode:multiply;animation:bate .28s cubic-bezier(.2,1.4,.4,1) {fim_imp + .35:.2f}s both}}
.carimbo text{{stroke:none}}
.c1{{font-size:17px;font-weight:700}}
.c2{{font-size:8px;font-weight:700}}
.papel{{animation:imprime {t_imp}s steps({int(curso / 15)},end) {atraso}s both}}
.laser{{fill:{LASER};opacity:0;animation:acende .2s linear {fim_imp + .9:.2f}s forwards,varre 2.4s ease-in-out {fim_imp + .9:.2f}s infinite alternate}}
.led-a{{animation:pisca .32s steps(1) infinite,some .01s linear {fim_imp:.2f}s forwards}}
.led-b{{opacity:0;animation:surge .01s linear {fim_imp:.2f}s forwards,respira 2.6s ease-in-out {fim_imp:.2f}s infinite}}
.txt-a{{animation:some .01s linear {fim_imp:.2f}s forwards}}
.txt-b{{opacity:0;animation:surge .01s linear {fim_imp:.2f}s forwards}}
@keyframes imprime{{from{{transform:translateY(-{curso:.0f}px)}}to{{transform:translateY(0)}}}}
@keyframes bate{{from{{opacity:0;transform:scale(2.4)}}to{{opacity:.82;transform:scale(1)}}}}
@keyframes varre{{from{{transform:translateX(0)}}to{{transform:translateX({X1 - X0}px)}}}}
@keyframes acende{{to{{opacity:.75}}}}
@keyframes pisca{{0%{{opacity:1}}50%{{opacity:.25}}}}
@keyframes some{{to{{opacity:0;visibility:hidden}}}}
@keyframes surge{{to{{opacity:1}}}}
@keyframes respira{{0%,100%{{opacity:1}}50%{{opacity:.55}}}}
@media (prefers-reduced-motion:reduce){{.papel,.carimbo,.laser,.led-a,.led-b,.txt-a,.txt-b{{animation:none}}.led-a,.txt-a,.laser{{opacity:0}}.led-b,.txt-b{{opacity:1}}}}
</style>
<rect width="{W}" height="{CABECA}" rx="16" fill="url(#corpo)"/>
<rect x=".5" y=".5" width="{W - 1}" height="{CABECA - 1}" rx="15.5" fill="none" stroke="#2A3373"/>
<text x="26" y="38" class="marca" textLength="165" lengthAdjust="spacingAndGlyphs">pedro<tspan fill="{AMBAR}">@</tspan>breke</text>
<text x="26" y="55" class="placa" textLength="252" lengthAdjust="spacingAndGlyphs">TÉRMICA 80 MM · MOD. PB-2020 · MONTE ALTO/SP</text>
<circle class="led-a" cx="{W - 30}" cy="31" r="4.5" fill="{AMBAR}"/>
<circle class="led-b" cx="{W - 30}" cy="31" r="4.5" fill="{AMBAR}"/>
<text class="estado txt-a" x="{W - 42}" y="34.5" text-anchor="end" textLength="78" lengthAdjust="spacingAndGlyphs">IMPRIMINDO</text>
<text class="estado txt-b" x="{W - 42}" y="34.5" text-anchor="end" textLength="47" lengthAdjust="spacingAndGlyphs">PRONTO</text>
<rect x="28" y="{CABECA - 20}" width="{W - 56}" height="11" rx="5.5" fill="#05081A"/>
<g clip-path="url(#saida)"><g class="papel">
<path d="{contorno}" fill="url(#bobina)" filter="url(#sombra)"/>
{mancha}
{chr(10).join(p.el)}
{carimbo}
</g></g>
<rect x="{PAPEL_X}" y="{CABECA - 13}" width="{PAPEL_W}" height="16" fill="url(#boca)"/>
</svg>
'''
    return svg, versao_texto(resumo, agora, numero, anos, aviso), numero, aviso[0]


def nome_legivel(nome: str) -> str:
    texto = nome.title()
    for errado, certo in ((".Net", ".NET"), ("Typescript", "TypeScript"), ("Powershell", "PowerShell")):
        texto = texto.replace(errado, certo)
    return texto


def versao_texto(resumo, agora, numero, anos, aviso) -> str:
    """O mesmo cupom em Markdown, para leitor de tela e para quem prefere texto."""
    lin = [
        f"**pedro@breke** · desenvolvedor de sistemas · Monte Alto, SP · cupom nº {numero}, emitido em {agora:%d/%m/%Y}",
        "",
        "| # | Com o que trabalho | Para quê | Cafés |",
        "|---|---|---|---:|",
    ]
    for i, (nome, uso, preco) in enumerate(ITENS, 1):
        lin.append(f"| {i:03d} | {nome_legivel(nome)} | {uso} | {brl(preco)} |")
    total = sum(preco for _, _, preco in ITENS) - anos
    lin += ["", f"Desconto fidelidade ({anos} anos de GitHub): -{brl(anos)}. Total: {brl(total)} cafés. "
                "Pagamento em pull request, troco de 0 bugs (assim espero)."]
    if resumo:
        linguagens = ", ".join(f"{n.title() if n == 'OUTRAS' else n} {pct:.1f}%".replace(".", ",") for n, pct in resumo["linguagens"])
        lin += [
            "",
            "**Movimento do caixa, últimos 12 meses**",
            "",
            f"- {milhar(resumo['total'])} contribuições em {resumo['ativos']} dias com movimento",
            f"- melhor dia: {milhar(resumo['melhor'])} contribuições em {resumo['melhor_data']:%d/%m/%Y}",
            f"- sequência atual de {dias_txt(resumo['atual']).lower()}, maior sequência de {dias_txt(resumo['maior']).lower()}",
            f"- dia mais forte da semana: {resumo['dia_forte'].lower()}",
            f"- {resumo['repos']} repositórios, {resumo['publicos']} públicos",
            f"- composição aproximada do código (repositório gigante pesa menos): {linguagens}",
        ]
    lin += ["", "**No balcão agora:** " + "; ".join(NO_BALCAO) + ".", "",
            f"Aviso do dia: {aviso[0].capitalize()} ({aviso[1]})."]
    return "\n".join(lin)


def atualizar_readme(raiz: Path, texto: str) -> None:
    readme = raiz / "README.md"
    if not readme.exists():
        return
    atual = readme.read_text(encoding="utf-8")
    novo = re.sub(r"(<!-- cupom:inicio -->).*?(<!-- cupom:fim -->)", lambda m: f"{m[1]}\n\n{texto}\n\n{m[2]}", atual, flags=re.S)
    if novo != atual:
        readme.write_text(novo, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    raiz = Path(__file__).resolve().parent.parent
    destino = Path(sys.argv[1]) if len(sys.argv) > 1 else raiz / "assets" / "cupom.svg"
    usuario = buscar()
    svg, texto, numero, aviso = montar(resumir(usuario) if usuario else None, datetime.now(BRASILIA))
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(svg, encoding="utf-8", newline="\n")
    (destino.parent / "lojinha.svg").write_text(desenhar_lojinha(numero, aviso), encoding="utf-8", newline="\n")
    atualizar_readme(raiz, texto)
    print(f"ok: {destino}")
