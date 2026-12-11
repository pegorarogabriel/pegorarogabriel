"""Gera as imagens SVG do README do perfil (protótipo "crepúsculo").

Uso (na raiz do repositório):
    python assets/gerar.py

Para mudar um texto, edite os dados no começo deste arquivo e rode de novo.
Tudo é SVG puro. O GitHub mostra as animações em CSS, mas não deixa a imagem
buscar fonte de fora, então as fontes vão embutidas (assets/fontes/, licença OFL):
Pixelify Sans para títulos e texto, Silkscreen para os rótulos de painel.
Precisa do fontTools (pip install fonttools brotli) para medir os textos.
"""

from __future__ import annotations

import base64
import math
import random
from html import escape
from pathlib import Path

from fontTools.ttLib import TTFont

PASTA = Path(__file__).parent

# ---------------------------------------------------------------- paleta
BREU = "#07080f"  # preto azulado, o alto do céu
NOITE = "#0b0c17"  # fundo dos painéis
CAIXA = "#15122a"  # caixas por cima do fundo
BORDA = "#2f2544"  # borda fina
TINTA = "#ece3cf"  # texto principal, cor de osso
CINZA = "#a99cb6"  # texto secundário, cinza lilás
ROXO = "#3d1f5a"  # crepúsculo
ROXO_LUZ = "#9c84cc"
VINHO = "#6b1e38"
VINHO_LUZ = "#b84b66"
DOENTE = "#a3b744"  # verde doente: o que está vivo
DOENTE_ESC = "#4e5a20"
OCASO = "#eb8a3d"  # laranja de entardecer
OCASO_ESC = "#a8471f"
LUA = "#dccba2"
LUA_SOMBRA = "#6f5e48"

PX = "'PX', 'Courier New', monospace"
HUD = "'HUD', 'Courier New', monospace"

SEM_MOVIMENTO = """
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"""


# ---------------------------------------------------------------- dados
PROMPT = "~/pegoraro"

