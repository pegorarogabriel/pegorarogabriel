"""Gera as imagens SVG do README do perfil.

Uso (na raiz do repositório):
    python assets/gerar.py

Para mudar um texto, edite os dados no começo deste arquivo e rode de novo.
Tudo é SVG puro. O GitHub mostra as animações em CSS, mas não deixa a imagem
buscar fonte de fora, então a Space Grotesk vai embutida (assets/fontes/,
licença OFL). O monoespaçado usa a fonte do sistema de quem está vendo.
"""

from __future__ import annotations

import base64
import math
import random
from html import escape
from pathlib import Path

PASTA = Path(__file__).parent

# ---------------------------------------------------------------- paleta
NOITE = "#0d0b12"  # fundo, quase preto arroxeado
NOITE_2 = "#151120"  # fim do gradiente do fundo
CAIXA = "#17131f"  # quadradinhos por cima do fundo
BORDA = "#2b2539"  # borda fina dos quadradinhos
TINTA = "#ece8f4"  # texto principal
LILAS = "#a59dba"  # texto secundário, cinza-lilás
ROXO = "#6b3fd1"  # roxo emo: formas e linhas
ROXO_LUZ = "#9d80ff"  # o mesmo roxo, claro o bastante pra ler no escuro
KOKIRI = "#2a7a5a"  # verde floresta
KOKIRI_LUZ = "#4fb38a"
TERMINAL = "#39ff88"  # verde terminal: só em pontinhos que precisam acender

SG = "'SG', 'Segoe UI', -apple-system, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'Cascadia Code', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"

SEM_MOVIMENTO = """
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"""


# ---------------------------------------------------------------- dados
NOME = "Gabriel Pegoraro"
FRASE = "Engenheiro de processos de dia."
FRASE_2 = "Construtor de ferramentas no resto do tempo."
PROMPT = "~/pegoraro"
REGRA = "regra nº1: um if antes de uma IA"

PROJETOS = {
    "prospector": dict(
        status="PÚBLICO", cor=TERMINAL, titulo="prospector-agente",
        texto="Caça frete em posts públicos e me entrega no Telegram.",
        tags=["Python", "LangGraph", "Claude"],
    ),
    "fretio": dict(
        status="EM PRODUÇÃO", cor=KOKIRI_LUZ, titulo="Fretio",
        texto="Gestão de frota que mostra quanto sobra no fim do mês.",
        tags=["Flask", "JS", "nginx"],
    ),
    "caderno": dict(
        status="CONSTRUINDO", cor=ROXO_LUZ, titulo="Caderno do cliente",
        texto="Vira a conversa com o cliente num mood board editável.",
        tags=["Next.js", "Claude", "Supabase"],
    ),
}

FORA = [
    ("terminal", "no automático", "Viu alguém repetindo tarefa pela décima vez? Vira script."),
    ("mascara", "sem mapa", "Jogo bom é o que te larga perdido até achar o atalho."),
    ("pino", "base", "São Paulo, 25. Engenharia, tech e open source."),
]

SECOES = {
    "projetos": "projetos",
    "fora": "fora do terminal",
}


# ---------------------------------------------------------------- pixel art
# Cada letra é uma cor; ponto é vazio.
TUNICA = [
    "...KK..KK...",
    "..KKKKKKKK..",
    ".KKKKKKKKKK.",
    "KKKKKKKKKKKK",
    "KK.KKKKKK.KK",
    "...KKKKKK...",
    "...BBBLBB...",
    "...KKKKKK...",
    "..KKKKKKKK..",
    "..KKDKKDKK..",
    ".KKKKKKKKKK.",
]
MASCARA = [
    "R.........R",
    "RL.......LR",
    "RLR.....RLR",
    "RRRRRRRRRRR",
    "RR..RRR..RR",
    "RRRRRRRRRRR",
    ".RRRRRRRRR.",
    "..RRRRRRR..",
    "...RRRRR...",
    "....RNR....",
]
TERMINAL_PX = [
    "WWWWWWWWWWW",
    "W.........W",
    "W.G.......W",
    "W..G......W",
    "W.G..GGG..W",
    "W.........W",
    "WWWWWWWWWWW",
]
PINO = [
    "...KKKK...",
    "..KKKKKK..",
    ".KKK..KKK.",
    ".KKK..KKK.",
    "..KKKKKK..",
    "...KKKK...",
    "....KK....",
    ".....K....",
]
CORES_PX = {
    "K": KOKIRI, "D": "#1f5c44", "B": "#1a1424", "L": LILAS,
    "R": ROXO, "N": NOITE, "W": LILAS, "G": TERMINAL,
}


