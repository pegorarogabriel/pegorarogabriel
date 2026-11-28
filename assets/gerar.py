"""Gera as imagens SVG do README do perfil.

Uso (na raiz do repositório):
    python assets/gerar.py

Para mudar um texto, edite os dados no começo deste arquivo e rode de novo.
Tudo é SVG puro: o GitHub mostra as animações em CSS, mas não carrega fontes
de fora, então os textos usam as fontes do sistema de quem está vendo.
"""

from __future__ import annotations

import math
import random
from html import escape
from pathlib import Path

PASTA = Path(__file__).parent

# ---------------------------------------------------------------- paleta
NOITE = "#0a0e1a"  # fundo mais escuro
NOITE_2 = "#111a2e"  # fundo do gradiente
SUPERFICIE = "#16213a"  # caixas por cima do fundo
BORDA = "#24304d"
TINTA = "#e9edf5"  # texto principal
APAGADO = "#8a96ad"  # texto secundário
ALMA = "#9be7ff"  # destaque frio (brilho)
OURO = "#f4c76b"  # destaque quente (o que importa)

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'Cascadia Code', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"

SEM_MOVIMENTO = """
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"""


# ---------------------------------------------------------------- dados
NOME = "Gabriel Pegoraro"
FRASE = "Engenheiro de processos de dia."
FRASE_2 = "Construtor de ferramentas no resto do tempo."
LOCAL = "São Paulo  ·  25 anos  ·  tech, engenharia e open source"
TRILHA = ["processos", "automação", "IA aplicada", "produto"]

PRINCIPIOS = [
    ("O sistema faz o trabalho pesado. A pessoa só decide.",
     "Quase tudo que eu faço termina numa fila curta de decisões, não num relatório gigante."),
    ("Regra simples antes de IA. IA antes de modelo treinado.",
     "Se dá pra resolver com um if, é um if. LLM entra onde a regra não alcança."),
    ("Teto de custo escrito no código.",
     "Orçamento não é esperança: é uma verificação antes de cada chamada paga."),
    ("Mapa antes de sair andando.",
     "A arquitetura vai pra um documento antes de virar código, e muda junto com ele."),
    ("Aprender construindo.",
     "Cada projeto é desculpa pra aprender algo de verdade: Git, arquitetura limpa, agentes, deploy."),
]

PROJETOS = {
    "prospector": dict(
        status="PÚBLICO", cor=ALMA, titulo="prospector-agente",
        texto="Agente que garimpa frete e agregamento de caminhão em posts públicos, "
              "joga fora o lixo e me manda só o que vale no Telegram. "
              "Cada ✓ ou ✗ meu ensina ele a buscar melhor.",
        tags=["Python", "LangGraph", "Claude API", "PostgreSQL", "GitHub Actions"],
    ),
    "fretio": dict(
        status="EM PRODUÇÃO", cor=OURO, titulo="Fretio",
        texto="Gestão de frota feita pra transportadora da minha família. "
              "Responde a pergunta que importa pra quem tem caminhão: "
              "quanto sobra no fim do mês?",
        tags=["Python", "Flask", "JavaScript", "nginx", "systemd"],
    ),
    "caderno": dict(
        status="EM CONSTRUÇÃO", cor="#e8a07a", titulo="Caderno do cliente",
        texto="Transforma a reunião com o cliente de um escritório de arquitetura "
              "num mood board editável peça por peça, sem a IA refazer tudo "
              "a cada ajuste. Sai um PDF pronto pra apresentar.",
        tags=["Next.js", "TypeScript", "Claude API", "Supabase", "Tailwind"],
    ),
}

INVENTARIO = [
    ("linguagens", ["Python", "TypeScript", "JavaScript", "SQL"]),
    ("IA", ["Claude", "Claude Code", "LangGraph", "LangChain", "Agentes"]),
    ("back-end", ["FastAPI", "Flask", "SQLAlchemy", "PostgreSQL", "SQLite", "Supabase"]),
    ("front-end", ["Next.js", "React", "Tailwind"]),
    ("infra", ["Linux", "nginx", "systemd", "GH Actions", "AWS"]),
    ("processos", ["Lean Six Sigma", "BPMN", "AS-IS/TO-BE", "Kaizen"]),
]