PROJETOS = {
    "prospector": dict(
        status="PÚBLICO", cor=DOENTE, titulo="prospector-agente",
        texto="Caça frete em posts públicos e me entrega no Telegram.",
        tags=["Python", "LangGraph", "Claude"],
    ),
    "fretio": dict(
        status="EM PRODUÇÃO", cor=OCASO, titulo="Fretio",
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
    "Aprendi a programar no técnico e fui estudar marketing na USP.",
    "Desde então vivo no meio do caminho entre as duas coisas.",
    "Gosto de pegar um problema chato e transformar em ferramenta,",
    "de preferência uma que eu mesmo vá usar no dia seguinte.",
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

RODAPE = "progresso salvo"
RODAPE_2 = "de volta ao primeiro dia"


# ---------------------------------------------------------------- fontes e medidas
ARQ_FONTES = {("PX", 400): "pixelify-400", ("PX", 700): "pixelify-700", ("HUD", 400): "silkscreen-400"}
_METRICAS: dict[str, tuple[dict, dict, int]] = {}


def _fonte(familia: str, peso: int) -> str:
    arq = PASTA / "fontes" / f"{ARQ_FONTES[(familia, peso)]}.woff2"
    dados = base64.b64encode(arq.read_bytes()).decode()
    return (f"\n  @font-face {{ font-family: '{familia}'; font-weight: {peso};"
            f" src: url(data:font/woff2;base64,{dados}) format('woff2'); }}")


def fontes_usadas(corpo: str) -> str:
    """Embute só as fontes que aparecem no desenho."""
    import re
    usadas = set()
    for m in re.finditer(r"<text[^>]*>", corpo):
        tag = m.group(0)
        if "'HUD'" in tag:
            usadas.add(("HUD", 400))
        elif "'PX'" in tag:
            usadas.add(("PX", 700 if 'font-weight="700"' in tag else 400))
    return "".join(_fonte(f, p) for f, p in ARQ_FONTES if (f, p) in usadas)


def largura(texto: str, familia: str = "PX", tam: float = 16, peso: int = 400, espaco: float = 0) -> float:
    """Largura real do texto na fonte embutida, em px."""
    nome = ARQ_FONTES[(familia, peso)]
    if nome not in _METRICAS:
        f = TTFont(PASTA / "fontes" / f"{nome}.woff2")
        _METRICAS[nome] = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    cmap, hmtx, upm = _METRICAS[nome]
    total = sum(hmtx[cmap.get(ord(c), ".notdef")][0] for c in texto)
    return total / upm * tam + espaco * len(texto)


def quebra(texto: str, maximo: float, tam: float, peso: int = 400) -> list[str]:
    """Quebra o texto em linhas que caibam em `maximo` px."""
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = f"{atual} {palavra}" if atual else palavra
        if atual and largura(teste, "PX", tam, peso) > maximo:
            linhas.append(atual)
            atual = palavra
        else:
            atual = teste
    if atual:
        linhas.append(atual)
    return linhas


# ---------------------------------------------------------------- utilidades
def svg(L: int, A: int, corpo: str, titulo: str, estilo: str = "", fontes: bool = True) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{A}" viewBox="0 0 {L} {A}" role="img" aria-label="{escape(titulo)}">
<title>{escape(titulo)}</title>
<style>{fontes_usadas(corpo) if fontes else ""}{estilo}{SEM_MOVIMENTO}
</style>
{corpo}
</svg>
"""


def mistura(a: str, b: str, t: float) -> str:
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb))


def chanfro(x: float, y: float, w: float, h: float, c: float = 10) -> str:
    """Pontos de um retângulo com os cantos cortados: o painel poligonal."""
    return (f"{x + c},{y} {x + w - c},{y} {x + w},{y + c} {x + w},{y + h - c} "
            f"{x + w - c},{y + h} {x + c},{y + h} {x},{y + h - c} {x},{y + c}")


def defs_comuns() -> str:
    """Pontilhado de 3px (o degradê de console antigo) e a textura em blocos."""
    rnd = random.Random(64)
    blocos = "".join(
        f'<rect x="{c * 6}" y="{r * 6}" width="6" height="6" fill="#000" opacity="{rnd.uniform(0, .5):.2f}"/>'
        for r in range(8) for c in range(8)
    )
    return f"""<pattern id="pontilhado" width="6" height="6" patternUnits="userSpaceOnUse">
    <rect width="3" height="3" fill="#000"/><rect x="3" y="3" width="3" height="3" fill="#000"/>
  </pattern>
  <pattern id="blocos" width="48" height="48" patternUnits="userSpaceOnUse">{blocos}</pattern>
  <filter id="brilho" x="-100%" y="-100%" width="300%" height="300%">
    <feGaussianBlur stdDeviation="2.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>"""


def painel(L: float, A: float, id_: str, c: float = 14) -> str:
    """Fundo padrão: painel chanfrado, contorno duplo, textura em blocos por cima."""
    return f"""<defs>{defs_comuns()}
  <linearGradient id="{id_}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{NOITE}"/><stop offset="1" stop-color="#110c1e"/>
  </linearGradient>
  <clipPath id="c{id_}"><polygon points="{chanfro(0, 0, L, A, c)}"/></clipPath>
</defs>
<polygon points="{chanfro(.5, .5, L - 1, A - 1, c)}" fill="url(#{id_})" stroke="{BORDA}"/>
<g clip-path="url(#c{id_})"><rect width="{L}" height="{A}" fill="url(#blocos)" opacity=".35"/></g>
<polygon points="{chanfro(6, 6, L - 12, A - 12, c - 3)}" fill="none" stroke="{ROXO_LUZ}" stroke-opacity=".12"/>"""


def ceu_em_faixas(x: float, y: float, w: float, h: float, paradas: list[tuple[float, str]], n: int) -> str:
    """Céu em faixas de cor chapada, como um degradê de pouca memória."""
    faixas = []
    for i in range(n):
        t = i / (n - 1)
        for (t0, c0), (t1, c1) in zip(paradas, paradas[1:]):
            if t0 <= t <= t1:
                cor = mistura(c0, c1, (t - t0) / (t1 - t0) if t1 > t0 else 0)
                break
        faixas.append(f'<rect x="{x}" y="{y + i * h / n:.1f}" width="{w}" height="{h / n + 1:.1f}" fill="{cor}"/>')
    return "".join(faixas)


def lua(cx: float, cy: float, r: float, lados: int = 18, semente: int = 3, crateras: int = 6) -> str:
    """Lua de poucos polígonos, sombreada faceta por faceta, luz vindo de baixo à esquerda."""
    luz = (-0.6, 0.8)
    el = []
    for i in range(lados):
        a0, a1 = 2 * math.pi * i / lados, 2 * math.pi * (i + 1) / lados
        am = (a0 + a1) / 2
        k = max(0, (math.cos(am) * luz[0] + math.sin(am) * luz[1]) * 0.5 + 0.5)
        cor = mistura(LUA_SOMBRA, LUA, k ** 0.8)
        el.append(f'<polygon points="{cx:.1f},{cy:.1f} {cx + r * math.cos(a0):.1f},{cy + r * math.sin(a0):.1f} '
                  f'{cx + r * math.cos(a1):.1f},{cy + r * math.sin(a1):.1f}" fill="{cor}" stroke="{cor}" stroke-width=".6"/>')
    rnd = random.Random(semente)
    for _ in range(crateras):
        a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.15, 0.7) * r
        rc = rnd.uniform(0.08, 0.17) * r
        x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        pts = " ".join(f"{x + rc * math.cos(k * math.pi / 3):.1f},{y + rc * math.sin(k * math.pi / 3):.1f}" for k in range(6))
        el.append(f'<polygon points="{pts}" fill="{LUA_SOMBRA}" opacity=".45"/>')
    return "".join(el)


def cordilheira(L: float, base: float, picos: int, y_min: float, y_max: float,
                claro: str, escuro: str, semente: int, x0: float = 0) -> str:
    """Serra em polígonos chapados: cada encosta tem uma cor só."""
    rnd = random.Random(semente)
    passo = L / picos
    pts = [(x0 - 10, rnd.uniform(y_min, y_max))]
    for i in range(1, picos + 1):
        pts.append((x0 + i * passo + rnd.uniform(-passo * .3, passo * .3), rnd.uniform(y_min, y_max)))
    pts.append((x0 + L + 10, rnd.uniform(y_min, y_max)))
    el = [f'<polygon points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in pts)} {x0 + L + 10},{base} {x0 - 10},{base}" fill="{escuro}"/>']
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if yb < ya:  # encosta que sobe: pega a luz do poente
            xm = xb + (xb - xa) * .25
            el.append(f'<polygon points="{xa:.0f},{ya:.0f} {xb:.0f},{yb:.0f} {xm:.0f},{base}" fill="{claro}"/>')
    return "".join(el)


def triangulo(x: float, y: float, tam: float, cor: str, para: str = "direita", classe: str = "") -> str:
    cls = f' class="{classe}"' if classe else ""
    if para == "direita":
        pts = f"{x},{y - tam} {x + tam * 1.2},{y} {x},{y + tam}"
    else:  # para baixo
        pts = f"{x - tam},{y - tam * .6} {x + tam},{y - tam * .6} {x},{y + tam * .8}"
    return f'<polygon points="{pts}" fill="{cor}"{cls}/>'


def losango(x: float, y: float, r: float, cor: str) -> str:
    return f'<polygon points="{x},{y - r} {x + r},{y} {x},{y + r} {x - r},{y}" fill="{cor}"/>'


def chip(x: float, y: float, texto: str, cor: str, tam: int = 12) -> str:
    """Rótulo de painel: caixa chanfrada, quadradinho aceso, letra de placar."""
    w = largura(texto, "HUD", tam, espaco=1.5) + 44
    h = tam + 16
    return (f'<polygon points="{chanfro(x, y, w, h, 6)}" fill="{cor}" fill-opacity=".10" stroke="{cor}" stroke-opacity=".6"/>'
            f'<rect x="{x + 13}" y="{y + h / 2 - 3.5}" width="7" height="7" fill="{cor}" class="vivo"/>'
            f'<text x="{x + 29}" y="{y + h / 2 + tam * 0.36:.1f}" font-family="{HUD}" font-size="{tam}" letter-spacing="1.5" fill="{cor}">{escape(texto)}</text>')


CSS_VIVO = """
  .vivo { animation: vivo 4s ease-in-out infinite; }
  @keyframes vivo { 50% { opacity: .2; } }"""


def estrelas(L: float, A: float, n: int, semente: int, x0: float = 0, y0: float = 0) -> tuple[str, str]:
    rnd = random.Random(semente)
    el, css = [], ""
    for i in range(n):
        x, y = x0 + rnd.uniform(10, L - 10), y0 + rnd.uniform(6, A)
        s = 2 if rnd.random() < .8 else 3
        el.append(f'<rect class="e{semente}_{i}" x="{x:.0f}" y="{y:.0f}" width="{s}" height="{s}" fill="{TINTA}" opacity=".5"/>')
        css += (f"\n  .e{semente}_{i} {{ animation: tremula {rnd.uniform(7, 15):.1f}s ease-in-out {rnd.uniform(0, 8):.1f}s infinite; }}")
    css += "\n  @keyframes tremula { 0%, 100% { opacity: .55; } 50% { opacity: .08; } }"
    return "".join(el), css


def grava(nome: str, conteudo: str) -> None:
    (PASTA / nome).write_text(conteudo, encoding="utf-8", newline="\n")
    print("gerado", nome)


# ---------------------------------------------------------------- peças
def cabecalho() -> None:
    L, A = 1200, 300
    ceu = ceu_em_faixas(0, 0, L, A, [(0, BREU), (.38, "#1b1030"), (.6, "#3c1631"), (.78, VINHO), (.9, OCASO_ESC), (1, OCASO)], 16)
    pts_estrelas, css = estrelas(L - 380, 150, 26, 7)

    # a lua: grande, baixa demais, descendo sem pressa
    mx, my, mr = 965, 100, 104
    halo = f'<circle cx="{mx}" cy="{my}" r="{mr * 1.7:.0f}" fill="url(#halo)" class="halo"/>'
    a_lua = f'<g class="lua">{halo}{lua(mx, my, mr)}</g>'

    longe = cordilheira(L, A, 9, 196, 236, "#3a1a3c", "#26112c", 11)
    perto = cordilheira(L, A, 14, 238, 276, "#1a1424", BREU, 23)

    # névoa esverdeada que passa devagar
    nevoa = (f'<rect class="nev1" x="-300" y="206" width="{L + 600}" height="70" fill="url(#nevoa)"/>'
             f'<rect class="nev2" x="-300" y="236" width="{L + 600}" height="50" fill="url(#nevoa)" opacity=".7"/>')

    # a cidadezinha da torre do relógio, atrás da serra da frente
    cidade, css_cidade = cidade_relogio(A)

    # um pontinho de luz que vaga sozinho perto da serra
    vagalume = f'<circle class="vaga" cx="420" cy="232" r="2.6" fill="#fff4dc" filter="url(#brilho)"/>'

    x_cursor = 70 + largura(PROMPT, "HUD", 16, espaco=1) + 8
    css += f"""
  .lua {{ animation: lua 40s ease-in-out infinite alternate; }}
  @keyframes lua {{ to {{ transform: translateY(7px); }} }}
  .halo {{ animation: halo 12s ease-in-out infinite; }}
  @keyframes halo {{ 50% {{ opacity: .55; }} }}
  .nev1 {{ animation: nev1 46s ease-in-out infinite alternate; }}
  @keyframes nev1 {{ to {{ transform: translateX(220px); }} }}
  .nev2 {{ animation: nev2 34s ease-in-out infinite alternate; }}
  @keyframes nev2 {{ to {{ transform: translateX(-180px); }} }}
  .vaga {{ animation: vaga 30s ease-in-out infinite; }}
  @keyframes vaga {{ 0%, 100% {{ transform: translate(0,0); opacity: 0; }} 10% {{ opacity: .9; }}
    30% {{ transform: translate(60px,-18px); }} 55% {{ transform: translate(130px,4px); opacity: .7; }}
    80% {{ transform: translate(200px,-10px); opacity: .9; }} 92% {{ opacity: 0; }} }}
  .cursor {{ animation: pisca 2.4s steps(1) infinite; }}
  @keyframes pisca {{ 50% {{ opacity: 0; }} }}"""

    corpo = f"""<defs>{defs_comuns()}
  <radialGradient id="halo"><stop offset=".55" stop-color="{OCASO}" stop-opacity=".22"/><stop offset="1" stop-color="{VINHO}" stop-opacity="0"/></radialGradient>
  <linearGradient id="nevoa" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{DOENTE}" stop-opacity="0"/><stop offset=".5" stop-color="{DOENTE}" stop-opacity=".16"/><stop offset="1" stop-color="{DOENTE}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="corte"><polygon points="{chanfro(0, 0, L, A, 18)}"/></clipPath>
</defs>
<g clip-path="url(#corte)" shape-rendering="crispEdges">{ceu}</g>
<g clip-path="url(#corte)">
{pts_estrelas}
{a_lua}
{longe}
<rect width="{L}" height="{A}" fill="url(#pontilhado)" opacity=".16" shape-rendering="crispEdges"/>
{nevoa}
{cidade}
{vagalume}
{perto}
</g>
<polygon points="{chanfro(.5, .5, L - 1, A - 1, 18)}" fill="none" stroke="{BORDA}"/>
<text x="70" y="82" font-family="{HUD}" font-size="16" letter-spacing="1" fill="{CINZA}">{escape(PROMPT)}</text>
<rect class="cursor" x="{x_cursor:.0f}" y="68" width="10" height="16" fill="{DOENTE}"/>"""
    grava("cabecalho.svg", svg(L, A, corpo, "Cidadezinha com torre do relógio no crepúsculo", css + css_cidade + CSS_CIDADE))


CSS_CIDADE = """
  .terraco { animation: vivo 7s ease-in-out infinite; }
  .janela { animation: vivo 5s ease-in-out infinite; }
  @keyframes vivo { 50% { opacity: .2; } }"""


def cidade_sp(chao: float, x0: float, k: float) -> str:
    """O Copan, com a onda e as faixas de brise, e o Edifício Itália ao lado."""
    F, T = "#140f20", f'stroke="{ROXO_LUZ}" stroke-opacity=".3"'
    el = []
    # Edifício Itália: a lâmina alta com o terraço aceso no topo
    ix, iw, ih = x0 + 270 * k, round(46 * k), round(170 * k)
    topo_i = chao - ih
    el.append(f'<rect x="{ix:.0f}" y="{topo_i}" width="{iw}" height="{ih}" fill="{F}" {T}/>')
    el.append(f'<rect x="{ix - 3:.0f}" y="{topo_i}" width="{iw + 6}" height="5" fill="{F}" {T}/>')
    el.append(f'<rect class="terraco" x="{ix + 2:.0f}" y="{topo_i + 6}" width="{iw - 4}" height="2" fill="{OCASO}" opacity=".6"/>')
    el.append("".join(f'<line x1="{x:.0f}" y1="{topo_i + 11}" x2="{x:.0f}" y2="{chao}" stroke="{ROXO_LUZ}" stroke-opacity=".12"/>'
                      for x in [ix + d for d in range(6, iw - 2, 6)]))
    # Copan: a onda com as faixas de brise
    cw, ch, amp = round(240 * k), round(120 * k), 9 * k
    onda = lambda y: f"M{x0},{y} Q{x0 + cw / 4},{y - amp:.1f} {x0 + cw / 2},{y} T{x0 + cw},{y}"
    el.append(f'<path d="{onda(chao - ch)} V{chao} H{x0} Z" fill="{F}" {T}/>')
    el.append(f'<path d="{"".join(onda(y) + " " for y in range(chao - ch + 6, chao - 2, 5))}" fill="none" stroke="{ROXO_LUZ}" stroke-opacity=".22"/>')
    # algumas janelas acesas
    rnd = random.Random(12)
    for j in range(12):
        if j % 3 == 0:
            jx, jy = ix + rnd.uniform(4, iw - 8), topo_i + rnd.uniform(14, ih * .55)
        else:
            jx = x0 + rnd.uniform(8, cw - 12)
            jy = chao - ch + 8 + 5 * rnd.randint(0, int(ch / 5) - 3) + 1
        cls = ' class="janela"' if j == 4 else ""
        cor = DOENTE if j == 4 else OCASO
        el.append(f'<rect x="{jx:.0f}" y="{jy:.0f}" width="4" height="3" fill="{cor}" opacity=".6"{cls}/>')
    return "<g>" + "".join(el) + "</g>"


def cidade_relogio(chao: float) -> tuple[str, str]:
    """Uma cidadezinha de telhados pontudos em volta de uma torre do relógio."""
    F, T = "#140f20", f'stroke="{ROXO_LUZ}" stroke-opacity=".3"'
    el = []
    rnd = random.Random(31)

    def casa(x, w, h, telhado):
        el.append(f'<rect x="{x}" y="{chao - h}" width="{w}" height="{h}" fill="{F}" {T}/>')
        el.append(f'<polygon points="{x - 4},{chao - h} {x + w / 2},{chao - h - telhado} {x + w + 4},{chao - h}" fill="{F}" {T}/>')
        for _ in range(rnd.randint(0, 2)):
            jx, jy = x + rnd.uniform(5, w - 10), chao - h + rnd.uniform(8, 30)
            el.append(f'<rect x="{jx:.0f}" y="{jy:.0f}" width="4" height="5" fill="{OCASO}" opacity=".6"/>')

    # casas de trás, depois a torre, depois as da frente
    for x, w, h, t in ((250, 50, 92, 26), (318, 44, 108, 30), (560, 52, 100, 24), (626, 40, 116, 30), (700, 56, 88, 22)):
        casa(x, w, h, t)
    tx, tw, th = 452, 50, 196
    topo = chao - th
    el.append(f'<rect x="{tx}" y="{topo}" width="{tw}" height="{th}" fill="{F}" stroke="{ROXO_LUZ}" stroke-opacity=".4"/>')
    el.append(f'<rect x="{tx - 5}" y="{topo}" width="{tw + 10}" height="7" fill="{F}" stroke="{ROXO_LUZ}" stroke-opacity=".4"/>')
    el.append(f'<polygon points="{tx - 5},{topo} {tx + tw / 2},{topo - 40} {tx + tw + 5},{topo}" fill="{F}" stroke="{ROXO_LUZ}" stroke-opacity=".4"/>')
    el.append(f'<line x1="{tx + tw / 2}" y1="{topo - 40}" x2="{tx + tw / 2}" y2="{topo - 52}" stroke="{ROXO_LUZ}" stroke-opacity=".5"/>')
    rcx, rcy = tx + tw / 2, topo + 32
    el.append(f'<polygon points="{poligono_regular(rcx, rcy, 17, 8, math.pi / 8)}" fill="{LUA}" fill-opacity=".2" stroke="{LUA}" stroke-opacity=".6"/>')
    el.append("".join(f'<rect x="{rcx + 12 * math.cos(a) - 1:.1f}" y="{rcy + 12 * math.sin(a) - 1:.1f}" width="2" height="2" fill="{LUA}" opacity=".7"/>'
                      for a in [i * math.pi / 2 for i in range(4)]))
    el.append(f'<line class="ponteiro" x1="{rcx}" y1="{rcy}" x2="{rcx}" y2="{rcy - 12}" stroke="{OCASO}" stroke-width="2"/>')
    el.append(f'<line x1="{rcx}" y1="{rcy}" x2="{rcx + 8}" y2="{rcy}" stroke="{LUA}" stroke-opacity=".8" stroke-width="2"/>')
    el.append(f'<rect class="janela" x="{rcx - 3}" y="{topo + 70}" width="6" height="10" fill="{DOENTE}" opacity=".6"/>')
    for x, w, h, t in ((384, 52, 72, 22), (514, 40, 66, 20)):
        casa(x, w, h, t)
    css = f"""
  .ponteiro {{ transform-origin: {rcx}px {rcy}px; animation: gira 60s linear infinite; }}
  @keyframes gira {{ to {{ transform: rotate(360deg); }} }}"""
    return "<g>" + "".join(el) + "</g>", css


def secao(chave: str) -> None:
    """Título de seção em duas versões (fundo claro e escuro do GitHub)."""
    rotulo = SECOES[chave]
    L, A = 1200, 60
    for tema, cor_txt, cor_linha, cor_marca in (
        ("escuro", TINTA, BORDA, OCASO),
        ("claro", VINHO, "#d9cfdc", OCASO_ESC),
    ):
        x_txt = 34
        x_fim = x_txt + largura(rotulo, "PX", 30, 700) + 22
        tracos = "".join(
            f'<rect x="{x:.0f}" y="{A / 2 + 1}" width="8" height="3" fill="{cor_linha}"/>'
            for x in range(int(x_fim), L - 10, 14)
        )
        corpo = f"""{losango(14, A / 2 - 1, 8, cor_marca)}
<text x="{x_txt}" y="{A / 2 + 10}" font-family="{PX}" font-size="30" font-weight="700" fill="{cor_txt}">{escape(rotulo)}</text>
<g shape-rendering="crispEdges">{tracos}</g>"""
        grava(f"secao-{chave}-{tema}.svg", svg(L, A, corpo, rotulo))


# ---------------------------------------------------------------- ilustrações dos cartões
def janela_ceu(L: float, id_: str) -> str:
    """O quadro de cima de cada cartão: um pedaço de céu de fim de tarde."""
    x, y, w, h = 14, 14, L - 28, 232
    ceu = ceu_em_faixas(x, y, w, h, [(0, BREU), (.55, "#1c1032"), (.85, "#3a1530"), (1, VINHO)], 10)
    return f"""<clipPath id="j{id_}"><polygon points="{chanfro(x, y, w, h, 10)}"/></clipPath>
<g clip-path="url(#j{id_})" shape-rendering="crispEdges">{ceu}<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#pontilhado)" opacity=".18"/></g>
<polygon points="{chanfro(x, y, w, h, 10)}" fill="none" stroke="{BORDA}"/>"""


def poligono_regular(cx: float, cy: float, r: float, lados: int, giro: float = 0) -> str:
    return " ".join(f"{cx + r * math.cos(giro + 2 * math.pi * k / lados):.1f},{cy + r * math.sin(giro + 2 * math.pi * k / lados):.1f}"
                    for k in range(lados))


def ilustra_radar(cx: float, cy: float) -> tuple[str, str]:
    aneis = "".join(
        f'<polygon points="{poligono_regular(cx, cy, r, 8, math.pi / 8)}" fill="none" stroke="{ROXO_LUZ}" stroke-opacity="{0.14 + i * 0.06:.2f}"/>'
        for i, r in enumerate((88, 64, 40, 16))
    )
    cruz = f'<path d="M{cx - 94},{cy} H{cx + 94} M{cx},{cy - 94} V{cy + 94}" stroke="{ROXO_LUZ}" stroke-opacity=".12"/>'
    a = math.radians(-40)
    varredura = f"""<g class="varre"><polygon points="{cx},{cy} {cx + 88},{cy} {cx + 88 * math.cos(a / 2):.1f},{cy + 88 * math.sin(a / 2):.1f} {cx + 88 * math.cos(a):.1f},{cy + 88 * math.sin(a):.1f}" fill="{OCASO}" fill-opacity=".28"/>
<line x1="{cx}" y1="{cy}" x2="{cx + 88}" y2="{cy}" stroke="{OCASO}" stroke-width="2"/></g>"""
    rnd = random.Random(2)
    pontos = []
    for _ in range(8):
        ang, dist = rnd.uniform(0, 360), rnd.uniform(22, 80)
        pontos.append(f'<rect x="{cx + dist * math.cos(math.radians(ang)) - 2:.0f}" y="{cy + dist * math.sin(math.radians(ang)) - 2:.0f}" width="4" height="4" fill="{CINZA}" opacity=".35"/>')
    pontos.append(f'<rect x="{cx + 40}" y="{cy - 40}" width="8" height="8" fill="{DOENTE}" filter="url(#brilho)" class="vivo"/>')
    css = f"""
  .varre {{ transform-origin: {cx}px {cy}px; animation: varre 14s linear infinite; }}
  @keyframes varre {{ to {{ transform: rotate(360deg); }} }}"""
    return aneis + cruz + varredura + "".join(pontos), css


def ilustra_barras(cx: float, cy: float) -> tuple[str, str]:
    # meses: receita (bloco roxo) e o que sobra (bloco verde), desenhados como prismas
    meses = [(0.80, 0.30), (0.78, 0.36), (0.60, 0.28), (0.70, 0.16), (0.63, 0.34), (0.86, 0.44)]
    larg, gap, alt_max, prof = 22, 14, 150, 8
    x0 = cx - (len(meses) * (larg + gap) - gap) / 2 - prof / 2
    base = cy + alt_max / 2
    el = [f'<line x1="{x0 - 12}" y1="{base}" x2="{x0 + len(meses) * (larg + gap) + 4}" y2="{base}" stroke="{CINZA}" stroke-opacity=".3"/>']
    css, topo = "", []

    def prisma(x, y, w, h, frente, lado, cima, classe):
        return (f'<g class="{classe}"><rect x="{x:.0f}" y="{y:.0f}" width="{w}" height="{h:.0f}" fill="{frente}"/>'
                f'<polygon points="{x + w:.0f},{y:.0f} {x + w + prof:.0f},{y - prof:.0f} {x + w + prof:.0f},{y + h - prof:.0f} {x + w:.0f},{y + h:.0f}" fill="{lado}"/>'
                f'<polygon points="{x:.0f},{y:.0f} {x + prof:.0f},{y - prof:.0f} {x + w + prof:.0f},{y - prof:.0f} {x + w:.0f},{y:.0f}" fill="{cima}"/></g>')

    for i, (receita, sobra) in enumerate(meses):
        x = x0 + i * (larg + gap)
        h, hs = receita * alt_max, sobra * alt_max
        el.append(prisma(x, base - h, larg, h - hs, "#2c1a48", "#1c1030", "#4a2f73", f"b{i}"))
        el.append(prisma(x, base - hs, larg, hs, DOENTE, DOENTE_ESC, "#c9d97a", f"b{i}"))
        topo.append((x + larg / 2, base - hs - 14))
        css += (f"\n  .b{i} {{ transform-origin: {x + larg / 2:.0f}px {base:.0f}px;"
                f" animation: cresce 10s cubic-bezier(.2,.8,.2,1) {0.3 * i:.1f}s infinite; }}")
    d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in topo)
    el.append(f'<path d="{d}" fill="none" stroke="{OCASO}" stroke-width="1.5" stroke-dasharray="3 5" opacity=".8"/>')
    css += "\n  @keyframes cresce { 0% { transform: scaleY(0); } 20%, 85% { transform: scaleY(1); } 100% { transform: scaleY(0); } }"
    return "".join(el), css


