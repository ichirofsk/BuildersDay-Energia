# readmefirst.md — leia isto antes de tudo

**Para quem é:** os quatro do time e o Claude Code de cada um. Este arquivo explica o projeto, as regras do evento, o que entregamos, quem faz o quê, a ordem de leitura dos outros `.md` e o que já está decidido. Revisão final feita na madrugada de 28/11/2026, a partir de todos os docs do projeto.

**Claude, antes de escrever qualquer linha:** leia este arquivo inteiro, depois o `CLAUDE.md`, depois o `13-pivo-prova-e-acao-conjunta.md`, depois só os `.md` da sua parte (seção 5). Não reabra as decisões da seção 7. Não sugira funcionalidade nova.

> **PIVÔ (28/11, 11h50), já incorporado neste arquivo e em todos os `.md`:** o cliente é o condomínio e a administradora. A detecção, a causa e o relatório são a **camada de prova**, e o agente termina em **dossiê do prejuízo, casos semelhantes, ação conjunta entre prédios e escada de reclamação** (administrativo primeiro, depois advogado ou associação parceira). O centro de operações da concessionária saiu do build; a concessionária é **destinatária** da reclamação. O resumo do pivô está em `13-pivo-prova-e-acao-conjunta.md`, que prevalece onde ainda houver conflito.

## 0. Para o agente que abre este repositório

Esta pasta é copiada para `docs/` no repositório para que o Claude Code de cada pessoa do time a leia. Se você é um desses agentes:

1. **Ordem de leitura:** `docs/readmefirst.md` (este) → `CLAUDE.md` na raiz (o Claude Code carrega sozinho) → `docs/13-pivo-prova-e-acao-conjunta.md` → `docs/passo-a-passo.md` → `docs/boaspraticas.md` → `docs/00-escopo-completo.md` → só os `.md` da sua parte, pela tabela da seção 5. Não leia tudo de uma vez: os arquivos longos (`05b`, `06`, `07`) são consulta.
2. **O que é especificação e o que é código:** tudo em `docs/` é **especificação escrita antes do evento**. Nada aqui é código para copiar. O código do projeto é só o que está em `/backend`, `/front`, `/sensor`, `/contracts` e `/data`, escrito a partir das 10h de 28/11/2026. Os blocos JSON destes `.md` são **exemplos de contrato**; depois do commit 1, a fonte da verdade é `/contracts`, e ela ganha de qualquer `.md`.
3. **Não cole código do protótipo.** O protótipo visual (HTML) existe fora do repositório e não entra nele. Reproduza as telas a partir de `docs/07-front-prototipo.md`, escrevendo o código no evento.
4. **Precedência:** a seção 2 (regras do evento) → `13` (pivô) → a seção 7 deste arquivo (decisões fechadas) → `CLAUDE.md` → o `.md` da parte → `/contracts` para nomes de campo. Os docs originais (PRD, Documentação, Roteiro) não estão no repositório e têm trechos desatualizados.
5. **Pendências:** o que ainda está em aberto está na seção 9, com o valor padrão em vigor. Use o padrão e não invente outro.
6. **Mude a especificação, não só o código.** Se uma decisão mudar no evento, atualize o `.md` correspondente em `docs/` no mesmo PR (ver `boaspraticas.md`).
7. Sempre: rotular o que é simulado, nunca usar IP para localização, nunca citar o INMET, nunca commitar `.env` ou chave, responder em português.

## 1. O projeto em 30 segundos

