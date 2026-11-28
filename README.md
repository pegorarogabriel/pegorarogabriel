<!--
  As imagens deste README são SVGs em assets/, geradas por assets/gerar.py.
  Para mudar um texto delas: edite o começo do gerar.py e rode `python assets/gerar.py`.
-->

<p align="center">
  <img src="assets/cabecalho.svg" width="100%" alt="Gabriel Pegoraro. Engenheiro de processos de dia. Construtor de ferramentas no resto do tempo.">
</p>

<!--
  ESPAÇO DA FOTO
  Salve sua foto em assets/eu.png (quadrada fica melhor) e troque
  src="assets/avatar.svg" por src="assets/eu.png" na linha abaixo.
-->
<img src="assets/avatar.svg" width="200" align="right" alt="Gabriel">

### Oi, eu sou o Gabriel.

Passo o dia olhando processos e fazendo a mesma pergunta: ***por que isso ainda é feito à mão?***
Quando a resposta é "porque ninguém parou pra fazer", eu paro e faço.

Comecei automatizando tarefa chata com Python e robô. No caminho descobri que o código resolve só metade do problema: a outra metade é entender o processo. Hoje eu junto as duas coisas.

Gosto de coisa que **roda no mundo real, com gente de verdade usando**: o sistema que a transportadora da minha família usa todo mês, a ferramenta que uma arquiteta testa e me devolve feedback no mesmo dia, o agente que me manda oportunidade no celular de manhã.

<br clear="right">
<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/secao-construo-escuro.svg">
  <img src="assets/secao-construo-claro.svg" width="100%" alt="01 · Como eu construo">
</picture>

<img src="assets/principios.svg" width="100%" alt="1. O sistema faz o trabalho pesado, a pessoa só decide. 2. Regra simples antes de IA, IA antes de modelo treinado. 3. Teto de custo escrito no código. 4. Mapa antes de sair andando. 5. Aprender construindo.">

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/secao-projetos-escuro.svg">
  <img src="assets/secao-projetos-claro.svg" width="100%" alt="02 · O mapa: projetos">
</picture>

<a href="https://github.com/pegorarogabriel/prospector-agente">
  <img src="assets/projeto-prospector.svg" width="100%" alt="prospector-agente: agente que garimpa frete e agregamento de caminhão em posts públicos e aprende com o meu feedback">
</a>

> **Como funciona:** todo dia ele escolhe onde buscar com **Thompson Sampling** (cada termo de busca tem um placar e os que acertam ganham mais orçamento), joga fora o lixo com regras fixas e um **LLM juiz** que justifica cada decisão, e manda os aprovados pro meu Telegram. No domingo, um **agente em LangGraph** lê os meus motivos de rejeição, propõe ajustes e testa cada um contra o histórico antes de aplicar, com guardrails em código e botão de desfazer. Roda sozinho no GitHub Actions, sem servidor. &nbsp;→&nbsp; [ver o repositório](https://github.com/pegorarogabriel/prospector-agente) · [ler a arquitetura](https://github.com/pegorarogabriel/prospector-agente/blob/main/docs/arquitetura.md)

<img src="assets/projeto-fretio.svg" width="100%" alt="Fretio: gestão de frota feita para a transportadora da minha família">

> **O que ele faz:** lançamento de rotas com custo por tipo de operação, manutenção parcelada, abastecimento, fluxo de caixa por conta, DRE mensal e relatórios por motorista e caminhão. Em produção, em servidor próprio, com cerca de **200 rotas por mês**, e pensado como white-label para outras transportadoras. &nbsp;·&nbsp; *código privado*

<img src="assets/projeto-caderno.svg" width="100%" alt="Caderno do cliente: mood boards editáveis para escritórios de arquitetura">

> **A ideia:** o arquiteto joga ali o que o cliente trouxe (conversa gravada, prints, fotos, pastas do Pinterest) e sai um **mood board editável peça por peça**: troca um material, ajusta uma cor, e a IA mexe só naquilo. No fim, um PDF de apresentação. Quem valida é quem usa: uma arquiteta, toda semana. &nbsp;·&nbsp; *código privado*

<details>
<summary><b>Mais pra trás no mapa</b></summary>
<br>

- **FacebookProspector**: a primeira versão do prospector. Coletava, filtrava e montava uma fila de triagem, mas dependia de eu revisar tudo à mão. Olhando as minhas próprias decisões nele, percebi que precisava de regras antes de modelo, e depois de um agente que aprende com o meu feedback. Virou o `prospector-agente`.
- **Robôs do dia a dia**: automações em Python, SAP e Power Platform que tiram gente de tarefa repetitiva. Não dá pra abrir o código, mas é de onde vem quase tudo que eu sei sobre processo.

</details>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/secao-inventario-escuro.svg">
  <img src="assets/secao-inventario-claro.svg" width="100%" alt="03 · Inventário">
</picture>

<img src="assets/inventario.svg" width="100%" alt="Linguagens: Python, TypeScript, JavaScript, SQL. IA: Claude, Claude Code, LangGraph, LangChain, agentes. Back-end: FastAPI, Flask, SQLAlchemy, PostgreSQL, SQLite, Supabase. Front-end: Next.js, React, Tailwind. Infra: Linux, nginx, systemd, GitHub Actions, AWS. Processos: Lean Six Sigma, BPMN, AS-IS/TO-BE, Kaizen.">

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/secao-agora-escuro.svg">
  <img src="assets/secao-agora-claro.svg" width="100%" alt="04 · Missão atual">
</picture>

<img src="assets/missao.svg" width="100%" alt="Deixar o prospector-agente rodar uma semana inteira sozinho. Estudar arquitetura limpa e agentes que aprendem com feedback humano. Abrir o meu trabalho pro mundo, e este perfil é o começo.">

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/secao-fora-escuro.svg">
  <img src="assets/secao-fora-claro.svg" width="100%" alt="05 · Fora do terminal">
</picture>

Videogame, principalmente os que te largam num mundo sem mapa e deixam você se perder até entender como ele funciona. Você morre, volta, e acha um atalho que estava ali o tempo todo.

Desconfio que é o mesmo motivo de eu gostar de engenharia: **todo processo tem um atalho escondido esperando alguém achar.**

<br>

<p align="center">
  <a href="mailto:gabrielpegoraro2@gmail.com"><img src="assets/botao-email.svg" height="48" alt="E-mail: gabrielpegoraro2@gmail.com"></a>
  &nbsp;
  <a href="https://www.linkedin.com/in/gabrielpegoraro"><img src="assets/botao-linkedin.svg" height="48" alt="LinkedIn"></a>
  &nbsp;
  <a href="https://github.com/pegorarogabriel?tab=repositories"><img src="assets/botao-github.svg" height="48" alt="Repositórios"></a>
</p>

<p align="center"><sub>gabrielpegoraro2@gmail.com</sub></p>

<img src="assets/rodape.svg" width="100%" alt="Progresso salvo. Obrigado por explorar até aqui.">