MISSOES = [
    ("Deixar o prospector-agente rodar uma semana inteira sozinho", 0.8),
    ("Arquitetura limpa e agentes que aprendem com feedback humano", 0.55),
    ("Abrir o meu trabalho pro mundo (este perfil é o começo)", 0.3),
]

SECOES = {
    "construo": ("01", "COMO EU CONSTRUO"),
    "projetos": ("02", "O MAPA: PROJETOS"),
    "inventario": ("03", "INVENTÁRIO"),
    "agora": ("04", "MISSÃO ATUAL"),
    "fora": ("05", "FORA DO TERMINAL"),
}


# ---------------------------------------------------------------- utilidades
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


def largura_sans(texto: str, tamanho: float) -> float:
    return len(texto) * tamanho * 0.56


def svg(largura: int, altura: int, corpo: str, titulo: str, estilo: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}" role="img" aria-label="{escape(titulo)}">
<title>{escape(titulo)}</title>
<style>{estilo}{SEM_MOVIMENTO}
</style>
{corpo}
</svg>
"""


def fundo(largura: int, altura: int, id_: str = "f") -> str:
    return f"""<defs>
  <linearGradient id="{id_}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{NOITE}"/><stop offset="1" stop-color="{NOITE_2}"/>
  </linearGradient>
  <filter id="brilho" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<rect width="{largura}" height="{altura}" rx="18" fill="url(#{id_})"/>
