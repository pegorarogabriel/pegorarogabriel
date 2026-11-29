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
PROMPT = "~/pegoraro"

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

SOBRE_TITULO = "Oi, eu sou o Gabriel."
SOBRE = [
    "Aprendi a programar no técnico, fui estudar marketing na USP",
    "e me encontrei no meio do caminho: nos processos.",
    "Hoje desenho soluções e lidero um time técnico em operações.",
    "Fora do expediente, construo as minhas próprias ferramentas.",
]
SOBRE_PE = "São Paulo, 25"

# a trilha da carreira: (quando, o quê, uma linha)
TRILHA_TITULO = "de 2017 pra cá"
TRILHA = [
    ("2017", "técnico em informática", "primeiro código. não larguei mais."),
    ("2021", "processos", "virei o chato do \"por que isso é feito à mão?\""),
    ("2023", "primeiro robô", "três pessoas no ctrl+c / ctrl+v viraram 30 min."),
    ("2025", "engenheiro de processos", "eu desenho a máquina, o time monta."),
]
TRILHA_RODAPE = "CENTRO · SP"

FORA_TEXTO = ("Videogame, principalmente os que te largam num mundo sem mapa e deixam você se perder "
              "até entender como ele funciona. Você morre, volta, acha um atalho que estava ali o tempo todo.")

# desenho de cada projeto: peças de cima pra baixo; "lado" é uma peça ao lado de outra; "volta" é um laço
ARQUITETURAS = {
    "prospector": dict(
        titulo="PROSPECTOR / POR DENTRO",
        pecas=[("GitHub Actions", "roda sozinho, todo dia"),
               ("busca", "Apify · placar por termo"),
               ("triagem", "regras fixas + LLM juiz"),
               ("Telegram", "eu respondo certo ou errado"),
               ("agente semanal", "LangGraph ajusta busca e regras")],
        volta=(4, 1), volta_rotulo="aprende",
    ),
    "fretio": dict(
        titulo="FRETIO / POR DENTRO",
        pecas=[("navegador", "rotas, diesel, manutenção"),
               ("servidor próprio", "nginx"),
               ("app", "Flask"),
               ("relatórios", "quanto sobra no mês")],
        lado=(2, "banco", "a frota toda"),
    ),
    "caderno": dict(
        titulo="CADERNO / POR DENTRO",
        pecas=[("reunião", "conversa, prints, fotos"),
               ("app", "Next.js"),
               ("Claude", "lê e sugere as peças"),
               ("mood board", "editável peça por peça"),
               ("PDF", "pra apresentar")],
        lado=(1, "Supabase", "guarda tudo"),
    ),
}

SECOES = {
    "projetos": "projetos",
    "dentro": "por dentro",
    "sobre": "sobre",
}


# ---------------------------------------------------------------- pixel art
# Cada letra é uma cor; ponto é vazio. O gorro fica escondido num canto do cabeçalho.
GORRO = [
    "KK..........",
    ".KK.........",
    "..KKK.......",
    "..KKKK......",
    "...KKKKK....",
    "...KKKKKKK..",
    "..KKKKKKKKK.",
    ".DDDDDDDDDDD",
]
CORES_PX = {"K": KOKIRI, "D": "#1f5c44"}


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
    L, A = 1200, 250
    pts, css_pts = particulas(560, A, 10, 7, x0=0)

    # faixas inclinadas que passam devagar atrás do bloco de código
    faixas = "".join(
        f'<polygon class="fx{i}" points="{x},0 {x + w},0 {x + w - 160},{A} {x - 160},{A}" fill="{ROXO}" fill-opacity="{op}"/>'
        for i, (x, w, op) in enumerate(((880, 70, .10), (980, 26, .14), (1060, 120, .06)))
    )
    css = "".join(
        f"\n  .fx{i} {{ animation: fx{i} {d}s ease-in-out infinite alternate; }}"
        f"\n  @keyframes fx{i} {{ to {{ transform: translateX({dx}px); }} }}"
        for i, (d, dx) in enumerate(((22, 40), (17, -30), (26, 24)))
    )

    # bloco de caracteres: cada coluna tem um brilho que desce sem pressa
    rnd = random.Random(5)
    simbolos = "0123456789abcdef{}<>/=;:+*"
    cols, linhas, x_ini, y_ini, dx, dy = 9, 8, 900, 52, 28, 22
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
  .gorro {{ animation: flutua 7s ease-in-out infinite; }}
  @keyframes flutua {{ 50% {{ transform: translateY(-4px); }} }}{css_pts}"""

    x_prompt_fim = 72 + largura_mono(PROMPT, 18) + 10
    corpo = f"""{fundo(L, A)}