def ilustra_leque(cx: float, cy: float) -> tuple[str, str]:
    cores = ["#241a38", ROXO, VINHO, VINHO_LUZ, OCASO, LUA, DOENTE]
    el, css = [], ""
    pivo_y = cy + 84
    for i, cor in enumerate(cores):
        ang = -48 + i * 16
        el.append(
            f'<g class="l{i}"><polygon points="{chanfro(cx - 19, pivo_y - 162, 38, 162, 6)}" fill="{cor}" stroke="{BREU}" stroke-width="2"/>'
            f'<rect x="{cx - 13}" y="{pivo_y - 152}" width="26" height="6" fill="{BREU}" fill-opacity=".25"/></g>'
        )
        css += (f"\n  .l{i} {{ transform-origin: {cx}px {pivo_y}px; transform: rotate({ang:.1f}deg);"
                f" animation: abre{i} 12s ease-in-out infinite; }}"
                f"\n  @keyframes abre{i} {{ 0%,40%,100% {{ transform: rotate({ang:.1f}deg); }} 60%,75% {{ transform: rotate({ang * 0.15:.1f}deg); }} }}")
    el.append(f'<rect x="{cx - 5}" y="{pivo_y - 17}" width="10" height="10" fill="{BREU}" stroke="{OCASO}" stroke-width="2" transform="rotate(45 {cx} {pivo_y - 12})"/>')
    return "".join(el), css