<rect x="0.5" y="0.5" width="{largura - 1}" height="{altura - 1}" rx="18" fill="none" stroke="{BORDA}"/>"""


def particulas(largura: int, altura: int, n: int, semente: int, cor: str = ALMA) -> tuple[str, str]:
    """Pontinhos de luz subindo devagar. Devolve (elementos, css)."""
    rnd = random.Random(semente)
    elementos, css = [], []
    for i in range(n):
        x, y = rnd.uniform(20, largura - 20), rnd.uniform(20, altura - 20)
        r = rnd.uniform(1.2, 2.8)
        dur, atraso = rnd.uniform(6, 13), rnd.uniform(0, 8)
        subida = rnd.uniform(25, 60)
        elementos.append(
            f'<circle class="p{i}" cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{cor}" filter="url(#brilho)"/>'
        )
        css.append(
            f"\n  .p{i} {{ opacity: 0; animation: sobe{i} {dur:.1f}s ease-in-out {atraso:.1f}s infinite; }}"
            f"\n  @keyframes sobe{i} {{ 0% {{ opacity: 0; transform: translate(0,0); }}"
            f" 30% {{ opacity: .85; }} 100% {{ opacity: 0; transform: translate({rnd.uniform(-15, 15):.0f}px,-{subida:.0f}px); }} }}"
        )
    return "\n".join(elementos), "".join(css)


def curvas_de_nivel(largura: int, altura: int, semente: int, n: int = 7) -> str:
    """Linhas de mapa topográfico, bem apagadas."""
    rnd = random.Random(semente)
    linhas = []
    for i in range(n):
        base = altura * (i + 1) / (n + 1)
        pontos = []
        for k in range(0, 13):
            x = largura * k / 12
            y = base + math.sin(k * 0.9 + i) * rnd.uniform(8, 22)
            pontos.append((x, y))
        d = f"M{pontos[0][0]:.0f},{pontos[0][1]:.0f} " + " ".join(
            f"S{(a[0] + b[0]) / 2:.0f},{b[1]:.0f} {b[0]:.0f},{b[1]:.0f}" for a, b in zip(pontos, pontos[1:])
        )
        linhas.append(f'<path d="{d}" fill="none" stroke="{ALMA}" stroke-opacity="0.05" stroke-width="1.2"/>')
    return "\n".join(linhas)


def grava(nome: str, conteudo: str) -> None:
    (PASTA / nome).write_text(conteudo, encoding="utf-8", newline="\n")
    print("gerado", nome)


# ---------------------------------------------------------------- peças
def cabecalho() -> None:
    L, A = 1200, 400
    pts, css_pts = particulas(L, A, 22, 7)
    xs = [120, 420, 720, 1020]
    y_trilha = 318
    trilha = [
        f'<path d="M60,{y_trilha} C260,{y_trilha - 30} 300,{y_trilha + 30} 420,{y_trilha} '
        f'S640,{y_trilha - 26} 720,{y_trilha} S940,{y_trilha + 24} 1020,{y_trilha} L1140,{y_trilha - 6}" '
        f'fill="none" stroke="{APAGADO}" stroke-opacity=".45" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round" class="trilha"/>'
    ]
    for i, (x, rotulo) in enumerate(zip(xs, TRILHA)):
        ultimo = i == len(xs) - 1
        cor = OURO if ultimo else ALMA
        if ultimo:
            trilha.append(f'<circle cx="{x}" cy="{y_trilha}" r="16" fill="none" stroke="{OURO}" stroke-opacity=".5" class="pulso"/>')
        trilha.append(f'<rect x="{x - 7}" y="{y_trilha - 7}" width="14" height="14" transform="rotate(45 {x} {y_trilha})" fill="{NOITE}" stroke="{cor}" stroke-width="2" filter="url(#brilho)"/>')
        trilha.append(f'<text x="{x}" y="{y_trilha + 40}" text-anchor="middle" font-family="{MONO}" font-size="16" letter-spacing="1" fill="{cor if ultimo else APAGADO}">{escape(rotulo)}</text>')
    trilha.append(f'<text x="{xs[-1]}" y="{y_trilha - 30}" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{OURO}" opacity=".9">você está aqui</text>')

    corpo = f"""{fundo(L, A)}
{curvas_de_nivel(L, A, 3)}
{pts}
<text x="72" y="92" font-family="{MONO}" font-size="18" letter-spacing="2" fill="{ALMA}">~/pegorarogabriel<tspan class="cursor">▍</tspan></text>
<text x="70" y="168" font-family="{SANS}" font-size="72" font-weight="700" fill="{TINTA}" letter-spacing="-1">{escape(NOME)}</text>
<text x="72" y="214" font-family="{SANS}" font-size="27" fill="{TINTA}">{escape(FRASE)} <tspan fill="{OURO}">{escape(FRASE_2)}</tspan></text>
<text x="72" y="252" font-family="{MONO}" font-size="16" letter-spacing="1" fill="{APAGADO}">{escape(LOCAL)}</text>
{chr(10).join(trilha)}"""
    css = f"""
  .cursor {{ animation: pisca 1.1s steps(1) infinite; }}
  @keyframes pisca {{ 50% {{ opacity: 0; }} }}
  .pulso {{ transform-origin: {xs[-1]}px {y_trilha}px; animation: pulso 2.4s ease-out infinite; }}
  @keyframes pulso {{ 0% {{ transform: scale(.6); opacity: .9; }} 100% {{ transform: scale(1.9); opacity: 0; }} }}
  .trilha {{ animation: anda 30s linear infinite; }}
  @keyframes anda {{ to {{ stroke-dashoffset: -220; }} }}{css_pts}"""
    grava("cabecalho.svg", svg(L, A, corpo, f"{NOME}: {FRASE} {FRASE_2}", css))


def avatar() -> None:
    """Moldura com monograma. Fica no lugar da foto até ela chegar."""
    L = 300
    c = L / 2
    pts, css_pts = particulas(L, L, 8, 11)
    corpo = f"""{fundo(L, L)}
<circle cx="{c}" cy="{c}" r="104" fill="none" stroke="{ALMA}" stroke-opacity=".18" stroke-dasharray="3 7" class="gira"/>
<circle cx="{c}" cy="{c}" r="84" fill="{SUPERFICIE}" stroke="{BORDA}"/>
{pts}
<text x="{c}" y="{c + 22}" text-anchor="middle" font-family="{SANS}" font-size="62" font-weight="700" fill="{TINTA}" letter-spacing="2">GP</text>
<rect x="{c - 5}" y="{c + 44}" width="10" height="10" transform="rotate(45 {c} {c + 49})" fill="{OURO}" filter="url(#brilho)"/>"""
    css = f"""
  .gira {{ transform-origin: {c}px {c}px; animation: gira 40s linear infinite; }}
  @keyframes gira {{ to {{ transform: rotate(360deg); }} }}{css_pts}"""
    grava("avatar.svg", svg(L, L, corpo, "Gabriel Pegoraro", css))


def secao(chave: str) -> None:
    """Título de seção em duas versões (fundo claro e escuro do GitHub)."""
    num, rotulo = SECOES[chave]
    L, A = 1200, 64
    for tema, cor_txt, cor_num, cor_linha in (
        ("escuro", TINTA, ALMA, ALMA),
        ("claro", "#1f2937", "#0e7490", "#0e7490"),
    ):
        x_fim_txt = 62 + largura_mono(f"{num}  {rotulo}", 20) + 24
        corpo = f"""<defs><linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{cor_linha}" stop-opacity=".55"/><stop offset="1" stop-color="{cor_linha}" stop-opacity="0"/></linearGradient></defs>