<clipPath id="corte"><rect width="{L}" height="{A}" rx="16"/></clipPath>
<g clip-path="url(#corte)">{faixas}</g>
{pts}
{''.join(glifos)}
{pixels(GORRO, 1100, 184, 4, "gorro")}
<text x="72" y="94" font-family="{MONO}" font-size="18" fill="{LILAS}">{escape(PROMPT)}</text>
<rect class="cursor" x="{x_prompt_fim:.0f}" y="79" width="10" height="19" fill="{TERMINAL}"/>
<text x="68" y="180" font-family="{SG}" font-size="80" font-weight="700" fill="{TINTA}" letter-spacing="-2">{escape(NOME)}</text>"""
    grava("cabecalho.svg", svg(L, A, corpo, NOME, css))


def secao(chave: str) -> None:
    """Título de seção em duas versões (fundo claro e escuro do GitHub)."""
    rotulo = SECOES[chave]
    L, A = 1200, 60
    for tema, cor_txt, cor_linha in (
        ("escuro", ROXO_LUZ, BORDA),
        ("claro", ROXO, "#d9d3e6"),
    ):
        x_fim = 8 + len(rotulo) * 26 * 0.56 + 24
        corpo = f"""<text x="6" y="{A / 2 + 9}" font-family="{SG}" font-size="28" font-weight="700" letter-spacing="-.3" fill="{cor_txt}">{escape(rotulo)}</text>
<rect x="{x_fim:.0f}" y="{A / 2 + 1}" width="{L - x_fim - 8:.0f}" height="1" fill="{cor_linha}"/>"""
        grava(f"secao-{chave}-{tema}.svg", svg(L, A, corpo, rotulo))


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


def sobre() -> None:
    """Quem é ele: um parágrafo curto, ao lado da foto."""
    L, A = 1000, 300
    linhas = "".join(
        f'<text x="40" y="{128 + i * 34}" font-family="{SG}" font-size="23" fill="{LILAS}">{escape(l)}</text>'
        for i, l in enumerate(SOBRE)
    )
    corpo = f"""<defs><linearGradient id="fs" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{ROXO}" stop-opacity=".22"/><stop offset=".6" stop-color="{CAIXA}"/><stop offset="1" stop-color="{NOITE}"/>
