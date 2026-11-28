# BREU: a prova da falta de luz, para o condomínio

**Um prédio sozinho não consegue provar nada; nove prédios com a mesma prova medida conseguem.**

Um sensor em cada prédio mede a hora exata da queda e da volta. Um agente transforma essa medida em **prova**: diagnostica a causa com fontes públicas, monta o **dossiê do prejuízo** do condomínio, mostra **casos semelhantes reais** e junta os prédios atingidos numa **ação conjunta**. Começamos por Laranjeiras, no Rio, que tem rede aérea.

Builders Day Rio · 1565 × Taicor · 28/11/2026 · **Trilha 2 (Aberta)**

> **Dataset montado pelo time.** Na Trilha Aberta não recebemos nem o problema nem os dados prontos. Cruzamos dados públicos brutos: pluviômetros e meteorologia do Alerta Rio, chamados de poda do 1746, atributos dos conjuntos da LIGHT na ANEEL, a agenda de manutenção programada da Light e os limites de bairros do Data.Rio, além de 15 decisões judiciais reais com link ([`dataset/`](dataset/README.md)). Validamos tudo com um síndico de Laranjeiras ([entrevista](docs/entrevista-sindico.md)).

> **Deploy:** **https://buildersday-energia.onrender.com/app** · mobile em [`/m`](https://buildersday-energia.onrender.com/m) · "Estou sem luz" em [`/semluz`](https://buildersday-energia.onrender.com/semluz) · health check em [`/saude`](https://buildersday-energia.onrender.com/saude)
>
> O plano grátis do Render dorme sem uso: a primeira carga pode levar cerca de 1 minuto.

---

## Demo

### 1. O aplicativo BREU (o produto)

<p align="center"><a href="demo/demo-com-legendas.md"><img src="demo/prints/02-mapa-queda.jpg" width="720" alt="BREU no ar: queda em Laranjeiras"></a></p>

**O que mostra:** o site no ar, com o agente rodando ao vivo, numa queda simulada em Laranjeiras: o mapa da queda, as **Provas** (causa, Força da prova e fontes), o **Seu caso** (dossiê, prejuízos, pedido de ressarcimento e ação conjunta), o relatório e a página "Estou sem luz". **O que representa:** é o produto que o condomínio usa para transformar uma queda medida em prova e em pedido de ressarcimento.

<p align="center"><b><a href="demo/demo-com-legendas.md">▶ Ver a demo com legendas (10 telas)</a></b><br><sub>Prints em <a href="demo/prints"><code>demo/prints</code></a></sub></p>

<p align="center"><b><a href="https://youtu.be/DLdmcLX3wWo">▶ Assistir à demo em vídeo, com legendas (59 s)</a></b><br><sub>Gravada do deploy, com o agente ao vivo. O link abre o vídeo no YouTube, em outra página do navegador.</sub></p>

### 2. O protótipo físico do sensor (ilustração)

<p align="center"><a href="https://youtube.com/shorts/vG0LzRotAQw"><img src="https://img.youtube.com/vi/vG0LzRotAQw/hqdefault.jpg" width="360" alt="Vídeo do protótipo no YouTube"></a></p>