def pixels(mapa: list[str], x: float, y: float, p: float, classe: str = "") -> str:
    cls = f' class="{classe}"' if classe else ""
    rects = [
        f'<rect x="{x + c * p:.1f}" y="{y + r * p:.1f}" width="{p}" height="{p}" fill="{CORES_PX[ch]}"/>'
        for r, linha in enumerate(mapa) for c, ch in enumerate(linha) if ch != "."
    ]
    return f'<g shape-rendering="crispEdges"{cls}>' + "".join(rects) + "</g>"


# ---------------------------------------------------------------- utilidades
def _fonte(peso: int) -> str:
    dados = base64.b64encode((PASTA / "fontes" / f"space-grotesk-{peso}.woff2").read_bytes()).decode()
    return (f"\n  @font-face {{ font-family: 'SG'; font-weight: {peso};"
            f" src: url(data:font/woff2;base64,{dados}) format('woff2'); }}")


FONTES = _fonte(400) + _fonte(700)


def quebra(texto: str, limite: int) -> list[str]:
    """Quebra o texto em linhas de até `limite` caracteres."""
    linhas, atual = [], ""
    for palavra in texto.split():
        if len(atual) + len(palavra) + (1 if atual else 0) > limite:
            linhas.append(atual)
            atual = palavra
        else:
            atual = f"{atual} {palavra}" if atual else palavra
    if atual:
        linhas.append(atual)
    return linhas


def largura_mono(texto: str, tamanho: float) -> float:
    return len(texto) * tamanho * 0.61