<rect x="22" y="{A / 2 - 7}" width="14" height="14" transform="rotate(45 29 {A / 2})" fill="none" stroke="{cor_num}" stroke-width="2"/>
<text x="62" y="{A / 2 + 7}" font-family="{MONO}" font-size="20" letter-spacing="3" fill="{cor_txt}"><tspan fill="{cor_num}">{num}</tspan>  {escape(rotulo)}</text>
<rect x="{x_fim_txt:.0f}" y="{A / 2}" width="{L - x_fim_txt - 10:.0f}" height="1.5" fill="url(#l)"/>"""
        grava(f"secao-{chave}-{tema}.svg", svg(L, A, corpo, rotulo))


def principios() -> None:
    L = 1200
    linha_a = 112
    A = 40 + linha_a * len(PRINCIPIOS)
    itens = []
    for i, (titulo, sub) in enumerate(PRINCIPIOS):
        y = 30 + i * linha_a
        itens.append(f"""<g transform="translate(0,{y})">
  <rect x="36" y="0" width="{L - 72}" height="{linha_a - 16}" rx="12" fill="{SUPERFICIE}" stroke="{BORDA}"/>
  <text x="70" y="58" font-family="{MONO}" font-size="30" fill="{OURO if i == 0 else ALMA}" opacity=".9">{i + 1:02d}</text>
  <text x="140" y="42" font-family="{SANS}" font-size="27" font-weight="600" fill="{TINTA}">{escape(titulo)}</text>
  <text x="140" y="76" font-family="{SANS}" font-size="20" fill="{APAGADO}">{escape(sub)}</text>
</g>""")
    corpo = f"{fundo(L, A)}\n{curvas_de_nivel(L, A, 5, 5)}\n" + "\n".join(itens)
    grava("principios.svg", svg(L, A, corpo, "Como eu construo: " + " ".join(t for t, _ in PRINCIPIOS)))


def ilustra_radar(cx: float, cy: float) -> tuple[str, str]:
    aneis = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ALMA}" stroke-opacity="{0.10 + i * 0.04:.2f}"/>'
        for i, r in enumerate((110, 80, 50, 20))
    )
    cruz = (f'<path d="M{cx - 118},{cy} H{cx + 118} M{cx},{cy - 118} V{cy + 118}" stroke="{ALMA}" stroke-opacity=".08"/>')
    varredura = f"""<g class="varre"><path d="M{cx},{cy} L{cx + 110},{cy} A110,110 0 0,0 {cx + 110 * math.cos(math.radians(-38)):.1f},{cy + 110 * math.sin(math.radians(-38)):.1f} Z" fill="{ALMA}" fill-opacity=".14"/>