**O que mostra:** um Arduino na protoboard em que um botão derruba e religa a "rede" (LED de luz do prédio), um segundo LED faz o papel de um eletrodoméstico que queima na queda, e cada evento chega ao sistema. **O que representa:** é só uma ilustração física de como o sensor avisa a queda. Não é o hardware real do produto, que seria um ESP32 com bateria e medição de tensão ([detalhes](hardware/arduino/README.md#do-protótipo-ao-sensor-real)).

<p align="center"><b><a href="https://youtube.com/shorts/vG0LzRotAQw">▶ Assistir ao vídeo do protótipo no YouTube</a></b><br><sub>O link abre o vídeo no YouTube, em outra página do navegador (44 s). Como funciona: <a href="hardware/arduino/README.md"><code>hardware/arduino</code></a></sub></p>

---

## Sumário
0. [Demo](#demo)
1. [Time](#time)
2. [Teste em 3 passos (jurado)](#teste-em-3-passos-jurado)
3. [O usuário](#o-usuário-um-síndico-de-laranjeiras)
4. [O problema, com números](#o-problema-com-números)
5. [A solução](#a-solução)
6. [Como funciona](#como-funciona)
7. [Modelo de negócio](#modelo-de-negócio)
8. [Mercado](#mercado)
9. [Real vs. simulado](#real-vs-simulado)
10. [Status e próximos passos](#status-e-próximos-passos)
11. [Rodar local](#rodar-local)
12. [O que veio pronto](#o-que-veio-pronto)

---

## Time

**Time BREU** · Trilha 2 (Aberta)

| Pessoa | Papel |
|---|---|
| Evandro Ichiro | PO/PM, agente e integração, README |
| Samuel | Back-end, simulador, motor de causa e protótipo físico (Arduino) |
| Luiz | Front: mapa, Provas, Seu caso e "Estou sem luz"; deploy no Render |
| Plácido | Dados, backtest e números |

## Teste em 3 passos (jurado)

1. **Abra https://buildersday-energia.onrender.com/app.** Você vê o mapa de Laranjeiras com 63 sensores simulados em 7 trechos de rede.
2. **Clique em "Derrubar trafo-lrj-07".** Em cerca de 3 s, 18 pontos de 9 prédios ficam âmbar e o incidente abre como **falha de rede**. Se quiser, abra `/semluz` no celular e toque em "Estou sem luz".
3. **Veja o agente trabalhar ao vivo** (passo a passo, com a fonte de cada dado) e abra:
   - **Provas:** a causa provável, a "Força da prova" e o "Por quê";
   - **Seu caso:** o dossiê com a linha do tempo medida, os prejuízos (que o síndico preenche), o pedido de ressarcimento, os casos semelhantes reais (com link) e a ação conjunta com os 9 prédios.
   - **Como o seu caso pode evoluir** (no Seu caso; visão do produto, simulação): escolha um cenário (resposta rápida, resposta demorada ou negativa) e veja o agente acompanhar os prazos e levar o caso até a ANEEL, o Procon e, se o síndico decidir, o advogado parceiro. As respostas da distribuidora e dos órgãos são encenadas.
   - **Relatório pago (R$ 27,90, checkout simulado):** botão "Pedir relatório" no Seu caso. Para ver o resultado sem derrubar a rede nem passar pelo checkout, abra o [relatório de exemplo](https://buildersday-energia.onrender.com/relatorio/exemplo).

Se o mapa já mostrar uma queda em andamento, ela é de outro jurado: clique em **"Reiniciar"** e comece do passo 2. Para repetir, clique em **"Reiniciar"** também. É um disparo por vez, com limite por minuto, para proteger os créditos quando vários jurados testam juntos.

## O usuário: um síndico de Laranjeiras

Entrevistamos o síndico de um prédio residencial de Laranjeiras em 28/11. A transcrição anonimizada está em [`docs/entrevista-sindico.md`](docs/entrevista-sindico.md); o nome dele não aparece, por combinado.

**Como ele resolve hoje:**
- Falta luz "umas 3 vezes por mês", cerca de 36 vezes no ano, e a queda mais longa passou de 4 horas (00:49). A última, na sexta anterior, durou 2h30 (01:15).
- Quando cai, ele liga para a Light e para a empresa de portaria remota, e os moradores também ligam (01:34).
- O prejuízo dos moradores "não dá pra mensurar" (02:36).
- Nunca pediu ressarcimento à Light (02:58). O motivo, segundo ele, é a "burocracia" (03:44).
- Nunca falou com outros síndicos para agir junto (04:02).

**Quanto custa hoje:** ele não soube estimar o prejuízo, e o README não estima por ele. Depois da gravação, disse que o condomínio paga cerca de **R$5.000/mês de energia** e que R$100/mês pelo serviço não seria problema. Essa fala não foi gravada: o registro é do entrevistador e o valor é declarado, não conferido em fatura.

**Quanto custa um dano, com fonte:** nas decisões públicas que levantamos, o conserto de elevador de condomínio queimado por falha na rede custou de **R$3.240 a R$38.196** por caso (J05, J03, J02, J04 e J10 em [`dataset/jurisprudencia.csv`](dataset/jurisprudencia.csv)), com mediana de cerca de **R$12 mil**. Um dano típico desses equivale a cerca de 10 anos da assinatura de R$100/mês, e só foi ressarcida porque alguém provou na Justiça.

## O problema, com números

A falta de luz é crônica na Zona Sul do Rio. O prejuízo (bomba, elevador, portão, eletrodoméstico queimado, comida perdida) cai no condomínio e no morador e quase nunca é ressarcido: falta prova de quando caiu, quanto durou e quem mais foi atingido, e falta fôlego para reclamar sozinho.

| Número | Fonte |
|---|---|
| Apagão de mais de 45 h em Copacabana e Leme (jan/2026); multa judicial de R$200 mil por dia à Light | Cenário Energia, 06/01/2026 |
| Vendaval de 29/07/2026: 1,1 milhão de clientes sem luz e 346 árvores derrubadas; a ANEEL fiscalizou a Light | Agência Brasil e gov.br/aneel |
| Nesse dia, **0,0 mm de chuva** em todas as estações e **vento máximo de 60,4 km/h no Vidigal** | Alerta Rio, dados brutos em [`dataset/`](dataset/) |
| R$1,12 bilhão em compensações por falta de luz no Brasil em 2024 (27,3 milhões de compensações) | Cenário Energia, abr/2025, com dados da ANEEL |
| DEC de 10,24 h e FEC de 4,89 no Brasil em 2024 | Canal Solar, com dados da ANEEL |
| Multa de R$28,3 mi da ANEEL à Light por 39.930 interrupções acima de 24 h | Canal Solar |
| DEC da Light em 12 meses: 6,53 h, contra limite de 6,80 h | Cenário Energia, mai/2026 |

Detalhe e links em [`docs/01-problema.md`](docs/01-problema.md) e [`docs/10-mercado-e-estrategia.md`](docs/10-mercado-e-estrategia.md).

## A solução

**Quem paga é o condomínio, via administradora.** A concessionária não é cliente: ela é a destinatária da reclamação.

Três fontes de verdade:

| Fonte | O que dá |
|---|---|
| **Sensor do prédio** (um por condomínio, em comodato) | Hora exata da queda e da volta, com hash, num registro só de acréscimo |
| **Relato gratuito** ("Estou sem luz": um toque, GPS ou endereço digitado, nunca IP) | Abrangência em tempo real e a voz de quem não paga |
| **Dados públicos** (Alerta Rio, 1746, agenda de manutenção da Light, ANEEL) | Evidência da causa e o histórico do trecho |

O agente termina em quatro entregas para o síndico:
1. **Dossiê do prejuízo:** a parte medida pelos sensores, mais os danos que o síndico informa (o agente nunca estima valor).
2. **Casos semelhantes:** 15 decisões públicas reais, lidas na fonte, com link ([`dataset/jurisprudencia.md`](dataset/jurisprudencia.md)).
3. **Ação conjunta:** os prédios da mesma queda entram com um toque, e os registros viram um dossiê conjunto. É opcional: o pedido individual continua valendo.
4. **Escada de reclamação:** pedido de ressarcimento à distribuidora, depois ouvidoria, depois ANEEL e Procon, e por fim o advogado ou a associação parceira.

> **Não é aconselhamento jurídico.** O produto mede e organiza a prova e prepara os pedidos administrativos; quem decide e envia cada passo é o síndico.

**Visão, fora do build de hoje:** a frente de prevenção (mapa de risco, poda priorizada, alerta de desgaste, dimensionamento da bateria do prédio).

## Como funciona

```
sensor / Arduino / simulador ─POST /eventos─┐
"Estou sem luz" ────────────POST /relatos───┤
                                             ▼
                ingestão (SQLite) ──WebSocket /ws──▶ front (mapa, Provas, Seu caso)
                                             ▼
                agrupador: 500 m e 2 min → falha de rede (vários prédios) ou local (um prédio)
                                             ▼
        agente (LLM) ⇄ ferramentas: agenda da Light, sensores, Alerta Rio, 1746, prédios, relatos
                     ⇄ motor de causa (calcular_probabilidades)
                                             ▼
        protocolo na concessionária (mock) + pedido à Comlurb (mock, se a causa for árvore)
                                             ▼
        dossiê · casos semelhantes · ação conjunta · escada de reclamação
```

**Sensor.** O contrato `POST /eventos` (`heartbeat`, `last_gasp`, `energia_voltou`, com `trecho_id`, tensão e horário em -03:00) é o mesmo para o simulador, o notebook-sensor e o **protótipo físico com Arduino** em [`hardware/arduino`](hardware/arduino). O protótipo tem um botão que liga e desliga a "rede", um LED de eletrodoméstico que "queima" na primeira queda e uma ponte serial que manda o evento para a API. Trocar o simulador por um sensor real não muda nada no back nem no front.

**Back** ([`backend/`](backend/)). Python, FastAPI, SQLite e WebSocket num serviço só, que também serve o front. Detalhe das rotas em [`backend/README.md`](backend/README.md).

**Motor de causa: o LLM não chuta a causa.** São três camadas, sem treino de modelo:
1. **Regras duras** (R1 a R5): sinal perdido, manutenção programada, um prédio só, ponto único e relato isolado.
2. **Naive Bayes** com 8 sinais binários (vento, chuva, pico de tensão, simultaneidade, calor, chamado 1746, instabilidade prévia, tensão baixa) e um prior por trecho. Fonte que falhou vira "sem dado", nunca 0.
3. **Contagens Dirichlet:** cada causa confirmada soma no trecho, e a próxima estimativa já começa mais perto do certo.

O caso de teste da metodologia (árvore com 97,6% de posterior) passa nos testes automáticos em `backend/tests`. Na tela não aparece porcentagem: aparece a **"Força da prova"** (Forte, Média ou Fraca), contada pelas provas presentes. Fórmulas em [`docs/05b-metodologia-motor-de-causa.md`](docs/05b-metodologia-motor-de-causa.md).

**Agente.** Claude Sonnet 5.5 com tool use, chamado pelo back **a cada queda de rede**. Ele decide quais fontes consultar e em que ordem, monta os sinais copiando valor e fonte das ferramentas, chama o motor e escreve as evidências e a mensagem para quem relatou. A ocorrência é montada pelo back a partir do resultado do motor, então o LLM não consegue inventar número. Se o LLM falhar, a tela diz "agente indisponível, tente de novo"; nunca mostra resposta gravada como se fosse ao vivo. Queda de um prédio só não gasta LLM: a regra dura decide e o aviso vai ao zelador.

**Onde o humano decide:** o síndico preenche os danos, decide entrar (ou não) na ação conjunta e envia cada degrau da escada; o síndico ou a concessionária confirmam a causa; o advogado ou a associação parceira decidem o judicial.

**Como a IA foi usada para construir:** cada pessoa do time trabalhou com o Claude Code a partir da especificação em [`docs/`](docs/) e das regras do [`CLAUDE.md`](CLAUDE.md), com commits pequenos e PRs ao longo do dia. O system prompt do agente ([`backend/app/prompt_agente.md`](backend/app/prompt_agente.md)) foi escrito no dia.

## Modelo de negócio

Assinatura mensal do condomínio, com o **sensor em comodato** incluído (decidido em 28/11; detalhe em [`docs/10-mercado-e-estrategia.md`](docs/10-mercado-e-estrategia.md)):

| Componente | Regra |
|---|---|
| Base pelo consumo da área comum (média de 12 meses da fatura) | até 6.000 kWh/mês: **R$100** · 6.000 a 12.000: **R$130** · acima de 12.000: **R$160** |
| Internet de reserva | **+R$20/mês** se a internet do prédio cai junto com a luz (sensor com 4G e chip M2M) |
| Sensores extras | **+R$30/mês por sensor**, em condomínio com mais de uma entrada de energia |
| Piso e teto | **R$100** a **R$300/mês**; acima disso, proposta sob consulta |
| Relatório avulso | **R$27,90** por relatório da queda (pagamento único) |
| Taxa de sucesso | **Não cobramos.** Nenhuma parte do ressarcimento fica com o BREU |

A conta de luz do condomínio cobre só a área comum (elevador, bomba, portão, iluminação, portaria), por isso o kWh mede o que está em risco numa queda. No prédio entrevistado, a assinatura seria de R$100, cerca de 2% da conta de luz declarada pelo síndico.

**Custo de atender um prédio (estimativa do time, a conferir com cotação):** o sensor custa cerca de **R$250** de custo inicial (peças e plano 4G entre R$100 e R$150, mais bateria e caixa). Por mês, de R$15 a R$25, contando o sensor amortizado em 24 meses, o chip quando precisa e o agente rodando nas quedas. Instalação e suporte ainda não estão nessa conta.

**Canais:**
- **Administradoras de condomínio** (canal principal): um acordo abre a carteira inteira. Ainda não há conversa nem parceria.
- **Venda direta** a síndicos profissionais, depois do piloto.
- **Seguradoras (roadmap, sem conversa e sem número):** canal de venda junto do seguro condominial. O dossiê também serve à seguradora que paga o sinistro e cobra da distribuidora pelo direito de regresso.
- **Hipótese ainda sem conversa:** empresas de portaria remota.
- **Piloto grátis de 3 meses** para o primeiro prédio de cada administradora.
- **Advogados e associações de consumidores:** são parceiros, não clientes. Recebem o caso com o dossiê quando a via administrativa não resolve; a remuneração segue as regras da OAB e fica para depois do evento.

Vender para a Light está fora. Outras concessionárias, com menos controle regulatório, são roadmap.

## Mercado

**Estimativas** sobre dados com fonte, Cenário 1 (só condomínios). Contas e fontes em [`docs/10-mercado-e-estrategia.md`](docs/10-mercado-e-estrategia.md).

| Camada | Valor/ano | Recorte |
|---|---|---|
| TAM | **R$393 mi** | 327.248 condomínios no Brasil (Censo Condominial 2026) × R$1.200 |
| SAM | **R$41 mi** | Cidade do Rio, área da Light |
| SOM (24 meses) | **R$480 mil** | Zona Sul, começando por Laranjeiras: ~400 prédios (adoção de 5%) |

A conta usa R$1.200/ano por condomínio, que é o **ticket mínimo** (piso de R$100): o mercado fica conservador.

## Real vs. simulado

| | O que é |
|---|---|
| **Real e público** | Vento de 60,4 km/h no Vidigal e 0,0 mm de chuva em 29/07/2026 (Alerta Rio); chamados de árvore do 1746; agenda pública de manutenção da Light; atributos dos conjuntos da ANEEL; 15 decisões judiciais lidas na fonte, com link; mapa OpenStreetMap; a entrevista com o síndico |
| **Simulado (e rotulado na tela)** | Os 63 pontos e 7 trechos, a queda, o chamado 1746 a ~300 m do trafo-lrj-07, o cadastro dos prédios (equipamento médico, autonomia da bateria), o histórico de confirmações do trecho, o protocolo e as APIs da concessionária e da Comlurb, os nomes dos prédios e as adesões dos outros síndicos, os prejuízos de exemplo |
| **Ao vivo** | O agente (LLM e motor de causa) a cada queda de rede; nada é resposta gravada |
| **Protótipo físico** | Arduino Uno com botão, LEDs e ponte serial para a mesma API (não é o sensor de produção) |
| **Visão (não construído)** | Prevenção, sensor de produção (ESP32 com bateria), LoRa e 4G reais, integração real com concessionária e Comlurb, envio real dos pedidos, rede de advogados parceiros |

**Como a queda simulada usa dados reais:** as ferramentas do agente encaixam a queda no instante de referência do vendaval de 29/07/2026, logo depois do pico de vento, e leem o snapshot real do Alerta Rio, do 1746 e da agenda da Light. Toda resposta diz de onde veio.

## Status e próximos passos

**Feito no dia:**
- [x] Ingestão e simulador (63 pontos, seed `20260729`), agrupador rede × local e WebSocket.
- [x] Motor de causa com testes, incluindo o caso do vendaval.
- [x] Agente com tool use e as ferramentas lendo os dados reais.
- [x] Mocks da concessionária e da Comlurb; dossiê, casos semelhantes e ação conjunta.
- [x] Levantamento de danos por apartamento.
- [x] Front: mapa, Provas, Seu caso, "Estou sem luz" e versão mobile em `/m`.
- [x] Protótipo físico com Arduino.
- [x] Backtest do vendaval de 29/07/2026, só com dados públicos reais: o motor aponta árvore com 44,1% (abaixo do limiar de 50%, decide investigar); com a simultaneidade entre trechos que o sensor mede (simulada, porque não havia sensor), vai a 65,3% e aciona. Em 331 dias de controle em 2026, nenhum acionamento só com dados públicos. Um caso só não é métrica de acerto; detalhes e limites em [`docs/14-backtest.md`](docs/14-backtest.md).

**Próximos passos:**
- Backtest completo com as interrupções da ANEEL como gabarito (top-1, Brier, treino 2024–2025 e teste 2026), incluindo Copacabana em jan/2026 e Laranjeiras em out/2025, que não rodaram por falta de gabarito e de clima de 2025.
- Calibrar os limiares e as verossimilhanças do motor (hoje são estimativa inicial, versão `v0`).
- Conferir com cotação o custo do sensor de produção.
- Testar as faixas de preço com a carteira de uma administradora.

## Rodar local

O deploy é a entrega; rodar local é para quem quer ver o código.

```bash
cd backend
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp ../.env.example ../.env    # coloque a ANTHROPIC_API_KEY (o .env nunca vai para o git)
.venv/bin/uvicorn app.main:app --port 8000
```

Abra http://localhost:8000/app. Da raiz do repositório, o comando do deploy é `uvicorn backend.main:app`. Testes (motor e fumaça da API): `cd backend && .venv/bin/pip install -r requirements-dev.txt && .venv/bin/python -m pytest -q tests`. Arduino: [`hardware/arduino/README.md`](hardware/arduino/README.md).

## O que veio pronto

O repositório foi criado em 28/11/2026, depois das 10h. O que segue foi escrito **antes** do evento e é especificação ou dado bruto, não código:

- `docs/`: especificação, pesquisa e telas descritas em texto (problema, solução, escopo, arquitetura e contratos, motor de causa, front, dados, plano do dia, mercado, pitch). O `docs/06-prompt-do-agente.md` serviu só de ideia: o system prompt do agente foi escrito no dia.
- `CLAUDE.md`: regras de trabalho do time e exemplos de contrato.
- `dataset/`: dados públicos brutos (ANEEL, Alerta Rio, Light, 1746 via data.rio, limites de bairros), sem tratamento. A procedência está em [`dataset/README.md`](dataset/README.md). A amostra de jurisprudência (`dataset/jurisprudencia.csv`) foi levantada à mão no dia 28/11, nas fontes públicas linkadas.

Nenhum código, prompt, dado tratado ou protótipo feito antes do evento está neste repositório.

---

Para quem chega agora (pessoas e agentes): comece por [`docs/readmefirst.md`](docs/readmefirst.md) e [`docs/13-pivo-prova-e-acao-conjunta.md`](docs/13-pivo-prova-e-acao-conjunta.md); o [`CLAUDE.md`](CLAUDE.md) traz as regras do repositório.