</linearGradient></defs>
<rect x=".5" y=".5" width="{L - 1}" height="{A - 1}" rx="16" fill="{NOITE}"/>
<rect x=".5" y=".5" width="{L - 1}" height="{A - 1}" rx="16" fill="url(#fs)" stroke="{BORDA}"/>
<text x="40" y="76" font-family="{SG}" font-size="36" font-weight="700" fill="{TINTA}" letter-spacing="-.5">{escape(SOBRE_TITULO)}</text>
{linhas}
<circle cx="45" cy="{A - 34}" r="4" fill="{TERMINAL}" class="vivo"/>
<text x="60" y="{A - 29}" font-family="{MONO}" font-size="15" fill="{ROXO_LUZ}">{escape(SOBRE_PE)}</text>"""
    grava("sobre.svg", svg(L, A, corpo, SOBRE_TITULO + " " + " ".join(SOBRE) + " " + SOBRE_PE, CSS_VIVO))


def trilha() -> None:
    """A carreira numa lista seca: grão, grade fina, um clarão lento e o centro em linha fina no pé."""
    L, A = 1200, 480
    y0, passo = 138, 50
    el = [
        f'<rect x=".5" y=".5" width="{L - 1}" height="{A - 1}" rx="16" fill="{NOITE}" stroke="{BORDA}"/>',
        # grade fina
        "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{A}" stroke="{ROXO}" stroke-opacity=".07"/>' for x in range(100, L, 100)),
        f'<g clip-path="url(#corteT)"><rect width="{L}" height="{A}" filter="url(#grao)" opacity=".10"/></g>',
        # título
        f'<text x="48" y="70" font-family="{SG}" font-size="34" font-weight="700" letter-spacing="-.5" fill="{TINTA}">{escape(TRILHA_TITULO)}</text>',
        f'<line x1="48" y1="94" x2="{L - 48}" y2="94" stroke="{ROXO_LUZ}" stroke-opacity=".5"/>',
    ]
    for i, (quando, nome, nota) in enumerate(TRILHA):
        y = y0 + i * passo
        ultimo = i == len(TRILHA) - 1
        el.append(f'<text x="48" y="{y}" font-family="{MONO}" font-size="16" letter-spacing="1" fill="{TERMINAL if ultimo else ROXO_LUZ}">{escape(quando)}</text>')
        el.append(f'<text x="140" y="{y}" font-family="{SG}" font-size="21" font-weight="700" letter-spacing="1.5" fill="{TINTA}">{escape(nome.upper())}</text>')
        el.append(f'<text x="520" y="{y}" font-family="{SG}" font-size="20" fill="{LILAS}">{escape(nota)}</text>')
        if ultimo:
            el.append(f'<circle cx="{140 + len(nome) * 21 * 0.66 + 20:.0f}" cy="{y - 7}" r="4" fill="{TERMINAL}" class="vivo"/>')
        else:
            el.append(f'<line x1="48" y1="{y + 18}" x2="{L - 48}" y2="{y + 18}" stroke="{BORDA}" stroke-dasharray="2 6"/>')

    # o centro de madrugada em linha fina: prédios atrás, viaduto na frente
    base, deck = A - 34, A - 78
    traco = f'fill="none" stroke="{ROXO_LUZ}" stroke-opacity=".32" stroke-width="1"'
    predios = [(48, 60, 34), (120, 40, 52), (172, 70, 26), (300, 46, 62), (360, 80, 38), (520, 54, 46),
               (590, 36, 78), (640, 90, 32), (800, 50, 56), (862, 64, 40), (980, 44, 68), (1040, 70, 30)]
    for x, w, h in predios:
        el.append(f'<rect x="{x}" y="{deck - h}" width="{w}" height="{h}" {traco}/>')
    alto = next(p for p in predios if p[2] == 78)
    el.append(f'<line x1="{alto[0] + alto[1] / 2}" y1="{deck - 78}" x2="{alto[0] + alto[1] / 2}" y2="{deck - 98}" stroke="{ROXO_LUZ}" stroke-opacity=".32"/>')
    rnd = random.Random(12)
    for k in range(14):
        x, w, h = rnd.choice(predios)
        jx, jy = x + rnd.uniform(6, w - 12), deck - rnd.uniform(10, h - 10)
        cls = ' class="janela"' if k == 3 else ""
        cor = TERMINAL if k == 3 else ROXO_LUZ
        el.append(f'<rect x="{jx:.0f}" y="{jy:.0f}" width="4" height="4" fill="{cor}" opacity=".45"{cls}/>')
    el.append(f'<rect x="24" y="{deck}" width="{L - 48}" height="8" fill="{NOITE}" stroke="{ROXO_LUZ}" stroke-opacity=".45"/>')
    for x in range(80, L - 40, 90):
        el.append(f'<path d="M{x - 6},{deck + 8} L{x - 4},{base} M{x + 6},{deck + 8} L{x + 4},{base}" {traco}/>')
    el.append(f'<line x1="24" y1="{base}" x2="{L - 24}" y2="{base}" stroke="{ROXO_LUZ}" stroke-opacity=".25"/>')
    el.append(f'<circle class="farol" cx="24" cy="{deck - 3}" r="2" fill="{ROXO_LUZ}"/>')
    el.append(f'<text x="{L - 48}" y="{A - 12}" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{LILAS}" opacity=".6">{escape(TRILHA_RODAPE)}</text>')
    # strobe: um clarão fraco de vez em quando
    el.append(f'<rect class="strobe" width="{L}" height="{A}" rx="16" fill="#ffffff"/>')

    css = f"""
  .strobe {{ opacity: 0; animation: strobe 11s linear infinite; }}
  @keyframes strobe {{ 0%, 88%, 90%, 92%, 100% {{ opacity: 0; }} 89% {{ opacity: .05; }} 91% {{ opacity: .035; }} }}
  .farol {{ animation: farol 18s linear infinite; }}
  @keyframes farol {{ 0% {{ transform: translateX(0); opacity: 0; }} 5% {{ opacity: .9; }} 95% {{ opacity: .9; }} 100% {{ transform: translateX({L - 48}px); opacity: 0; }} }}
  .janela {{ animation: vivo 5s ease-in-out infinite; }}{CSS_VIVO}"""
    defs = f"""<defs>
  <filter id="grao" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>
    <feColorMatrix type="saturate" values="0"/>
  </filter>
  <clipPath id="corteT"><rect width="{L}" height="{A}" rx="16"/></clipPath>