- **Problema:** a falta de luz é crônica na Zona Sul do Rio. O prejuízo (bomba, elevador, portão, eletrodoméstico queimado, comida perdida, gerador alugado) cai no condomínio e no morador, e quase nunca é ressarcido, porque falta prova e falta fôlego para reclamar sozinho.
- **Produto:** BREU (nome decidido pelo time em 28/11): **a prova da falta de luz, para o condomínio**. Um registro independente, medido por sensores do bairro, que vira dossiê do prejuízo e ação conjunta entre os prédios atingidos.
- **Como:** um **sensor âncora por trecho de rede**, a confirmação do síndico e o botão **"Estou sem luz"** alimentam um **agente de IA** que detecta a queda, estima a causa com o motor estatístico, avisa a concessionária (o protocolo vira prova), monta o **dossiê do prejuízo** de cada prédio, aponta **casos semelhantes** reais, propõe a **ação conjunta** aos prédios do mesmo trecho e prepara cada degrau da **escada de reclamação**. Quem decide agir é o síndico.
- **Recorte:** Laranjeiras, rede aérea. Usuário real: o tio do Ichiro, síndico de um prédio lá.
- **Quem paga:** o condomínio, via administradora (assinatura de R$100 a R$300/mês, pela faixa de consumo da área comum e pela estrutura de internet do prédio). A concessionária não é cliente.
- **Fecho:** "Um prédio sozinho não consegue provar nada. Nove prédios com a mesma prova medida conseguem."

## 2. Regras oficiais do evento (prevalecem sobre qualquer outro .md)

Fonte: README oficial do Builders Day (github.com/jucmaluco/builders-day-rio), lido em 28/11/2026. Onde um `.md` desta pasta disser outra coisa (16h30, vídeo de 60–90 s, Trilha 3, "modo demo sem Wi-Fi", "a banca roda do GitHub sem chave"), **vale esta seção**.

- **Trilha 2 (Aberta)**, com a mesma régua e o mesmo pódio da Trilha 1. Sábado, 28/11/2026, Rio, das 9h às 21h. Prêmios de R$25 mil.
- **Repositório criado e primeiro commit depois das 10h de 28/11.** Nenhum repositório anterior com código.
- **O que veio pronto fica de fora:** código, prompts, dados tratados e protótipos feitos antes do evento não podem ser usados. Ideia, pesquisa, especificação e telas no papel podem vir prontas, e o README lista tudo o que não foi escrito no dia, na seção **"O que veio pronto"**. Na prática:
  - os `.md` de `docs/` são especificação e entram em "O que veio pronto";
  - o `06-prompt-do-agente.md` é **só referência de ideias**: o system prompt é **reescrito no repositório durante o dia**, com commits;
  - o HTML do protótipo e os tiles recoloridos **não entram no repositório**; o mapa usa os tiles do OpenStreetMap direto, com atribuição;
  - os exemplos de contrato e o `CLAUDE.md` são declarados em "O que veio pronto";
  - dado bruto pode (os arquivos de `Legacy/dataset/`, que ficam fora do git); todo recorte ou snapshot em `/data` é feito no dia, com commit.
- **Deploy público obrigatório.** Back e front no ar (Render, Railway ou similar), com a chave do LLM no servidor. Alguém de fora tem de conseguir testar o fluxo principal sozinho. **Só localhost desclassifica.** O "rodar sem Wi-Fi" deixa de ser o plano principal e vira, no máximo, reserva do palco.
- **Nada de resultado fixo apresentado como ao vivo** (desclassifica). O agente roda de verdade a cada queda. A simulação de sensores e da concessionária é permitida, sempre rotulada.
- **Agente no centro:** tarefa real, ferramentas, decide os passos. **Usuário com nome:** quem é, como resolve hoje e quanto custa (base do critério Impacto). O síndico só aparece com nome se autorizar.
- **Dados:** públicos, sintéticos ou próprios; nada de dado pessoal de terceiros sem autorização; nada de scraping.
- **Entrega até 17h30** pelo formulário, com o link do repositório público e o link do deploy. Entregas progressivas valem e conta a última: **entregar cedo** (primeira entrega depois do checkpoint das 14h) e atualizar.
- **Vídeo opcional, até 60 s.** Finalistas (5) apresentam às **18h30**, **6 minutos cravados** e perguntas.
- **Pesos:** Impacto 30, Fluxo agêntico 20, Produto 15, Engenharia 15, Ideia 10, Apresentação 10. Empate: Impacto.
- **README obrigatório:** nome do time, integrantes, trilha, problema, resumo, arquitetura (agentes, onde o humano decide, **como a IA foi usada para construir**), o que veio pronto, link do deploy **com um passo a passo para o jurado testar** e vídeo opcional. Estrutura em `12-readme-do-repo-e-video.md`.