<line x1="{cx}" y1="{cy}" x2="{cx + 110}" y2="{cy}" stroke="{ALMA}" stroke-opacity=".7" stroke-width="2"/></g>"""
    rnd = random.Random(2)
    pontos = []
    for i in range(9):
        ang, dist = rnd.uniform(0, 360), rnd.uniform(28, 102)
        x, y = cx + dist * math.cos(math.radians(ang)), cy + dist * math.sin(math.radians(ang))
        pontos.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3" fill="{APAGADO}" opacity=".5"/>')
    pontos.append(f'<circle cx="{cx + 58}" cy="{cy - 46}" r="5" fill="{OURO}" filter="url(#brilho)" class="achado"/>')
    css = f"""
  .varre {{ transform-origin: {cx}px {cy}px; animation: varre 5s linear infinite; }}
  @keyframes varre {{ to {{ transform: rotate(360deg); }} }}
  .achado {{ animation: achado 2s ease-in-out infinite; }}
  @keyframes achado {{ 50% {{ opacity: .35; }} }}"""
    return aneis + cruz + varredura + "".join(pontos), css


def ilustra_barras(cx: float, cy: float) -> tuple[str, str]:
    # meses: receita (barra) e o que sobra (parte dourada)
    meses = [(0.80, 0.30), (0.78, 0.36), (0.60, 0.28), (0.70, 0.16), (0.63, 0.34), (0.86, 0.42)]
    larg, gap, alt_max = 26, 12, 170
    x0 = cx - (len(meses) * (larg + gap) - gap) / 2
    base = cy + alt_max / 2
    elementos, css = [f'<line x1="{x0 - 14}" y1="{base}" x2="{x0 + len(meses) * (larg + gap) + 2}" y2="{base}" stroke="{APAGADO}" stroke-opacity=".4"/>'], ""
    topo_sobra = []
    for i, (receita, sobra) in enumerate(meses):
        x = x0 + i * (larg + gap)
        h, hs = receita * alt_max, sobra * alt_max
        elementos.append(f'<rect class="b{i}" x="{x:.0f}" y="{base - h:.0f}" width="{larg}" height="{h:.0f}" rx="4" fill="{ALMA}" fill-opacity=".16" stroke="{ALMA}" stroke-opacity=".35"/>')
        elementos.append(f'<rect class="b{i}" x="{x:.0f}" y="{base - hs:.0f}" width="{larg}" height="{hs:.0f}" rx="4" fill="{OURO}" fill-opacity=".85"/>')
        topo_sobra.append((x + larg / 2, base - hs))
        css += (f"\n  .b{i} {{ transform-origin: {x + larg / 2:.0f}px {base:.0f}px;"
                f" animation: cresce 1s cubic-bezier(.2,.8,.2,1) {0.15 * i:.2f}s both; }}")
    d = "M" + " L".join(f"{x:.0f},{y - 14:.0f}" for x, y in topo_sobra)
    elementos.append(f'<path d="{d}" fill="none" stroke="{OURO}" stroke-width="2" stroke-dasharray="4 5" opacity=".8"/>')
    elementos.append(f'<text x="{cx}" y="{base + 34}" text-anchor="middle" font-family="{MONO}" font-size="15" fill="{OURO}">o que sobra no mês</text>')
    css += "\n  @keyframes cresce { from { transform: scaleY(0); } }"
    return "".join(elementos), css


def ilustra_leque(cx: float, cy: float) -> tuple[str, str]:
    cores = ["#5c4033", "#a0522d", "#c08a64", "#d9b99b", "#ede4d8", "#7d8b6a", "#4f5d4a"]
    elementos, css = [], ""
    pivo_y = cy + 95
    for i, cor in enumerate(cores):
        ang = -48 + i * 16
        elementos.append(
            f'<g class="l{i}"><rect x="{cx - 22}" y="{pivo_y - 190}" width="44" height="190" rx="8" fill="{cor}" stroke="{NOITE}" stroke-width="2"/>'
            f'<rect x="{cx - 16}" y="{pivo_y - 182}" width="32" height="10" rx="2" fill="{NOITE}" fill-opacity=".18"/></g>'
        )
        css += (f"\n  .l{i} {{ transform-origin: {cx}px {pivo_y}px; transform: rotate({ang:.1f}deg);"
                f" animation: abre{i} 6s ease-in-out infinite; }}"
                f"\n  @keyframes abre{i} {{ 0%,100% {{ transform: rotate({ang * 0.15:.1f}deg); }} 35%,75% {{ transform: rotate({ang:.1f}deg); }} }}")
    elementos.append(f'<circle cx="{cx}" cy="{pivo_y - 12}" r="6" fill="{NOITE}" stroke="{OURO}" stroke-width="2"/>')
    return "".join(elementos), css


def cartao(chave: str, ilustra) -> None:
    p = PROJETOS[chave]
    L, A = 1200, 330
    desenho, css = ilustra(200, 165)
    linhas = quebra(p["texto"], 62)
    assert len(linhas) <= 3, f"texto do cartão {chave} passou de 3 linhas"
    txt = "".join(
        f'<text x="420" y="{156 + i * 32}" font-family="{SANS}" font-size="22" fill="{APAGADO}">{escape(l)}</text>'
        for i, l in enumerate(linhas)
    )
    larg_status = len(p["status"]) * (14 * 0.62 + 2) + 40
    tags, x = [], 420
    for t in p["tags"]:
        w = largura_mono(t, 15) + 28
        tags.append(
            f'<rect x="{x:.0f}" y="268" width="{w:.0f}" height="32" rx="16" fill="{SUPERFICIE}" stroke="{BORDA}"/>'
            f'<text x="{x + w / 2:.0f}" y="289" text-anchor="middle" font-family="{MONO}" font-size="15" fill="{TINTA}">{escape(t)}</text>'
        )
        x += w + 10
    corpo = f"""{fundo(L, A, "f" + chave)}