def svg(largura: int, altura: int, corpo: str, titulo: str, estilo: str = "", fontes: bool = True) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}" role="img" aria-label="{escape(titulo)}">
<title>{escape(titulo)}</title>
<style>{FONTES if fontes else ""}{estilo}{SEM_MOVIMENTO}
</style>
{corpo}
</svg>
"""


def fundo(largura: int, altura: int, id_: str = "f", rx: int = 16) -> str:
    return f"""<defs>
  <linearGradient id="{id_}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{NOITE}"/><stop offset="1" stop-color="{NOITE_2}"/>
  </linearGradient>
  <filter id="brilho" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="2.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<rect width="{largura}" height="{altura}" rx="{rx}" fill="url(#{id_})"/>
<rect x="0.5" y="0.5" width="{largura - 1}" height="{altura - 1}" rx="{rx}" fill="none" stroke="{BORDA}"/>"""


def particulas(largura: float, altura: float, n: int, semente: int, x0: float = 0, y0: float = 0) -> tuple[str, str]:
    """Pontinhos subindo devagar. Devolve (elementos, css)."""
    rnd = random.Random(semente)
    elementos, css = [], []
    for i in range(n):
        x, y = x0 + rnd.uniform(16, largura - 16), y0 + rnd.uniform(16, altura - 16)
        cor = TERMINAL if i % 7 == 0 else ROXO_LUZ
        dur, atraso = rnd.uniform(10, 18), rnd.uniform(0, 10)
        elementos.append(f'<circle class="p{semente}_{i}" cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(1, 2):.1f}" fill="{cor}"/>')
        css.append(
            f"\n  .p{semente}_{i} {{ opacity: 0; animation: s{semente}_{i} {dur:.1f}s ease-in-out {atraso:.1f}s infinite; }}"
            f"\n  @keyframes s{semente}_{i} {{ 0% {{ opacity: 0; transform: translate(0,0); }} 40% {{ opacity: .7; }}"
            f" 100% {{ opacity: 0; transform: translate({rnd.uniform(-10, 10):.0f}px,-{rnd.uniform(20, 45):.0f}px); }} }}"
        )
    return "\n".join(elementos), "".join(css)


def chip(x: float, y: float, texto: str, cor: str, tam: int = 13) -> str:
    """Etiqueta inclinada (paralelogramo), com o pontinho aceso."""
    w = largura_mono(texto, tam) + len(texto) * 2 + 40
    h = tam + 14
    pontos = f"{x + 7},{y} {x + w + 7},{y} {x + w},{y + h} {x},{y + h}"
    return (f'<polygon points="{pontos}" fill="{cor}" fill-opacity=".10" stroke="{cor}" stroke-opacity=".55"/>'
            f'<circle cx="{x + 17}" cy="{y + h / 2}" r="3.5" fill="{cor}" class="vivo"/>'
            f'<text x="{x + 29}" y="{y + h / 2 + tam * 0.36:.1f}" font-family="{MONO}" font-size="{tam}" letter-spacing="2" fill="{cor}">{escape(texto)}</text>')


CSS_VIVO = """
  .vivo { animation: vivo 3s ease-in-out infinite; }
  @keyframes vivo { 50% { opacity: .25; } }"""


def grava(nome: str, conteudo: str) -> None:
    (PASTA / nome).write_text(conteudo, encoding="utf-8", newline="\n")
    print("gerado", nome)


# ---------------------------------------------------------------- peças
def cabecalho() -> None:
    L, A = 1200, 360
    pts, css_pts = particulas(560, A, 12, 7, x0=0)

    # faixas inclinadas que passam devagar atrás do bloco de código
    faixas = "".join(
        f'<polygon class="fx{i}" points="{x},0 {x + w},0 {x + w - 160},{A} {x - 160},{A}" fill="{ROXO}" fill-opacity="{op}"/>'
        for i, (x, w, op) in enumerate(((860, 70, .10), (960, 26, .14), (1040, 120, .06)))
    )
    css = "".join(
        f"\n  .fx{i} {{ animation: fx{i} {d}s ease-in-out infinite alternate; }}"
        f"\n  @keyframes fx{i} {{ to {{ transform: translateX({dx}px); }} }}"
        for i, (d, dx) in enumerate(((22, 40), (17, -30), (26, 24)))
    )

    # bloco de caracteres: cada coluna tem um brilho que desce sem pressa
    rnd = random.Random(5)
    simbolos = "0123456789abcdef{}<>/=;:+*"
    cols, linhas, x_ini, y_ini, dx, dy = 9, 11, 900, 70, 28, 22
    ciclo = 14
    glifos = []
    for c in range(cols):
        atraso_col = rnd.uniform(0, ciclo)
        for r in range(linhas):
            if rnd.random() < 0.18:
                continue
            g = escape(rnd.choice(simbolos))
            atraso = atraso_col + r * 0.55
            glifos.append(
                f'<text x="{x_ini + c * dx}" y="{y_ini + r * dy}" class="g" style="animation-delay:{atraso:.2f}s"'
                f' font-family="{MONO}" font-size="15" text-anchor="middle">{g}</text>'
            )
    css += f"""
  .g {{ fill: {ROXO_LUZ}; opacity: .16; animation: brilha {ciclo}s linear infinite; }}
  @keyframes brilha {{ 0% {{ fill: {TERMINAL}; opacity: .9; }} 4% {{ fill: {ROXO_LUZ}; opacity: .16; }} 100% {{ fill: {ROXO_LUZ}; opacity: .16; }} }}
  .cursor {{ animation: pisca 1.2s steps(1) infinite; }}
  @keyframes pisca {{ 50% {{ opacity: 0; }} }}
  .tunica {{ animation: flutua 7s ease-in-out infinite; }}
  @keyframes flutua {{ 50% {{ transform: translateY(-4px); }} }}{css_pts}"""

    x_prompt_fim = 72 + largura_mono(PROMPT, 18) + 10
    corpo = f"""{fundo(L, A)}
<clipPath id="corte"><rect width="{L}" height="{A}" rx="16"/></clipPath>
<g clip-path="url(#corte)">{faixas}</g>
{pts}
{''.join(glifos)}
{pixels(TUNICA, 1110, 290, 3.5, "tunica")}
<text x="72" y="84" font-family="{MONO}" font-size="18" fill="{LILAS}">{escape(PROMPT)}</text>
<rect class="cursor" x="{x_prompt_fim:.0f}" y="69" width="10" height="19" fill="{TERMINAL}"/>
<text x="68" y="168" font-family="{SG}" font-size="78" font-weight="700" fill="{TINTA}" letter-spacing="-2">{escape(NOME)}</text>
<text x="72" y="216" font-family="{SG}" font-size="28" fill="{TINTA}">{escape(FRASE)}</text>
<text x="72" y="252" font-family="{SG}" font-size="28" fill="{LILAS}">{escape(FRASE_2)}</text>
<text x="72" y="310" font-family="{MONO}" font-size="16" fill="{LILAS}"><tspan fill="{TERMINAL}">$</tspan> {escape(REGRA)}</text>"""
    grava("cabecalho.svg", svg(L, A, corpo, f"{NOME}: {FRASE} {FRASE_2}", css))


def avatar() -> None:
    """Moldura com monograma. Fica no lugar da foto até ela chegar."""
    L = 300
    c = L / 2
    corpo = f"""{fundo(L, L)}
<circle cx="{c}" cy="{c}" r="108" fill="none" stroke="{ROXO_LUZ}" stroke-opacity=".35" stroke-dasharray="2 8" class="gira"/>
<circle cx="{c}" cy="{c}" r="88" fill="{CAIXA}" stroke="{BORDA}"/>
<text x="{c}" y="{c + 22}" text-anchor="middle" font-family="{SG}" font-size="64" font-weight="700" fill="{TINTA}" letter-spacing="1">GP</text>
<circle cx="{c}" cy="{c + 50}" r="4" fill="{TERMINAL}" class="vivo"/>"""
    css = f"""
  .gira {{ transform-origin: {c}px {c}px; animation: gira 60s linear infinite; }}
  @keyframes gira {{ to {{ transform: rotate(360deg); }} }}{CSS_VIVO}"""
    grava("avatar.svg", svg(L, L, corpo, "Gabriel Pegoraro", css))


def secao(chave: str) -> None:
    """Título de seção em duas versões (fundo claro e escuro do GitHub)."""
    rotulo = SECOES[chave]
    L, A = 1200, 56
    for tema, cor_txt, cor_barra, cor_linha in (
        ("escuro", TINTA, ROXO_LUZ, BORDA),
        ("claro", "#1d1726", ROXO, "#d9d3e6"),
    ):
        texto = f"// {rotulo}"
        x_fim = 44 + largura_mono(texto, 20) + 24
        corpo = f"""<polygon points="12,{A / 2 - 11} 26,{A / 2 - 11} 20,{A / 2 + 11} 6,{A / 2 + 11}" fill="{cor_barra}"/>
<text x="44" y="{A / 2 + 7}" font-family="{MONO}" font-size="20" letter-spacing="1" fill="{cor_txt}"><tspan fill="{cor_barra}">//</tspan> {escape(rotulo)}</text>
<rect x="{x_fim:.0f}" y="{A / 2}" width="{L - x_fim - 8:.0f}" height="1" fill="{cor_linha}"/>"""
        grava(f"secao-{chave}-{tema}.svg", svg(L, A, corpo, rotulo, fontes=False))


# ---------------------------------------------------------------- ilustrações dos cartões
def ilustra_radar(cx: float, cy: float) -> tuple[str, str]:
    aneis = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ROXO_LUZ}" stroke-opacity="{0.12 + i * 0.05:.2f}"/>'
        for i, r in enumerate((86, 62, 38, 14))
    )
    cruz = f'<path d="M{cx - 92},{cy} H{cx + 92} M{cx},{cy - 92} V{cy + 92}" stroke="{ROXO_LUZ}" stroke-opacity=".1"/>'
    a = math.radians(-40)
    varredura = f"""<g class="varre"><path d="M{cx},{cy} L{cx + 86},{cy} A86,86 0 0,0 {cx + 86 * math.cos(a):.1f},{cy + 86 * math.sin(a):.1f} Z" fill="{ROXO}" fill-opacity=".35"/>
<line x1="{cx}" y1="{cy}" x2="{cx + 86}" y2="{cy}" stroke="{ROXO_LUZ}" stroke-width="2"/></g>"""
    rnd = random.Random(2)
    pontos = []
    for _ in range(8):
        ang, dist = rnd.uniform(0, 360), rnd.uniform(22, 80)
        pontos.append(f'<circle cx="{cx + dist * math.cos(math.radians(ang)):.0f}" cy="{cy + dist * math.sin(math.radians(ang)):.0f}" r="2.5" fill="{LILAS}" opacity=".35"/>')
    pontos.append(f'<circle cx="{cx + 44}" cy="{cy - 36}" r="4.5" fill="{TERMINAL}" filter="url(#brilho)" class="vivo"/>')
    css = f"""
  .varre {{ transform-origin: {cx}px {cy}px; animation: varre 9s linear infinite; }}
  @keyframes varre {{ to {{ transform: rotate(360deg); }} }}"""
    return aneis + cruz + varredura + "".join(pontos), css


def ilustra_barras(cx: float, cy: float) -> tuple[str, str]:
    # meses: receita (barra) e o que sobra (parte verde)
    meses = [(0.80, 0.30), (0.78, 0.36), (0.60, 0.28), (0.70, 0.16), (0.63, 0.34), (0.86, 0.44)]
    larg, gap, alt_max = 24, 12, 150
    x0 = cx - (len(meses) * (larg + gap) - gap) / 2
    base = cy + alt_max / 2
    el, css = [f'<line x1="{x0 - 12}" y1="{base}" x2="{x0 + len(meses) * (larg + gap)}" y2="{base}" stroke="{LILAS}" stroke-opacity=".3"/>'], ""
    topo = []
    for i, (receita, sobra) in enumerate(meses):
        x = x0 + i * (larg + gap)
        h, hs = receita * alt_max, sobra * alt_max
        el.append(f'<rect class="b{i}" x="{x:.0f}" y="{base - h:.0f}" width="{larg}" height="{h:.0f}" rx="3" fill="{ROXO}" fill-opacity=".18" stroke="{ROXO_LUZ}" stroke-opacity=".35"/>')
        el.append(f'<rect class="b{i}" x="{x:.0f}" y="{base - hs:.0f}" width="{larg}" height="{hs:.0f}" rx="3" fill="{KOKIRI_LUZ}" fill-opacity=".9"/>')
        topo.append((x + larg / 2, base - hs - 12))
        css += (f"\n  .b{i} {{ transform-origin: {x + larg / 2:.0f}px {base:.0f}px;"
                f" animation: cresce 7s cubic-bezier(.2,.8,.2,1) {0.2 * i:.1f}s infinite; }}")
    d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in topo)
    el.append(f'<path d="{d}" fill="none" stroke="{TERMINAL}" stroke-width="1.5" stroke-dasharray="3 5" opacity=".7"/>')
    css += "\n  @keyframes cresce { 0% { transform: scaleY(0); } 20%, 85% { transform: scaleY(1); } 100% { transform: scaleY(0); } }"
    return "".join(el), css


def ilustra_leque(cx: float, cy: float) -> tuple[str, str]:
    cores = ["#241d33", ROXO, "#8a76c2", "#cfc6e2", "#e9e4f2", KOKIRI_LUZ, KOKIRI]
    el, css = [], ""
    pivo_y = cy + 84
    for i, cor in enumerate(cores):
        ang = -48 + i * 16
        el.append(
            f'<g class="l{i}"><rect x="{cx - 19}" y="{pivo_y - 162}" width="38" height="162" rx="7" fill="{cor}" stroke="{NOITE}" stroke-width="2"/>'
            f'<rect x="{cx - 13}" y="{pivo_y - 154}" width="26" height="8" rx="2" fill="{NOITE}" fill-opacity=".2"/></g>'
        )
        css += (f"\n  .l{i} {{ transform-origin: {cx}px {pivo_y}px; transform: rotate({ang:.1f}deg);"
                f" animation: abre{i} 9s ease-in-out infinite; }}"
                f"\n  @keyframes abre{i} {{ 0%,40%,100% {{ transform: rotate({ang:.1f}deg); }} 60%,75% {{ transform: rotate({ang * 0.15:.1f}deg); }} }}")
    el.append(f'<circle cx="{cx}" cy="{pivo_y - 12}" r="5" fill="{NOITE}" stroke="{TERMINAL}" stroke-width="2"/>')
    return "".join(el), css


def cartao(chave: str, ilustra) -> None:
    p = PROJETOS[chave]
    L, A = 400, 460
    desenho, css = ilustra(L / 2, 128)
    linhas = quebra(p["texto"], 30)
    assert len(linhas) <= 2, f"texto do cartão {chave} passou de 2 linhas"
    tam_titulo = 36 if len(p["titulo"]) <= 14 else 31
    txt = "".join(
        f'<text x="28" y="{362 + i * 30}" font-family="{SG}" font-size="22" fill="{LILAS}">{escape(l)}</text>'
        for i, l in enumerate(linhas)
    )
    tags = f'<text x="28" y="{A - 26}" font-family="{MONO}" font-size="15" fill="{LILAS}" opacity=".75">' + \
        f' <tspan fill="{ROXO_LUZ}">/</tspan> '.join(escape(t) for t in p["tags"]) + "</text>"
    corpo = f"""{fundo(L, A, "f" + chave)}
<rect x="14" y="14" width="{L - 28}" height="232" rx="10" fill="{NOITE}" stroke="{BORDA}"/>
{desenho}
{chip(28, 268, p['status'], p['cor'])}
<text x="28" y="{330}" font-family="{SG}" font-size="{tam_titulo}" font-weight="700" fill="{TINTA}" letter-spacing="-.5">{escape(p['titulo'])}</text>
{txt}
{tags}"""
    grava(f"projeto-{chave}.svg", svg(L, A, corpo, f"{p['titulo']}: {p['texto']}", css + CSS_VIVO))


def fora() -> None:
    """Os três quadradinhos de "fora do terminal"."""
    L, A = 1000, 300
    larg, gap = 312, 18
    icones = {"terminal": TERMINAL_PX, "mascara": MASCARA, "pino": PINO}
    el, css = [], ""
    for i, (icone, titulo, texto) in enumerate(FORA):
        x = i * (larg + gap)
        mapa = icones[icone]
        el.append(f'<rect x="{x + 0.5}" y="0.5" width="{larg - 1}" height="{A - 1}" rx="16" fill="{CAIXA}" stroke="{BORDA}"/>')
        el.append(pixels(mapa, x + 28, 30, 5, f"ic{i}"))
        el.append(f'<text x="{x + 28}" y="136" font-family="{SG}" font-size="30" font-weight="700" fill="{TINTA}" letter-spacing="-.5">{escape(titulo)}</text>')
        linhas = quebra(texto, 24)
        assert len(linhas) <= 3, f"texto de '{titulo}' passou de 3 linhas"
        for k, linha in enumerate(linhas):
            el.append(f'<text x="{x + 28}" y="{180 + k * 31}" font-family="{SG}" font-size="22" fill="{LILAS}">{escape(linha)}</text>')
        css += (f"\n  .ic{i} {{ animation: ic 8s ease-in-out {i * 1.3:.1f}s infinite; }}")
    css += "\n  @keyframes ic { 0%, 70%, 100% { transform: translateY(0); } 80% { transform: translateY(-5px); } 90% { transform: translateY(0); } }"
    grava("fora.svg", svg(L, A, "\n".join(el), "Fora do terminal: " + " ".join(f"{t}: {x}" for _, t, x in FORA), css))


def botoes() -> None:
    for chave, rotulo, simbolo in (
        ("email", "E-MAIL", "@"),
        ("linkedin", "LINKEDIN", "in"),
        ("github", "REPOS", "/"),
    ):
        L, A = 220, 56
        corpo = f"""<polygon points="12,1 {L - 1},1 {L - 12},{A - 1} 1,{A - 1}" fill="{NOITE}" stroke="{ROXO_LUZ}" stroke-opacity=".6" stroke-width="1.5"/>
<text x="38" y="{A / 2 + 6}" text-anchor="middle" font-family="{SG}" font-size="18" font-weight="700" fill="{TERMINAL}">{simbolo}</text>
<text x="{(L + 50) / 2}" y="{A / 2 + 6}" text-anchor="middle" font-family="{MONO}" font-size="16" letter-spacing="3" fill="{TINTA}">{rotulo}</text>"""
        grava(f"botao-{chave}.svg", svg(L, A, corpo, rotulo.capitalize()))


def rodape() -> None:
    L, A = 1200, 70
    corpo = f"""<rect x="0" y="{A / 2}" width="{L / 2 - 150}" height="1" fill="{ROXO_LUZ}" opacity=".25"/>
<rect x="{L / 2 + 150}" y="{A / 2}" width="{L / 2 - 150}" height="1" fill="{ROXO_LUZ}" opacity=".25"/>
<text x="{L / 2}" y="{A / 2 + 6}" text-anchor="middle" font-family="{MONO}" font-size="15" letter-spacing="2" fill="{ROXO_LUZ}">progresso salvo<tspan class="vivo" fill="{TERMINAL}"> ●</tspan></text>"""
    grava("rodape.svg", svg(L, A, corpo, "Progresso salvo.", CSS_VIVO, fontes=False))


if __name__ == "__main__":
    cabecalho()
    avatar()
    for chave in SECOES:
        secao(chave)
    cartao("prospector", ilustra_radar)
    cartao("fretio", ilustra_barras)
    cartao("caderno", ilustra_leque)
    fora()
    botoes()
    rodape()