## 3. Escopo da entrega

- **Nunca cortar:** queda simulada → agente → relatório → **dossiê do prejuízo** → **ação conjunta**, a página "Estou sem luz", o deploy público e o README.
- **Dentro (P0):** simulador, notebook-sensor, agrupador, agente com motor de causa, relatório, aviso à concessionária (`POST /ocorrencias`, mock rotulado; o protocolo entra na prova), mapa ao vivo, **tela Dossiê**, **tela Ação conjunta**, **escada de reclamação** no relatório, **casos semelhantes** (amostra real coletada à mão ou placeholder "exemplo"), "Estou sem luz", **deploy público** com o agente rodando de verdade.
- **Fora do build desde o pivô:** o centro de operações da concessionária (fila, SLA visual, despacho, KPIs, mapa de calor). Se já houver, fica no máximo uma lista simples de ocorrências recebidas, rotulada "simulação".
- **Prevenção fica fora do build** (mapa de risco, poda, desgaste, modelador de bateria): só no README e nos slides.
- **O produto completo aparece inteiro.** O build é o núcleo; o resto é **mostrado** (protótipo, README, vídeo, slide) ou **documentado** (roadmap). O mapa linha a linha está em `00-escopo-completo.md`. Frase do pitch: "O que vocês viram funcionando é o núcleo. Aqui está o produto completo."
- Marcos: commit 1 às 10h (contratos), contratos congelados às 11h, checkpoints às **12h30** e **14h** (corte de escopo), **code freeze às 16h30**, entrega pelo formulário **até 17h30** (primeira entrega depois das 14h), pitch dos finalistas às 18h30.
- Detalhe: `03-prd-escopo.md` e `09-implementacao-e-plano-do-dia.md`.

## 4. Papéis

| Pessoa | Papel | É dono de |
|---|---|---|
| **Ichiro** (Evandro) | PO/PM, agente e integração | Prompt e orquestração do agente, `/contracts` (commit 1), merges dos checkpoints, README, vídeo, decisões de corte |
| **Plácido** | Dados, backtest e números | `/data`, snapshot do vendaval, **amostra de casos semelhantes** (decisões públicas reais, coletadas à mão), backtest (com o Samuel), números com fonte do README, slide de negócio |
| **Samuel** | Back e motor | FastAPI, simulador, ingestão, agrupador, **motor de causa**, ferramentas do agente, mock da concessionária como destinatária e da Comlurb, rotas do pivô (dossiê, ação conjunta, casos semelhantes), **deploy** (Render ou Railway) |
| **Luiz** | Front | Mapa, relatório (com a escada de reclamação), **Dossiê**, **Ação conjunta**, "Estou sem luz", o celular simulado do síndico e a página do notebook-sensor |

Se alguém travar mais de 20 minutos, avisa o Ichiro, que decide entre ajudar, simplificar ou cortar.

## 5. Ordem de leitura e como cada Claude usa cada `.md`