<rect x="24" y="24" width="352" height="282" rx="14" fill="{NOITE}" stroke="{BORDA}"/>
{desenho}
<rect x="420" y="42" width="{larg_status:.0f}" height="28" rx="14" fill="{p['cor']}" fill-opacity=".12" stroke="{p['cor']}" stroke-opacity=".6"/>
<circle cx="437" cy="56" r="4" fill="{p['cor']}" class="vivo"/>
<text x="449" y="61" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{p['cor']}">{escape(p['status'])}</text>
<text x="420" y="114" font-family="{SANS}" font-size="44" font-weight="700" fill="{TINTA}">{escape(p['titulo'])}</text>
{txt}
{''.join(tags)}"""
    css += """
  .vivo { animation: vivo 1.8s ease-in-out infinite; }
  @keyframes vivo { 50% { opacity: .25; } }"""
    grava(f"projeto-{chave}.svg", svg(L, A, corpo, f"{p['titulo']}: {p['texto']}", css))


def inventario() -> None:
    L = 1200
    slot_l, slot_a, gap = 148, 54, 12
    linha_a = slot_a + gap
    A = 70 + linha_a * len(INVENTARIO) + 26
    elementos = [f'<text x="44" y="52" font-family="{MONO}" font-size="15" letter-spacing="2" fill="{APAGADO}">ITENS EQUIPADOS · {sum(len(i) for _, i in INVENTARIO)}</text>']
    css = ""
    n = 0
    for r, (categoria, itens) in enumerate(INVENTARIO):
        y = 76 + r * linha_a
        elementos.append(f'<text x="44" y="{y + 34}" font-family="{MONO}" font-size="16" fill="{ALMA}">{escape(categoria)}</text>')
        for c, item in enumerate(itens):
            x = 200 + c * (slot_l + gap)
            tam = 16 if len(item) <= 12 else 14
            elementos.append(
                f'<g class="s{n}"><rect x="{x}" y="{y}" width="{slot_l}" height="{slot_a}" rx="10" fill="{SUPERFICIE}" stroke="{BORDA}"/>'
                f'<rect x="{x + 1}" y="{y + 1}" width="{slot_l - 2}" height="10" rx="9" fill="#ffffff" fill-opacity=".03"/>'
                f'<text x="{x + slot_l / 2}" y="{y + slot_a / 2 + 6}" text-anchor="middle" font-family="{MONO}" font-size="{tam}" fill="{TINTA}">{escape(item)}</text></g>'
            )
            css += f"\n  .s{n} rect:first-child {{ animation: luz 9s ease-in-out {0.33 * n:.2f}s infinite; }}"
            n += 1
    css += f"\n  @keyframes luz {{ 0%, 12%, 100% {{ stroke: {BORDA}; }} 6% {{ stroke: {ALMA}; }} }}"
    corpo = f"{fundo(L, A)}\n" + "\n".join(elementos)
    resumo = "; ".join(f"{c}: {', '.join(i)}" for c, i in INVENTARIO)
    grava("inventario.svg", svg(L, A, corpo, "Inventário. " + resumo, css))


def missao() -> None:
    L = 1200
    linha_a = 88
    A = 78 + linha_a * len(MISSOES) + 12
    elementos = [f'<text x="44" y="52" font-family="{MONO}" font-size="15" letter-spacing="2" fill="{APAGADO}">DIÁRIO DE MISSÕES</text>']
    css = ""
    for i, (texto, prog) in enumerate(MISSOES):
        y = 80 + i * linha_a
        cor = OURO if i == 0 else ALMA
        barra = 1100 - 92
        elementos.append(
            f'<rect x="{44 + 1}" y="{y + 4}" width="16" height="16" transform="rotate(45 {53} {y + 12})" fill="none" stroke="{cor}" stroke-width="2"/>'
            f'<text x="88" y="{y + 20}" font-family="{SANS}" font-size="24" fill="{TINTA}">{escape(texto)}</text>'
            f'<rect x="88" y="{y + 40}" width="{barra}" height="8" rx="4" fill="{SUPERFICIE}" stroke="{BORDA}"/>'
            f'<rect class="m{i}" x="88" y="{y + 40}" width="{barra * prog:.0f}" height="8" rx="4" fill="{cor}" filter="url(#brilho)"/>'
        )
        css += (f"\n  .m{i} {{ transform-origin: 88px {y + 44}px;"
                f" animation: enche 1.6s cubic-bezier(.2,.8,.2,1) {0.3 + 0.25 * i:.2f}s both; }}")
    css += "\n  @keyframes enche { from { transform: scaleX(0); } }"
    corpo = f"{fundo(L, A)}\n" + "\n".join(elementos)
    grava("missao.svg", svg(L, A, corpo, "Missão atual: " + "; ".join(t for t, _ in MISSOES), css))


def botoes() -> None:
    for chave, rotulo, simbolo in (
        ("email", "E-MAIL", "✉"),
        ("linkedin", "LINKEDIN", "in"),
        ("github", "REPOS", "◆"),
    ):
        L, A = 220, 56
        corpo = f"""<rect x="1" y="1" width="{L - 2}" height="{A - 2}" rx="28" fill="{NOITE}" stroke="{ALMA}" stroke-opacity=".55" stroke-width="1.5"/>