def cartao(chave: str, ilustra) -> None:
    p = PROJETOS[chave]
    L, A = 400, 460
    desenho, css = ilustra(L / 2, 128)
    linhas = quebra(p["texto"], L - 56, 21)
    assert len(linhas) <= 2, f"texto do cartão {chave} passou de 2 linhas"
    tam_titulo = min(36, (L - 56) / largura(p["titulo"], "PX", 1, 700))
    txt = "".join(
        f'<text x="28" y="{366 + i * 29}" font-family="{PX}" font-size="21" fill="{CINZA}">{escape(l)}</text>'
        for i, l in enumerate(linhas)
    )
    tags = f'<text x="28" y="{A - 28}" font-family="{HUD}" font-size="12" letter-spacing="1" fill="{CINZA}" opacity=".8">' + \
        f' <tspan fill="{OCASO}">/</tspan> '.join(escape(t) for t in p["tags"]) + "</text>"
    corpo = f"""{painel(L, A, "f" + chave)}
{janela_ceu(L, chave)}
{desenho}
{chip(28, 266, p['status'], p['cor'])}
<text x="28" y="{332}" font-family="{PX}" font-size="{tam_titulo:.1f}" font-weight="700" fill="{TINTA}">{escape(p['titulo'])}</text>
{txt}
{tags}"""
    grava(f"projeto-{chave}.svg", svg(L, A, corpo, f"{p['titulo']}: {p['texto']}", css + CSS_VIVO))