| # | Arquivo | O que é | Quem lê | Como usar |
|---|---|---|---|---|
| 0 | `readmefirst.md` | Este arquivo | Todos | Primeiro, sempre |
| 0 | `CLAUDE.md` | Regras do repositório, contratos, combinados | Todos | Vai na **raiz** do repo; é o que o Claude Code carrega sozinho |
| 0 | `00-escopo-completo.md` | Mapa do produto completo: cada funcionalidade, se está Construída, Mostrada ou Documentada, e onde a banca vê | Todos | Antes de escrever README, slide ou fala; garante que o produto aparece inteiro |
| 0 | `13-pivo-prova-e-acao-conjunta.md` | **O pivô:** cliente condomínio, dossiê, casos semelhantes, ação conjunta, escada de reclamação, o que saiu do build | Todos | Logo depois deste arquivo; prevalece sobre os outros |
| 0 | `passo-a-passo.md` | O que cada pessoa faz a partir das 11h30, com os arquivos para o seu Claude e os checkpoints | Todos | Antes de começar o build |
| 0 | `deploynoar.md` | Deploy no Render agora (12h35): passo a passo para o Claude que implementa e quem faz o quê até as 14h | Todos; o Claude do deploy executa a seção 2 | Antes de qualquer outra coisa, até o link estar no ar |
| 0 | `boaspraticas.md` | Versionamento, integração, checklists | Todos | Antes do primeiro commit e antes de cada merge |
| 1 | `01-problema.md` | Dor, números com fonte, o que não dizer | Ichiro, Plácido | README, textos e pitch |
| 2 | `02-solucao.md` | Produto, fontes, frentes, regra de árvores | Todos | Entender o porquê de cada peça |
| 3 | `03-prd-escopo.md` | Escopo congelado, P0/P1, cortes, divergências do PRD antigo | Todos | Antes de propor qualquer coisa |
| 4 | `04-arquitetura-e-contratos.md` | Stack do MVP e de produção, fluxo, donos, contratos v1/v1.1, lacunas, env | Samuel, Luiz, Ichiro | Fonte de toda rota, evento e mensagem; vira `/contracts` |
| 5 | `05-motor-de-causa.md` | Resumo implementável do motor, com caso de teste | Samuel, Ichiro | Implementar e testar o motor |
| 5b | `05b-metodologia-motor-de-causa.md` | Metodologia completa, fórmulas, calibração | Samuel, Plácido | Referência; é o "Ver metodologia" do front e do README |
| 6 | `06-prompt-do-agente.md` | Ideias para o system prompt, organizado pela missão do caso em 6 passos; 21 ferramentas, saída ("seu caso"), 2 exemplos (com caso e sem caso) | Ichiro, Samuel | **Só referência de ideias.** O system prompt é reescrito no repositório durante o dia, com commits; não colar este texto |
| 6w | `prompt-do-agente-wpp.md` | Ideias para o agente do WhatsApp: confirma a queda com o síndico ou a portaria, separa rua de prédio, segurança primeiro, link "Estou sem luz", danos para o dossiê; templates, estados e 3 exemplos | Ichiro, Samuel, Luiz (celular simulado) | **Só referência de ideias**; simulado no MVP |
| 7 | `07-front-prototipo.md` | Spec do front: mapa, relatório, Dossiê, Ação conjunta, "Estou sem luz", textos literais, tokens, estados, coordenadas | Luiz | Reproduzir exatamente; nunca colar o HTML do protótipo visual |
| 8 | `../dataset/dataset.md` | O que é cada base real (ANEEL, Alerta Rio, Light, 1746, data.rio), colunas, uso por peça, o que falta, achado de 29/07, como organizar `Legacy/dataset/` | Plácido, Samuel; todos para números | Antes de montar `/data`, o backtest ou citar um número |
| 8 | `08-dados-e-dataset.md` | Inventário dos dados, achados, snapshot, backtest | Plácido, Samuel | Montar `/data` e as ferramentas de contexto |
| 9 | `09-implementacao-e-plano-do-dia.md` | Hora a hora, marcos, cortes, roteiro do cenário | Todos | Ritmo do dia |
| 10 | `10-mercado-e-estrategia.md` | TAM/SAM/SOM em 2 cenários, premissas, canais | Plácido, Ichiro | Slide de negócio, README, banca |
| 11 | `11-pitch-e-banca.md` | Roteiro do pitch de 6 min, correções do deck, perguntas da banca | Todos (depois das 16h) | Só depois do code freeze |
| 12 | `12-readme-do-repo-e-video.md` | Estrutura do README, roteiro do vídeo, checklist | Ichiro, Luiz, Plácido | Das 14h às 17h |

Regra de precedência quando dois arquivos divergirem: **seção 7 deste arquivo** → `CLAUDE.md` → o `.md` específico da parte → docs originais (PRD, Documentação, Roteiro). O `07-front-prototipo.md` ganha do protótipo visual.