</defs>"""
    titulo = "Trilha, " + TRILHA_TITULO + ": " + "; ".join(f"{q}, {n}: {d}" for q, n, d in TRILHA)
    grava("trilha.svg", svg(L, A, defs + "\n" + "\n".join(el), titulo, css))


def fora() -> None:
    """Fora do terminal: uma faixa curta, com grão."""
    L, A = 1200, 190
    linhas = quebra(FORA_TEXTO, 92)
    assert len(linhas) <= 3, "texto do fora do terminal passou de 3 linhas"
    txt = "".join(
        f'<text x="48" y="{106 + i * 32}" font-family="{SG}" font-size="22" fill="{LILAS}">{escape(l)}</text>'
        for i, l in enumerate(linhas)
    )
    corpo = f"""<defs>
  <filter id="grao" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>
    <feColorMatrix type="saturate" values="0"/>
  </filter>
  <clipPath id="corteF"><rect width="{L}" height="{A}" rx="16"/></clipPath>
  <linearGradient id="ff" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{ROXO}" stop-opacity=".22"/><stop offset=".55" stop-color="{NOITE}"/>
  </linearGradient>
</defs>
<rect x=".5" y=".5" width="{L - 1}" height="{A - 1}" rx="16" fill="{NOITE}"/>
<rect x=".5" y=".5" width="{L - 1}" height="{A - 1}" rx="16" fill="url(#ff)" stroke="{BORDA}"/>
<g clip-path="url(#corteF)"><rect width="{L}" height="{A}" filter="url(#grao)" opacity=".08"/></g>
<text x="48" y="62" font-family="{SG}" font-size="30" font-weight="700" letter-spacing="-.5" fill="{TINTA}">fora do terminal</text>
{txt}"""
    grava("fora.svg", svg(L, A, corpo, "Fora do terminal: " + FORA_TEXTO))


def arquitetura(chave: str) -> None:
    """Desenho simples de cada projeto: as peças e como se ligam, de cima pra baixo."""
    d = ARQUITETURAS[chave]
    L, A = 400, 560
    h, passo, y0 = 68, 96, 70
    tem_lado = "lado" in d
    x_col, w_col = 24, (230 if tem_lado else 290)
    cx = x_col + w_col / 2
    el = [f'<rect x=".5" y=".5" width="{L - 1}" height="{A - 1}" rx="16" fill="{NOITE}" stroke="{BORDA}"/>',
          f'<text x="24" y="44" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{ROXO_LUZ}">{escape(d["titulo"])}</text>']

    def caixa(x, y, w, nome, sub, destaque=False):
        borda = ROXO_LUZ if destaque else BORDA
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{CAIXA}" stroke="{borda}"/>'
                f'<text x="{x + 16}" y="{y + 29}" font-family="{SG}" font-size="22" font-weight="700" fill="{TINTA}">{escape(nome)}</text>'
                f'<text x="{x + 16}" y="{y + 53}" font-family="{SG}" font-size="16" fill="{LILAS}">{escape(sub)}</text>')

    ys = [y0 + i * passo for i in range(len(d["pecas"]))]
    # ligações: tracejado que corre devagar, de cima pra baixo
    for a, b in zip(ys, ys[1:]):
        el.append(f'<line class="fluxo" x1="{cx}" y1="{a + h}" x2="{cx}" y2="{b}" stroke="{ROXO_LUZ}" stroke-opacity=".7" stroke-width="1.5" stroke-dasharray="4 5"/>')
        el.append(f'<path d="M{cx - 5},{b - 7} L{cx},{b - 1} L{cx + 5},{b - 7}" fill="none" stroke="{ROXO_LUZ}" stroke-width="1.5"/>')
    if "volta" in d:  # laço de aprendizado: do último de volta pra uma peça de cima
        de, para = d["volta"]
        xl = x_col + w_col
        y_de, y_para = ys[de] + h / 2, ys[para] + h / 2
        el.append(f'<path class="fluxo" d="M{xl},{y_de} H{xl + 36} V{y_para} H{xl + 8}" fill="none" stroke="{TERMINAL}" stroke-opacity=".7" stroke-width="1.5" stroke-dasharray="4 5"/>')
        el.append(f'<path d="M{xl + 14},{y_para - 5} L{xl + 8},{y_para} L{xl + 14},{y_para + 5}" fill="none" stroke="{TERMINAL}" stroke-width="1.5"/>')
        el.append(f'<text x="{xl + 44}" y="{(y_de + y_para) / 2}" font-family="{MONO}" font-size="12" fill="{TERMINAL}" opacity=".85" transform="rotate(90 {xl + 44} {(y_de + y_para) / 2})" text-anchor="middle">{escape(d["volta_rotulo"])}</text>')
    if tem_lado:
        i, nome, sub = d["lado"]
        xs, ws = x_col + w_col + 26, L - (x_col + w_col + 26) - 20
        y = ys[i]
        el.append(f'<line class="fluxo" x1="{x_col + w_col}" y1="{y + h / 2}" x2="{xs}" y2="{y + h / 2}" stroke="{ROXO_LUZ}" stroke-opacity=".7" stroke-width="1.5" stroke-dasharray="4 5"/>')
        el.append(f'<rect x="{xs}" y="{y}" width="{ws}" height="{h}" rx="10" fill="{CAIXA}" stroke="{BORDA}"/>'
                  f'<text x="{xs + ws / 2}" y="{y + 29}" text-anchor="middle" font-family="{SG}" font-size="18" font-weight="700" fill="{TINTA}">{escape(nome)}</text>'
                  f'<text x="{xs + ws / 2}" y="{y + 52}" text-anchor="middle" font-family="{SG}" font-size="14" fill="{LILAS}">{escape(sub)}</text>')
    for k, (nome, sub) in enumerate(d["pecas"]):
        el.append(caixa(x_col, ys[k], w_col, nome, sub, destaque=(k == len(ys) - 1)))
    # um pontinho que desce pelo caminho todo
    el.append(f'<circle class="pulso" cx="{cx}" cy="{ys[0] + h}" r="3.5" fill="{TERMINAL}" filter="url(#brilho)"/>')
    queda = ys[-1] - ys[0] - h
    css = f"""
  .fluxo {{ animation: fluxo 2.6s linear infinite; }}
  @keyframes fluxo {{ to {{ stroke-dashoffset: -18; }} }}
  .pulso {{ animation: desce 9s ease-in-out infinite; }}
  @keyframes desce {{ 0% {{ transform: translateY(0); opacity: 0; }} 8% {{ opacity: 1; }} 90% {{ opacity: 1; }} 100% {{ transform: translateY({queda + h}px); opacity: 0; }} }}"""
    defs = f"""<defs><filter id="brilho" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter></defs>"""
    titulo = d["titulo"] + ": " + " → ".join(n for n, _ in d["pecas"])
    grava(f"arquitetura-{chave}.svg", svg(L, A, defs + "\n" + "\n".join(el), titulo, css))


def botoes() -> None:
    for chave, rotulo in (("email", "e-mail"), ("linkedin", "linkedin"), ("github", "repositórios")):
        L, A = 220, 56
        corpo = f"""<rect x=".75" y=".75" width="{L - 1.5}" height="{A - 1.5}" rx="12" fill="{NOITE}" stroke="{BORDA}" stroke-width="1.5"/>
