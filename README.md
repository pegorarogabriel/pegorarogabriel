<!--
  ESPAÇO DA FOTO
  1. Salve sua imagem em assets/eu.png (ou .jpg) neste repositório.
  2. Na linha <img> logo abaixo, apague as marcas de comentário do começo e do fim.
  O align="right" põe a foto à direita, com o texto correndo ao lado.
  Uma largura de 200 a 260 px fica boa no desktop e no celular.
-->
<!-- <img src="assets/eu.png" alt="Gabriel" width="230" align="right"> -->

# Gabriel Pegoraro

**Engenheiro de processos de dia. Construtor de ferramentas no resto do tempo.**
São Paulo · 25 anos

Passo o dia olhando processos e fazendo a mesma pergunta: *por que isso ainda é feito à mão?*
Quando a resposta é "porque ninguém parou pra fazer", eu paro e faço.

Comecei automatizando tarefa chata com Python e robô. No caminho descobri que o código resolve só metade do problema: a outra metade é entender o processo. Hoje eu junto as duas coisas, no trabalho e nos projetos que faço por conta própria.

Gosto de coisa que **roda no mundo real, com gente de verdade usando**: o sistema que a transportadora da minha família usa todo mês, a ferramenta que uma arquiteta testa e me devolve feedback no mesmo dia, o agente que me manda oportunidade no celular de manhã.

<br clear="right">

## 🧭 Como eu construo

- **O sistema faz o trabalho pesado, a pessoa só decide.** Quase tudo que eu faço termina numa fila curta de decisões, não num relatório gigante.
- **Regra simples antes de IA, IA antes de modelo treinado.** Se dá pra resolver com um `if`, é um `if`. LLM entra onde regra não alcança.
- **Teto de custo escrito no código.** Orçamento não é esperança: é uma verificação antes de cada chamada paga.
- **Mapa antes de sair andando.** A arquitetura vai pra um documento antes de virar código, e muda junto com ele.
- **Aprender construindo.** Cada projeto é desculpa pra aprender algo novo de verdade: Git, arquitetura limpa, agentes, deploy.

## 🗺️ Projetos

### [prospector-agente](https://github.com/pegorarogabriel/prospector-agente) · público

Um agente que procura oportunidades de **agregamento de caminhão e frete** em posts públicos, joga fora o lixo e me manda só o que vale a pena no Telegram. Eu respondo ✓ ou ✗ com um motivo, e isso ensina o agente a buscar e filtrar melhor na semana seguinte.

- Escolhe onde buscar com **Thompson Sampling**: cada termo de busca tem um placar, e os que acertam ganham mais orçamento.
- Triagem em camadas: regras fixas (idade, região, duplicados) e depois um **LLM juiz** que justifica cada decisão.
- Um **agente semanal em LangGraph** lê meus motivos de rejeição, propõe ajustes e testa cada um contra o histórico antes de aplicar. Com guardrails em código e botão de desfazer.
- Roda sozinho no GitHub Actions, sem servidor. Nenhum dado coletado entra no repositório.

`Python` `LangGraph` `Claude API` `PostgreSQL` `GitHub Actions` `Telegram Bot API`

### Fretio · em produção

Sistema de gestão de frota que criei para a transportadora da minha família. Responde a pergunta que importa para quem tem caminhão: **quanto sobra no fim do mês** depois de diesel, manutenção e parcela. Lançamento de rotas, manutenção parcelada, abastecimento, fluxo de caixa por conta, DRE mensal e relatórios por motorista e caminhão. Roda em servidor próprio com cerca de 200 rotas por mês, e foi pensado como white-label para outras transportadoras.

`Python` `Flask` `JavaScript` `nginx` `systemd`

### Caderno do cliente · em construção

Ferramenta para escritórios de arquitetura: transforma o que o cliente trouxe numa reunião (conversa gravada, prints, fotos, pastas do Pinterest) num **mood board editável peça por peça**, sem a IA recriar tudo a cada ajuste. No fim sai um PDF de apresentação. Quem valida é quem usa: uma arquiteta, toda semana.

`Next.js` `TypeScript` `Claude API` `Supabase` `Tailwind`

<details>
<summary><b>Mais pra trás no mapa</b></summary>

<br>

- **FacebookProspector**: a primeira versão do prospector. Coletava, filtrava e montava uma fila de triagem, mas dependia de eu revisar tudo à mão. Foi olhando as minhas próprias decisões nele que eu percebi que precisava de regras antes de modelo, e depois de um agente que aprende com o meu feedback. Virou o `prospector-agente`.
- **Robôs no trabalho**: automações em Python, SAP e Power Platform que tiram gente de tarefa repetitiva. Não dá pra abrir o código, mas é de onde vem quase tudo que eu sei sobre processo.

</details>

## 🎒 Inventário

| | |
|---|---|
| **Linguagens** | Python, TypeScript, JavaScript, SQL |
| **IA** | Claude (API e Claude Code), LangGraph, LangChain, agentes com ferramentas e guardrails |
| **Back-end e dados** | FastAPI, Flask, SQLAlchemy, PostgreSQL, SQLite, Supabase, AWS (Athena, Glue, QuickSight) |
| **Front-end** | Next.js, React, Tailwind |
| **Infra** | Linux, nginx, systemd, GitHub Actions |
| **Processos** | Lean Six Sigma (Green Belt), BPMN, mapeamento AS-IS / TO-BE |

## 🔭 Agora

- Deixando o `prospector-agente` rodar uma semana inteira sozinho, do jeito que foi desenhado.
- Estudando arquitetura limpa e agentes que aprendem com feedback humano.
- Aprendendo a abrir o meu trabalho: este perfil é parte disso.

## 🎮 Fora do terminal

Videogame, principalmente os que te largam num mundo sem mapa e deixam você se perder até entender como ele funciona. Você morre, volta, acha um atalho que estava ali o tempo todo.

Desconfio que é o mesmo motivo de eu gostar de engenharia: todo processo tem um atalho escondido esperando alguém achar.

---

<p align="center">
  <a href="https://www.linkedin.com/in/gabrielpegoraro">LinkedIn</a>
</p>