**No repositório:** esta pasta está em `/docs`, e o `CLAUDE.md` na raiz. Os tiles recoloridos do protótipo **não entram** (regra do evento): o mapa usa os tiles do OpenStreetMap direto, com atribuição. Os links do claude.ai citados aqui são privados do time: não usar no README nem na tela.

## 6. O que é real e o que é simulado

| Real (dado público) | Simulado no evento | Visão (não construído) |
|---|---|---|
| Alerta Rio de 29/07/2026: **0,0 mm de chuva** e **vento de 60,4 km/h no Vidigal** | Os 63 pontos, os 7 trechos e a queda de trafo-lrj-07 + trafo-lrj-08 (18 pontos, 9 prédios) | Prevenção: mapa de risco, poda priorizada, alerta de desgaste, modelador de bateria |
| ANEEL (atributos dos conjuntos da Light, indicadores; interrupções e limites ainda não baixados), 1746 (13.358 chamados de poda e árvore), agenda da Light, OpenStreetMap | O chamado 1746 a 300 m (a conferir no arquivo real), o histórico de 3 confirmações, o protocolo da concessionária, os nomes dos 9 prédios e os danos de exemplo no dossiê | Sensor físico (ESP32), LoRa/4G, MQTT |
| Casos semelhantes: só decisões públicas reais, coletadas à mão com número e link (se não houver, a tela diz "exemplo") | A mensagem ao síndico e a adesão dos outros 8 síndicos à ação conjunta | Envio real dos pedidos administrativos; rede de advogados e associações parceiras |
| Notícias: vendaval de 29/07 (1,1 mi de clientes, 346 árvores), Copacabana jan/2026 (45 h+) | API da concessionária (só como destinatária) e da Comlurb (mocks rotulados "simulação") | Integração real com distribuidora, seguradora, Prefeitura; venda a outras concessionárias (roadmap) |
| Notebook do palco medindo o carregador de verdade | Nada do agente é gravado: ele roda ao vivo no deploy | Compensação automática na fatura |

**Conferido nos arquivos brutos em 28/11, 11h30:** em 29/07/2026 o vento máximo no Vidigal foi **60,4 km/h às 16h45** (direção 218°; o segundo pico foi 57,5 km/h às 23h15), e a chuva somou **0,0 mm** no Vidigal, no Jardim Botânico e na estação Laranjeiras (287 leituras de 5 min, 5 sem dado). O anemômetro do Jardim Botânico ficou **sem dado (ND) o dia inteiro**. Os números da especificação estão certos. Ainda faltam os arquivos da ANEEL (interrupções e limites de DEC/FEC); o que depende deles segue "a conferir". Status em `Legacy/dataset/README.md` (no repositório, `dataset/README.md`).

O INMET **ficou fora do ar** e não é citado em lugar nenhum. Números de cenário são ditos como simulados; estimativas, como estimativas.

## 7. Decisões fechadas (não reabrir)