<text x="24" y="{A / 2 + 7}" font-family="{SG}" font-size="19" font-weight="700" fill="{TINTA}">{escape(rotulo)}</text>
<text x="{L - 24}" y="{A / 2 + 7}" text-anchor="end" font-family="{SG}" font-size="19" fill="{ROXO_LUZ}">→</text>"""
        grava(f"botao-{chave}.svg", svg(L, A, corpo, rotulo.capitalize()))


def rodape() -> None:
    L, A = 1200, 70
    corpo = f"""<rect x="0" y="{A / 2}" width="{L / 2 - 150}" height="1" fill="{ROXO_LUZ}" opacity=".25"/>
<rect x="{L / 2 + 150}" y="{A / 2}" width="{L / 2 - 150}" height="1" fill="{ROXO_LUZ}" opacity=".25"/>
<text x="{L / 2}" y="{A / 2 + 6}" text-anchor="middle" font-family="{MONO}" font-size="15" letter-spacing="2" fill="{ROXO_LUZ}">progresso salvo<tspan class="vivo" fill="{TERMINAL}"> ●</tspan></text>"""
    grava("rodape.svg", svg(L, A, corpo, "Progresso salvo.", CSS_VIVO, fontes=False))


if __name__ == "__main__":
    cabecalho()
    for chave in SECOES:
        secao(chave)
    cartao("prospector", ilustra_radar)
    cartao("fretio", ilustra_barras)
    cartao("caderno", ilustra_leque)
    for chave in ARQUITETURAS:
        arquitetura(chave)
    sobre()
    trilha()
    fora()
    botoes()
    rodape()