<circle cx="30" cy="{A / 2}" r="15" fill="{ALMA}" fill-opacity=".12"/>
<text x="30" y="{A / 2 + 6}" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="700" fill="{ALMA}">{simbolo}</text>
<text x="{(L + 50) / 2}" y="{A / 2 + 6}" text-anchor="middle" font-family="{MONO}" font-size="16" letter-spacing="3" fill="{TINTA}">{rotulo}</text>"""
        grava(f"botao-{chave}.svg", svg(L, A, corpo, rotulo.capitalize()))


def rodape() -> None:
    L, A = 1200, 150
    pts, css_pts = particulas(L, A, 12, 21)
    corpo = f"""{fundo(L, A)}
{pts}
<path d="M80,{A / 2} H{L / 2 - 40}" stroke="{APAGADO}" stroke-opacity=".4" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round"/>
<path d="M{L / 2 + 40},{A / 2} H{L - 80}" stroke="{APAGADO}" stroke-opacity=".4" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round"/>
<circle cx="{L / 2}" cy="{A / 2}" r="22" fill="none" stroke="{OURO}" stroke-opacity=".5" class="pulso"/>
<rect x="{L / 2 - 9}" y="{A / 2 - 9}" width="18" height="18" transform="rotate(45 {L / 2} {A / 2})" fill="{OURO}" filter="url(#brilho)"/>
<text x="{L / 2}" y="{A / 2 + 52}" text-anchor="middle" font-family="{MONO}" font-size="15" letter-spacing="2" fill="{APAGADO}">progresso salvo · obrigado por explorar até aqui</text>"""
    css = f"""
  .pulso {{ transform-origin: {L / 2}px {A / 2}px; animation: pulso 2.6s ease-out infinite; }}
  @keyframes pulso {{ 0% {{ transform: scale(.6); opacity: .9; }} 100% {{ transform: scale(2); opacity: 0; }} }}{css_pts}"""
    grava("rodape.svg", svg(L, A, corpo, "Progresso salvo. Obrigado por explorar até aqui.", css))


if __name__ == "__main__":
    cabecalho()
    avatar()
    for chave in SECOES:
        secao(chave)
    principios()
    cartao("prospector", ilustra_radar)
    cartao("fretio", ilustra_barras)
    cartao("caderno", ilustra_leque)
    inventario()
    missao()
    botoes()
    rodape()