1. Escopo congelado com duas frentes, prevenção e remediação. A prevenção fica fora do build e entra só no README e nos slides.
2. Sensores âncora, um por trecho de rede.
3. Link "Estou sem luz": um toque, GPS do navegador (ou endereço; nunca IP), um relato por aparelho por ocorrência. O morador nunca informa a volta.
4. Notebook como sensor via `getBattery()`, com plano B pelo botão "Derrubar trafo-lrj-07". **Não haverá sensor real no evento.**
5. Motor de causa em 3 camadas: regras duras R1–R5, Naive Bayes com priors por trecho e Laplace, contagens Dirichlet. **O LLM orquestra; não calcula probabilidade.**
6. No front, "Força da prova" (Forte, Média ou Fraca, pela contagem de 4 provas) e os motivos, sem % nem fórmulas; a confiança do motor fica no back e na metodologia (atualizado em 28/11, 12h35).
7. Confirmação da causa em 3 níveis: provável, confirmada no local, confirmada pela concessionária. A confirmação também fortalece o dossiê.
8. Árvore: desobstrução e poda primeiro; remoção só com avaliação técnica. Nenhuma tela diz "remoção de árvore" como ação.
9. Posicionamento: "registro independente da qualidade da energia", agnóstico de concessionária, a serviço do condomínio. O produto organiza a prova e prepara pedidos administrativos que o síndico envia; **nunca dá parecer jurídico nem capta cliente** (regras da OAB). O judicial é do advogado ou associação parceira.
10. Quem paga: o condomínio, via administradoras (a Masset é uma apresentação possível, não uma parceria). Também comodato, piloto grátis, seguradoras como canal e parcerias com advogados e associações (modelo depois do evento, dentro das regras da OAB). **Vender para a Light está fora**; outras concessionárias são roadmap, não moat. Sem "fase 1/fase 2" no pitch.
10b. **Pivô (28/11, 11h50):** saída do agente em dossiê, casos semelhantes, ação conjunta e escada de reclamação; centro de operações fora do build (`13`).
11. O pitch (6 min cravados) só acontece entre os 5 finalistas, às 18h30, e é preparado depois do code freeze. Deploy e README são críticos; o vídeo é opcional (até 60 s).
12. Dataset real: em 29/07/2026 não choveu e o vento chegou a 60,4 km/h no Vidigal (Alerta Rio). Não citar o INMET.
13. **Stack:** Python + FastAPI, React + Leaflet, SQLite, WebSocket, deploy público (Render ou Railway), e LLM **Claude Sonnet 5.5 (`claude-sonnet-5-5`)** com tool use.
14. Nenhum `.md` contém código de implementação.
15. A queda da demo derruba trafo-lrj-07 e trafo-lrj-08; tiles do OpenStreetMap direto, com atribuição; sem camada nem chip de risco.

## 8. Por que o MVP já é compatível com o sensor real

O sensor do modelo de negócio (ESP32 com ZMPT101B ou PZEM-004T, R$100 a R$150 por sensor, em comodato) fala o mesmo contrato `POST /eventos` que o simulador e o notebook-sensor usam hoje: `trecho_id`, `heartbeat`, `last_gasp`, `energia_voltou` e `tensao_v`. Trocar o simulador pelo hardware não muda o back, o agente nem o front; muda só quem envia o evento e o `canal`. Em produção, entram LoRaWAN ou NB-IoT/4G para o `last_gasp` (o Wi-Fi cai junto com a luz), um broker MQTT com ponte para o mesmo schema, banco de séries temporais para a tensão, gestão de dispositivos com OTA e um token por sensor. Detalhe em `04-arquitetura-e-contratos.md`, seções 8 e 9.

## 9. Decisões da revisão final e pontos que ainda dependem do evento