def sobre() -> None:
    """Quem é ele: caixa de diálogo de jogo antigo, ao lado da foto."""
    L, A = 1000, 300
    for l in SOBRE:
        assert largura(l, "PX", 22) < L - 80, f"linha do sobre larga demais: {l}"
    linhas = "".join(
        f'<text x="44" y="{124 + i * 34}" font-family="{PX}" font-size="22" fill="{CINZA}">{escape(l)}</text>'
        for i, l in enumerate(SOBRE)
    )
    corpo = f"""<defs>{defs_comuns()}
  <linearGradient id="fs" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{ROXO}" stop-opacity=".55"/><stop offset=".55" stop-color="{NOITE}"/><stop offset="1" stop-color="#160c1c"/>
  </linearGradient>
  <clipPath id="cs"><rect width="{L}" height="{A}" rx="22"/></clipPath>
</defs>
<rect x=".5" y=".5" width="{L - 1}" height="{A - 1}" rx="22" fill="url(#fs)" stroke="{BORDA}"/>
<g clip-path="url(#cs)"><rect width="{L}" height="{A}" fill="url(#blocos)" opacity=".3"/></g>
<rect x="8" y="8" width="{L - 16}" height="{A - 16}" rx="16" fill="none" stroke="{TINTA}" stroke-opacity=".22" stroke-width="2"/>
<text x="44" y="74" font-family="{PX}" font-size="36" font-weight="700" fill="{TINTA}">{escape(SOBRE_TITULO)}</text>
{linhas}
<rect x="44" y="{A - 42}" width="7" height="7" fill="{DOENTE}" class="vivo"/>
<text x="60" y="{A - 33}" font-family="{HUD}" font-size="13" letter-spacing="1" fill="{ROXO_LUZ}">{escape(SOBRE_PE)}</text>
{triangulo(L - 46, A - 40, 9, OCASO, "baixo", "proximo")}"""
    css = CSS_VIVO + """
  .proximo { animation: proximo 2.4s ease-in-out infinite; }
  @keyframes proximo { 50% { transform: translateY(4px); opacity: .55; } }"""
    grava("sobre.svg", svg(L, A, corpo, SOBRE_TITULO + " " + " ".join(SOBRE) + " " + SOBRE_PE, css))