| # | Ponto | Padrão em vigor | Status |
|---|---|---|---|
| 1 | Nome do produto | BREU | **Decidido pelo time em 28/11** |
| 2 | Ticket | Por faixa de consumo da área comum (média de 12 meses da fatura): R$100 até 6.000 kWh, R$130 até 12.000, R$160 acima; +R$20 se a internet cai junto com a luz (4G); +R$30 por sensor extra; piso R$100, teto R$300, acima disso sob consulta. Substitui a regra por R$/m² (detalhe em `10` §Premissas) | **Fechado (Ichiro, 28/11, tarde)** |
| 3 | Sensor: venda ou comodato | Comodato incluído na assinatura | **Fechado (Ichiro, 28/11)** |
| 4 | Relatos que contam como incidente | 3 em até 500 m e 10 min, ou 1 que bata com sensor ou clima | **Fechado (Ichiro, 28/11)** |
| 5 | Causa abaixo de 50% | `confianca: null`, as 2 causas mais prováveis em `hipoteses_alternativas`; o painel mostra "—" | **Fechado (Ichiro, 28/11)** |
| 6 | Prazo até escalar | Reiterar à concessionária em 30 min; ANEEL e Procon em 2 h; em crise (mais de 20% dos trechos fora ou alerta de temporal do Alerta Rio), até +2 h | **Fechado (Ichiro, 28/11)** |
| 7 | Foto do morador | `foto_morador` com auditoria: localização e hora a até 300 m e 1 h do incidente, câmera na hora, uma por aparelho, hash no registro; w = 0,5; "confirmada no local" com 2 fotos convergentes ou 1 que bate com os sensores (`05b` §9) | **Fechado (Ichiro, 28/11)** |
| 8 | Lacunas do contrato | v1.1 + proposta de `04` §6, com versão e changelog (`boaspraticas.md` §4.1) | **Fechado (Ichiro, 28/11)**; Samuel valida os detalhes às 11h |
| 9 | Seed e `canal` | 20260729; `simulador`, `notebook`, `lora`, `4g` | **Fechado (Ichiro, 28/11)** |
| 10 | Relatos no cenário | 11 | **Fechado (Ichiro, 28/11)** |
| 11 | Entrevista do síndico | O Ichiro faz a entrevista. Os cartões do slide ficam com "preencher após entrevista"; nada inventado | Aguardando a entrevista |
| 12 | Barras do relatório | Superado em 28/11, 12h35: anel, barras e "teto" saíram da tela; entra "Força da prova" (Forte, Média, Fraca), e a % fica no back (`07` nota 16) | **Fechado** |
| — | Conjunto ANEEL de Laranjeiras | 15078 Samaritano ou 15022 Humaitá | Plácido confere no evento |
| — | Chamado 1746 real perto do trecho em 29/07 | Rotulado "simulado" até conferir | Plácido confere no evento |
| — | Limiares, θ, k, γ, β, τ | Estimativa inicial (`05b`) | Calibrar no backtest |
| — | Casos semelhantes | 13 decisões públicas reais, lidas na fonte, em `dataset/jurisprudencia.csv` (limites em `jurisprudencia.md`); recorte para `/data` no dia | **Pronto (28/11, 12h)**; no repo pelo PR #1 |
| — | Contrato v1.3 (dossiê, ação conjunta, casos) e v1.2 (`canal: sindico`) | Proposta em `13` §5 e `04` §6 | Samuel valida |
| — | Prazos da escada administrativa (REN ANEEL 1.000/2021) | Resumo do IDEC e da AGR-GO em `dataset/jurisprudencia.md`; texto oficial não conferido. Na tela, citar a fonte do resumo | Conferir o artigo se der tempo |
| — | 30 ou 40 unidades por prédio (KPI de DEC) | — | Plácido decide |
| — | Critérios e tempo da banca | Fechado pelo README oficial: pesos na seção 2, pitch de 6 min | **Fechado** |

## 10. Docs de origem (privados do time; a pasta Legacy já consolida tudo)

**Estrutura da pasta Legacy:** `Legacy/docs/` tem esta especificação inteira (vira `/docs` no repositório; o `CLAUDE.md` vai para a raiz). `Legacy/dataset/` tem o `dataset.md`, o `README.md` com a procedência (inclusive a consulta do 1746) e os arquivos brutos; no repositório ela vira a pasta `/dataset`, só com os arquivos brutos de até 100 MB (os ZIPs grandes da ANEEL ficam fora do git, com o link de origem no `dataset/README.md`). Os recortes feitos no dia ficam em `/data`.


PRD https://claude.ai/artifact/5oJHitvGzSZpZDPG6Z9DVM · Documentação geral https://claude.ai/artifact/PSxJ1Ndh3sDYWW6UZn6FYD · Roteiro do dia https://claude.ai/artifact/LTyWLWpRA3T9dC5CkwR81m · CLAUDE.md https://claude.ai/artifact/5ftnEiXcgDnaFVzW2mPfYb · Prompt do agente https://claude.ai/artifact/4FdwoG6Waa3PPMwh23byz2 · Metodologia https://claude.ai/artifact/MH65ZcJkhKfnob12UFp17A · Mercado https://claude.ai/artifact/CaJV1hWuSJbwViftzGTX8B · Protótipo visual