def trilha() -> None:
    """A carreira como um registro: lista seca em cima, o Copan e o Itália de madrugada embaixo."""
    L, A = 1200, 480
    y0, passo = 140, 50
    el = [
        f'<rect width="{L}" height="{A}" fill="url(#ceuT)"/>',
        f'<rect width="{L}" height="{A}" fill="url(#pontilhado)" opacity=".14" shape-rendering="crispEdges"/>',
        f'<g opacity=".5">{lua(1110, 62, 30, 14, 5, 3)}</g>',
        f'<text x="48" y="72" font-family="{PX}" font-size="34" font-weight="700" fill="{TINTA}">{escape(TRILHA_TITULO)}</text>',
        "".join(f'<rect x="{x}" y="94" width="8" height="2" fill="{ROXO_LUZ}" opacity=".5"/>' for x in range(48, L - 48, 12)),
    ]
    for i, (quando, nome, nota) in enumerate(TRILHA):
        y = y0 + i * passo
        ultimo = i == len(TRILHA) - 1
        el.append(f'<text x="48" y="{y}" font-family="{HUD}" font-size="15" letter-spacing="1" fill="{DOENTE if ultimo else OCASO}">{escape(quando)}</text>')
        el.append(f'<text x="140" y="{y}" font-family="{PX}" font-size="21" font-weight="700" letter-spacing="1" fill="{TINTA}">{escape(nome.upper())}</text>')
        el.append(f'<text x="520" y="{y}" font-family="{PX}" font-size="20" fill="{CINZA}">{escape(nota)}</text>')
        if ultimo:
            x_fim = 140 + largura(nome.upper(), "PX", 21, 700, espaco=1) + 14
            el.append(f'<rect x="{x_fim:.0f}" y="{y - 11}" width="7" height="7" fill="{DOENTE}" class="vivo"/>')
        else:
            el.append("".join(f'<rect x="{x}" y="{y + 18}" width="2" height="2" fill="{BORDA}"/>' for x in range(48, L - 48, 8)))

    # São Paulo de madrugada: o Copan e o Edifício Itália, com o elevado na frente
    base, deck = A - 34, A - 80
    el.append(cidade_sp(deck, 150, .5))
    el.append(f'<rect class="nevT" x="-200" y="{deck - 50}" width="{L + 400}" height="60" fill="url(#nevoaT)"/>')
    el.append(f'<rect x="24" y="{deck}" width="{L - 48}" height="8" fill="{BREU}" stroke="{ROXO_LUZ}" stroke-opacity=".4"/>')
    for x in range(80, L - 40, 90):
        el.append(f'<polygon points="{x - 7},{deck + 8} {x + 7},{deck + 8} {x + 4},{base} {x - 4},{base}" fill="#120e1e" stroke="{ROXO_LUZ}" stroke-opacity=".25"/>')
    el.append(f'<line x1="24" y1="{base}" x2="{L - 24}" y2="{base}" stroke="{ROXO_LUZ}" stroke-opacity=".25"/>')
    el.append(f'<rect class="farol" x="24" y="{deck - 5}" width="5" height="3" fill="{OCASO}"/>')

    css = f"""
  .farol {{ animation: farol 24s linear infinite; }}
  @keyframes farol {{ 0% {{ transform: translateX(0); opacity: 0; }} 5% {{ opacity: .9; }} 95% {{ opacity: .9; }} 100% {{ transform: translateX({L - 48}px); opacity: 0; }} }}
  .nevT {{ animation: nevT 40s ease-in-out infinite alternate; }}
  @keyframes nevT {{ to {{ transform: translateX(160px); }} }}
  .terraco {{ animation: vivo 7s ease-in-out infinite; }}
  .janela {{ animation: vivo 5s ease-in-out infinite; }}{CSS_VIVO}"""
    defs = f"""<defs>{defs_comuns()}
  <linearGradient id="ceuT" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{NOITE}"/><stop offset=".6" stop-color="#140d22"/><stop offset="1" stop-color="#2a1028"/>
  </linearGradient>
  <linearGradient id="nevoaT" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{DOENTE}" stop-opacity="0"/><stop offset=".6" stop-color="{DOENTE}" stop-opacity=".1"/><stop offset="1" stop-color="{DOENTE}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="corteT"><polygon points="{chanfro(0, 0, L, A, 16)}"/></clipPath>
</defs>"""
    titulo = "Trilha, " + TRILHA_TITULO + ": " + "; ".join(f"{q}, {n}: {d}" for q, n, d in TRILHA)
    corpo = (defs + f'\n<g clip-path="url(#corteT)">' + "\n".join(el) + "</g>"
             f'\n<polygon points="{chanfro(.5, .5, L - 1, A - 1, 16)}" fill="none" stroke="{BORDA}"/>')
    grava("trilha.svg", svg(L, A, corpo, titulo, css))


def fora() -> None:
    """Fora do terminal: uma faixa curta, serra baixa no fundo."""
    L, A = 1200, 190
    linhas = quebra(FORA_TEXTO, 860, 21)
    assert len(linhas) <= 3, "texto do fora do terminal passou de 3 linhas"
    txt = "".join(
        f'<text x="48" y="{104 + i * 30}" font-family="{PX}" font-size="21" fill="{CINZA}">{escape(l)}</text>'
        for i, l in enumerate(linhas)
    )
    serra = cordilheira(330, A, 5, 120, 160, "#2a1530", "#170d1f", 41, x0=L - 330)
    corpo = f"""<defs>{defs_comuns()}
  <linearGradient id="ff" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{NOITE}"/><stop offset=".62" stop-color="{NOITE}"/><stop offset="1" stop-color="#2a1028"/>
  </linearGradient>
  <clipPath id="cf"><polygon points="{chanfro(0, 0, L, A, 14)}"/></clipPath>
</defs>
<g clip-path="url(#cf)">
<rect width="{L}" height="{A}" fill="url(#ff)"/>
<g opacity=".7">{lua(L - 120, 62, 22, 12, 9, 2)}</g>
{serra}
<rect width="{L}" height="{A}" fill="url(#pontilhado)" opacity=".14" shape-rendering="crispEdges"/>
<rect width="{L}" height="{A}" fill="url(#blocos)" opacity=".25"/>
</g>
<polygon points="{chanfro(.5, .5, L - 1, A - 1, 14)}" fill="none" stroke="{BORDA}"/>
<text x="48" y="60" font-family="{PX}" font-size="30" font-weight="700" fill="{TINTA}">fora do terminal</text>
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
    el = [painel(L, A, "a" + chave),
          f'<text x="24" y="44" font-family="{HUD}" font-size="12" letter-spacing="1.5" fill="{OCASO}">{escape(d["titulo"])}</text>']

    def caixa(x, y, w, nome, sub, destaque=False):
        borda = OCASO if destaque else BORDA
        tam = min(22, (w - 28) / largura(nome, "PX", 1, 700))
        return (f'<polygon points="{chanfro(x, y, w, h, 8)}" fill="{CAIXA}" stroke="{borda}"/>'
                f'<text x="{x + 16}" y="{y + 30}" font-family="{PX}" font-size="{tam:.1f}" font-weight="700" fill="{TINTA}">{escape(nome)}</text>'
                f'<text x="{x + 16}" y="{y + 53}" font-family="{PX}" font-size="15" fill="{CINZA}">{escape(sub)}</text>')

    ys = [y0 + i * passo for i in range(len(d["pecas"]))]
    for a, b in zip(ys, ys[1:]):
        el.append(f'<line class="fluxo" x1="{cx}" y1="{a + h}" x2="{cx}" y2="{b - 2}" stroke="{ROXO_LUZ}" stroke-opacity=".7" stroke-width="2" stroke-dasharray="4 6"/>')
        el.append(triangulo(cx, b - 6, 5, ROXO_LUZ, "baixo"))
    if "volta" in d:  # laço de aprendizado: do último de volta pra uma peça de cima
        de, para = d["volta"]
        xl = x_col + w_col
        y_de, y_para = ys[de] + h / 2, ys[para] + h / 2
        el.append(f'<path class="fluxo" d="M{xl},{y_de} H{xl + 36} V{y_para} H{xl + 10}" fill="none" stroke="{DOENTE}" stroke-opacity=".75" stroke-width="2" stroke-dasharray="4 6"/>')
        el.append(f'<polygon points="{xl + 14},{y_para - 5} {xl + 6},{y_para} {xl + 14},{y_para + 5}" fill="{DOENTE}"/>')
        el.append(f'<text x="{xl + 46}" y="{(y_de + y_para) / 2}" font-family="{HUD}" font-size="10" letter-spacing="1" fill="{DOENTE}" opacity=".9" transform="rotate(90 {xl + 46} {(y_de + y_para) / 2})" text-anchor="middle">{escape(d["volta_rotulo"])}</text>')
    if tem_lado:
        i, nome, sub = d["lado"]
        xs, ws = x_col + w_col + 26, L - (x_col + w_col + 26) - 20
        y = ys[i]
        el.append(f'<line class="fluxo" x1="{x_col + w_col}" y1="{y + h / 2}" x2="{xs}" y2="{y + h / 2}" stroke="{ROXO_LUZ}" stroke-opacity=".7" stroke-width="2" stroke-dasharray="4 6"/>')
        tam = min(18, (ws - 16) / largura(nome, "PX", 1, 700))
        el.append(f'<polygon points="{chanfro(xs, y, ws, h, 8)}" fill="{CAIXA}" stroke="{BORDA}"/>'
                  f'<text x="{xs + ws / 2}" y="{y + 30}" text-anchor="middle" font-family="{PX}" font-size="{tam:.1f}" font-weight="700" fill="{TINTA}">{escape(nome)}</text>'
                  f'<text x="{xs + ws / 2}" y="{y + 52}" text-anchor="middle" font-family="{PX}" font-size="13" fill="{CINZA}">{escape(sub)}</text>')
    for k, (nome, sub) in enumerate(d["pecas"]):
        assert largura(sub, "PX", 15) < w_col - 24, f"subtítulo largo demais: {sub}"
        el.append(caixa(x_col, ys[k], w_col, nome, sub, destaque=(k == len(ys) - 1)))
    # uma brasa que desce pelo caminho todo
    el.append(f'<rect class="pulso" x="{cx - 3.5}" y="{ys[0] + h}" width="7" height="7" fill="{OCASO}" filter="url(#brilho)"/>')
    queda = ys[-1] - ys[0] - h
    css = f"""
  .fluxo {{ animation: fluxo 4s linear infinite; }}
  @keyframes fluxo {{ to {{ stroke-dashoffset: -20; }} }}
  .pulso {{ animation: desce 12s ease-in-out infinite; }}
  @keyframes desce {{ 0% {{ transform: translateY(0); opacity: 0; }} 8% {{ opacity: 1; }} 90% {{ opacity: 1; }} 100% {{ transform: translateY({queda + h}px); opacity: 0; }} }}"""
    titulo = d["titulo"] + ": " + " → ".join(n for n, _ in d["pecas"])
    grava(f"arquitetura-{chave}.svg", svg(L, A, "\n".join(el), titulo, css))


def botoes() -> None:
    for chave, rotulo in (("email", "e-mail"), ("linkedin", "linkedin"), ("github", "repositórios")):
        L, A = 220, 56
        corpo = f"""<polygon points="{chanfro(.75, .75, L - 1.5, A - 1.5, 10)}" fill="{NOITE}" stroke="{BORDA}" stroke-width="1.5"/>
<polygon points="{chanfro(5, 5, L - 10, A - 10, 7)}" fill="none" stroke="{ROXO_LUZ}" stroke-opacity=".14"/>
<text x="24" y="{A / 2 + 7}" font-family="{PX}" font-size="20" font-weight="700" fill="{TINTA}">{escape(rotulo)}</text>
{triangulo(L - 34, A / 2, 6, OCASO)}"""
        grava(f"botao-{chave}.svg", svg(L, A, corpo, rotulo.capitalize()))


def rodape() -> None:
    L, A = 1200, 70
    w = largura(RODAPE, "HUD", 13, espaco=2) + 30
    tracos = "".join(
        f'<rect x="{x}" y="{A / 2 - 6}" width="6" height="2" fill="{ROXO_LUZ}" opacity=".3"/>'
        for x in list(range(0, int(L / 2 - w / 2 - 20), 12)) + list(range(int(L / 2 + w / 2 + 20), L, 12))
    )
    corpo = f"""<g shape-rendering="crispEdges">{tracos}</g>
<text x="{L / 2 - 8}" y="{A / 2}" text-anchor="middle" font-family="{HUD}" font-size="13" letter-spacing="2" fill="{ROXO_LUZ}">{escape(RODAPE)}</text>
<rect x="{L / 2 + w / 2 - 14:.0f}" y="{A / 2 - 10}" width="8" height="8" fill="{DOENTE}" class="vivo"/>
<text x="{L / 2}" y="{A / 2 + 22}" text-anchor="middle" font-family="{PX}" font-size="13" fill="{CINZA}" opacity=".45">{escape(RODAPE_2)}</text>"""
    grava("rodape.svg", svg(L, A, corpo, RODAPE.capitalize() + ".", CSS_VIVO))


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
