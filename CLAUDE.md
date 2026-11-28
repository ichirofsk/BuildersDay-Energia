# CLAUDE.md — BREU · Builders Day 1565 × Taicor

> **PIVÔ (28/11, 11h50), já incorporado neste arquivo:** o cliente é o condomínio e a administradora; o sensor, a causa e o relatório são a camada de prova, e o fluxo agêntico termina em dossiê do prejuízo, casos semelhantes, ação conjunta entre prédios e escada de reclamação. O centro de operações da concessionária saiu do build; a concessionária é destinatária da reclamação. Resumo em `docs/13-pivo-prova-e-acao-conjunta.md`, que prevalece onde ainda houver conflito.

> Versão revisada na pasta `docs/` (revisão final, madrugada de 28/11/2026). Vai na raiz do repositório. Antes deste arquivo, leia `docs/readmefirst.md`. As decisões em aberto da revisão foram fechadas pelo Ichiro em 28/11 (ver `docs/readmefirst.md` §9); só o nome do produto fica para o time decidir.

> **Atenção: este arquivo é só especificação.** O regulamento do hackathon proíbe código pré-existente. Aqui há apenas descrição do produto, contratos, regras e combinados do time. Nenhuma linha de implementação foi escrita antes do evento; todo o código deste repositório é escrito no sábado, 28/11/2026, a partir das 10h. Os blocos JSON abaixo são exemplos de contrato, não código.

Idioma do projeto: português (código, commits, textos de tela e relatórios do agente).

Fontes da verdade: a pasta `docs/` consolida tudo (comece por `readmefirst.md`, depois `13-pivo-prova-e-acao-conjunta.md` e `passo-a-passo.md`). Ordem de precedência: regras oficiais do evento (`readmefirst.md` §2) → `13` (pivô) → "Decisões fechadas" do `readmefirst.md` → este arquivo → o `.md` da parte → `/contracts` para nomes de campo. Os docs originais (PRD, Documentação, Roteiro) são privados do time, ficam fora do repositório e estão desatualizados em relação ao pivô; não citar os links deles no README nem na tela.

---

## 1. Resumo do projeto

Falta de luz é crônica na Zona Sul do Rio. O prejuízo (bomba, elevador, portão, eletrodomésticos queimados, comida perdida, gerador alugado) cai no condomínio e no morador e quase nunca é ressarcido, porque falta prova e falta fôlego. O produto é **a prova da falta de luz, para o condomínio**: um **registro independente da qualidade da energia**, agnóstico de concessionária (Light, Enel ou qualquer outra). O MVP começa em **Laranjeiras**, que tem rede aérea.

**O cliente é o condomínio, via administradora.** A concessionária é **destinatária** da reclamação, não cliente.

O fluxo agêntico, do sinal à ação:
```
sensor + síndico + relatos → detecção e causa → relatório (com o aviso à concessionária e o protocolo)
  → (1) dossiê do prejuízo → (2) casos semelhantes → (3) ação conjunta entre prédios
  → (4) escada de reclamação: ressarcimento → ouvidoria → ANEEL/Procon → advogado ou associação parceira
```
O agente decide os passos (quais prédios entram na ação conjunta, quais casos são parecidos, em que degrau o caso está, o que falta de prova). **Quem decide agir é o síndico.** O produto nunca dá parecer jurídico nem capta cliente (regras da OAB).

Duas frentes, ligadas por aprendizado:
- **Prevenção (visão, fora do build):** mapa de risco, poda priorizada, alertas de desgaste, dimensionamento da bateria do prédio.
- **Remediação e prova (o build):** detecção, diagnóstico da causa, relatório, aviso à concessionária e pedido à Comlurb, dossiê do prejuízo, ação conjunta e escada de reclamação.

Cada queda remediada recalibra a prevenção (risco do trecho, prioridade de poda, limiares de desgaste, tamanho da bateria).

Três fontes de verdade do produto:
| Fonte | O que é | O que dá |
|---|---|---|
| Sensores âncora | Um por trecho de rede (transformador ou circuito), em condomínios e comércios parceiros. Custo estimado de R$100 a R$150 (estimativa) | Hora exata de queda e de volta por trecho; calibra o agente |
| Relato gratuito | Link web, sem app, um toque em "Estou sem luz" | Abrangência em tempo real; voz para quem não paga |
| Dados públicos | ANEEL, 1746, Alerta Rio (chuva e vento), agenda da concessionária. O INMET ficou fora do ar e não é citado | Prior por trecho e evidências de causa |

Quem paga: o condomínio, desde o dia 1, via administradora (assinatura de R$100 a R$300/mês, por faixa de consumo da área comum e estrutura de internet). Parcerias com advogados e associações de consumidores recebem casos com prova organizada (modelo depois do evento, dentro das regras da OAB). Vender para a Light está fora; outras concessionárias são roadmap, não moat. No pitch não se fala em "fase 1" e "fase 2".

## 2. Escopo congelado do MVP (27/11/2026, revisto no pivô de 28/11)

O escopo está fechado. Nada entra sem o time concordar no evento. Claude não deve sugerir funcionalidades novas.

**Nunca cortar (o núcleo da demo, depois do pivô):** queda simulada → agente → relatório → dossiê do prejuízo → ação conjunta, e a página "Estou sem luz".

**Dentro (P0):**
1. Simulador de dezenas de pontos em Laranjeiras, cada um com `trecho_id`, heartbeat e `last_gasp`. Cenários: "vendaval", "oscilação", "queda de um prédio só".
2. Notebook-sensor: página no notebook da apresentação que usa `navigator.getBattery()` do Chrome e manda `last_gasp` ao tirar o carregador e `energia_voltou` ao recolocar. **Não haverá sensor real no evento.**
3. Agrupador: junta quedas próximas e classifica falha de rede (vários prédios) ou falha local (um prédio só).
4. Agente: cruza com Alerta Rio, vento e 1746, chama o motor de causa (seção 7), que dá a probabilidade de cada categoria, e escreve o relatório.
5. Relatório de ocorrência: local, início, abrangência, causa e evidências, gravidade (inclui morador com equipamento médico), autonomia restante, ação recomendada.
6. Aviso como trilha de prova: `POST /ocorrencias` para a API **mockada** da concessionária (o protocolo entra no dossiê) e pedido à Comlurb quando a causa for `arvore`.
7. Mapa ao vivo: pontos por status, polígono da área afetada, relatos como "pontos humanos".
8. **Tela Dossiê do prejuízo** (medido pelo sensor, campos de danos preenchidos pelo síndico, selo "registro independente"), **tela Ação conjunta** ("8 outros prédios tiveram a mesma queda. Quer agir junto?" (reforço opcional, depois do pedido do próprio prédio), adesão com um toque, dossiê conjunto), **Casos semelhantes** (amostra real coletada à mão ou placeholder "exemplo") e **Escada de reclamação** no relatório. Spec em `docs/13-pivo-prova-e-acao-conjunta.md` e `docs/07-front-prototipo.md`. O centro de operações da concessionária **não** é construído; se já existir, fica no máximo uma lista simples de ocorrências recebidas.
9. Página "Estou sem luz": um toque, GPS do navegador, endereço digitado se o GPS for negado, **nunca IP**, um relato por aparelho por ocorrência, aviso de LGPD.

**Dentro (P1, só se o P0 estiver pronto às 14h):** backtest do vendaval de 29/07/2026 (Plácido + Samuel), confirmação da queda pelo síndico (uma mensagem por prédio, simulada e rotulada; detalhe em `docs/02-solucao.md`), relatório pronto para canais atuais.

**A frente de prevenção não entra no build, nem a camada de risco no mapa.** Mapa e camada de risco, pedido de poda, alerta de desgaste e modelador de bateria aparecem só no README e no slide, como visão. Claude não deve implementá-los.

**A queda da demo derruba os trechos `trafo-lrj-07` e `trafo-lrj-08`**, nas posições definidas em `docs/07-front-prototipo.md`. Simulador, notebook-sensor, seeds e respostas em cache usam esses dois trechos.

**Ordem de corte se atrasar:** (1) notebook-sensor, fica o botão "derrubar trecho X"; (2) backtest ao vivo, vira resultado no README ou some; (3) painel "Aprendizado do agente"; (4) casos semelhantes viram o placeholder "exemplo"; (5) pedido à Comlurb, fica só a concessionária. **Dossiê e ação conjunta não saem.**

**Fora:** centro de operações da concessionária (fila, SLA visual, despacho, KPIs, mapa de calor), envio real de pedidos administrativos, parecer jurídico, petição, integração real com concessionária ou Comlurb, hardware real, 4G ou LoRa de verdade, login, cobrança, multi-tenant, app mobile, previsão com modelo treinado, pedido formal à ANEEL, detecção de "energia limpa".

## 3. Stack

Stack definida no roteiro. Não trocar durante o evento.

| Camada | Stack |
|---|---|
| Backend e simulador | Python + FastAPI |
| Agente | LLM Claude Sonnet 5.5 (`claude-sonnet-5-5`) com tool use, chamado pelo backend; chave e modelo em variável de ambiente |
| Tempo real | WebSocket (SSE se o WebSocket der problema) |
| Front | React + Leaflet, base OpenStreetMap |
| Armazenamento | SQLite |
| Notebook-sensor | Página no Chrome com `navigator.getBattery()` |

Estrutura do monorepo:
```
/backend    ingestão, agrupador, agente, acionador, dossiê, ação conjunta, casos semelhantes, mocks da concessionária (destinatária) e da Comlurb
/front      mapa, relatório com escada de reclamação, Dossiê, Ação conjunta, página "Estou sem luz" (spec: docs/07-front-prototipo.md)
/sensor     simulador e página do notebook-sensor
/contracts  schema compartilhado e exemplos (criados no evento a partir da seção 5)
/data       recortes do dia das fontes públicas e a amostra de casos semelhantes (coletada à mão)
/docs       a especificação (readmefirst, 13, passo-a-passo, specs, ideias do prompt, metodologia); este CLAUDE.md fica na raiz
/dataset    dados brutos de até 100 MB, como vieram dos portais (os ZIPs grandes da ANEEL ficam fora do git)
```

## 4. Arquitetura e donos

Fluxo: sensores, síndico e relatos → ingestão → agrupador → (se falha de rede) agente busca clima e 1746 → motor de causa → relatório → acionador (API mock da concessionária e Comlurb; o protocolo vira prova) → dossiê de cada prédio → casos semelhantes → proposta de ação conjunta → escada de reclamação. O estado ao vivo vai para o mapa pelo canal de tempo real. Tudo o que é mock aparece rotulado como mock.

| Componente | Responsabilidade | Entrada → saída | Dono |
|---|---|---|---|
| Simulador de pontos | Dezenas de pontos com heartbeat; quedas por área, prédio ou aleatórias; botão "derrubar trecho X" | Cenário → eventos | Samuel |
| Notebook-sensor | Página com `navigator.getBattery()` que manda o mesmo evento do simulador | Carregador → `last_gasp` / `energia_voltou` | Samuel (endpoint) + Luiz (página); Ichiro testa no notebook do palco |
| Ingestão | Recebe eventos, guarda o estado de cada ponto, publica no tempo real | Eventos → estado ao vivo | Samuel |
| Agrupador | Junta quedas próximas e classifica rede vs. local | Quedas → incidente | Samuel |
| Agente do caso | Missão em 6 passos: (1) confirma que existe caso (rua ou prédio; interno para), (2) prova a causa ("por que isso fortalece seu caso"), (3) escolhe os casos reais, (4) monta o dossiê e o pedido de ressarcimento, (5) propõe a ação conjunta, (6) conduz a escada até o advogado parceiro. O motor calcula a causa; o LLM orquestra | Incidente → seu caso, dossiê, pedido, ação conjunta | Samuel (código) + Ichiro (prompt) |
| Acionador | `POST /ocorrencias` e pedido à Comlurb; plano B gera texto para os canais atuais | Relatório → ocorrência e protocolo | Samuel |
| API mock da concessionária | Destinatária: recebe a ocorrência e devolve o protocolo | POST → protocolo | Samuel |
| Dossiê e ação conjunta | Monta o dossiê de cada prédio, agrupa os prédios do incidente, consolida o dossiê conjunto; serve os casos semelhantes de `/data` | Relatório → dossiês, adesões | Samuel (rotas) + Ichiro (ferramentas do agente) |
| Mapa ao vivo | Pontos por status, área afetada, relatório com escada de reclamação | Tempo real → tela | Luiz |
| Telas Dossiê e Ação conjunta | Medido, danos do síndico, selo, casos semelhantes, "Quer agir junto?", adesão com um toque | Rotas v1.3 → tela | Luiz |
| Página "Estou sem luz" | Botão, GPS, endereço, cookie, resposta do agente | Toque → `POST /relatos` | Luiz (tela) + Samuel (rota) |
| Dados | Baixa, limpa e salva as fontes; snapshot do vendaval; amostra de casos semelhantes coletada à mão | Portais → `/data` | Plácido |
| Backtest (P1) | Roda o agente sobre o vendaval de 29/07 e compara com a causa registrada | Snapshot → acerto de causa | Plácido + Samuel |
| Integração, contratos, README e história | Guarda os contratos, faz os merges dos checkpoints, cuida do README e do roteiro da demo | Peças → demo | Ichiro |

**Spec do front:** `docs/07-front-prototipo.md` define telas, textos literais, tokens, estados e coordenadas dos trechos. É especificação, não código; quando divergir do protótipo visual, vale o arquivo.

Se alguém travar mais de 20 minutos, avisa o Ichiro, que decide entre ajudar, simplificar ou cortar.

## 5. Contratos de API (v1, congelados às 11h)

Os campos abaixo são exatamente os da documentação. Mudança depois das 11h só com acordo dos donos das duas pontas e do Ichiro, e vira v2 (seção 8).

### 5.1 Evento do sensor — `POST /eventos` (sensor, simulador ou notebook → backend)

```json
{
  "ponto_id": "lrj-023",
  "predio_id": "cond-rua-pires-almeida-120",
  "trecho_id": "trafo-lrj-07",
  "tipo": "last_gasp",
  "lat": -22.9351,
  "lon": -43.1880,
  "tensao_v": 0,
  "bateria_sensor_pct": 97,
  "canal": "lora",
  "timestamp": "2026-11-28T14:05:12-03:00"
}
```
- `tipo`: `heartbeat` | `last_gasp` | `energia_voltou`.
- `trecho_id` é obrigatório: é ele que liga o sensor âncora ao trecho de rede.
- `tensao_v` vai em todo heartbeat (usado pelo alerta de desgaste).
- `timestamp` em ISO 8601 com fuso `-03:00`.
- Coordenadas e nomes são exemplos.
- `canal`: `simulador` | `notebook` | `lora` | `4g` (decidido em 28/11). Na demo só aparecem `simulador` e `notebook`.

### 5.2 Ocorrência — `POST /ocorrencias` (agente → API proposta da concessionária, mockada)

```json
{
  "ocorrencia_id": "oc-2026-11-28-0007",
  "status": "aberta",
  "tipo_falha": "rede",
  "inicio": "2026-11-28T14:05:10-03:00",
  "abrangencia": {
    "bairro": "Laranjeiras",
    "pontos_afetados": 18,
    "predios_afetados": 9,
    "poligono": [[-22.934, -43.190], [-22.936, -43.186], [-22.938, -43.189]]
  },
  "causa_provavel": {
    "categoria": "arvore",
    "confianca": 0.85,
    "evidencias": [
      "18 pontos em 9 prédios dos trechos trafo-lrj-07 e trafo-lrj-08 caíram em 40 s (sensores âncora)",
      "Vento máximo de 60,4 km/h no Vidigal, Alerta Rio (snapshot de 29/07/2026)",
      "Chamado 1746 de queda de árvore a 300 m do trecho, 20 min após o corte",
      "Sem chuva: 0,0 mm na estação Laranjeiras do Alerta Rio (snapshot de 29/07/2026)"
    ]
  },
  "gravidade": {
    "nivel": "alta",
    "moradores_com_equipamento_medico": 2,
    "cargas_essenciais_em_bateria": ["bomba_agua", "elevador", "portao"]
  },
  "autonomia_restante_min": 190,
  "acao_recomendada": "Equipe aos trechos trafo-lrj-07 e trafo-lrj-08. Comlurb: desobstrução da rede e poda de afastamento, sem remoção. Priorizar os prédios com equipamento médico.",
  "acionamentos": ["light", "comlurb"],
  "relatorio_url": "https://.../ocorrencias/oc-2026-11-28-0007"
}
```
- **Os números do exemplo são ilustrativos, não dados reais.**
- Resposta: `201 Created` com `{"protocolo": "LIGHT-...", "recebido_em": "..."}`.
- Rotas auxiliares do mock: `GET /ocorrencias` (lista para o painel) e `PATCH /ocorrencias/{id}` (status `em_atendimento` ou `resolvida`).
- `causa_provavel.categoria` é uma das 8 categorias da seção 7.
- Alerta de desgaste (P1) usa a mesma rota com `tipo_falha: "tensao_irregular"` e `status: "preventivo"`.
- Nenhum dado pessoal do morador vai na ocorrência; equipamento médico é só uma contagem.

### 5.3 Pedido à Comlurb (mock, só quando `categoria = arvore`)
Mesmo `ocorrencia_id`, endereço, coordenada, evidências e prioridade.

### 5.4 Relato gratuito — `POST /relatos` (página "Estou sem luz" → backend)

```json
{
  "relato_id": "rel-0042",
  "canal": "web",
  "dispositivo_id": "cookie-8f2c",
  "origem_local": "gps",
  "lat": -22.9322,
  "lon": -43.1915,
  "timestamp": "2026-11-28T14:06:30-03:00"
}
```
- `origem_local`: `gps` | `endereco`. Nunca IP.
- Um relato por `dispositivo_id` por ocorrência.
- Não existe evento de "voltou" vindo do morador. A volta vem do sensor âncora, do fim dos relatos ou da concessionária.
- O relato entra no agrupador com peso menor que um sensor. Exceção: a confirmação do síndico (`canal: "sindico"`, com `predio_id`, proposta v1.2 em `docs/04-arquitetura-e-contratos.md` §6f) tem peso de sensor e conta sozinha.
- Agente do WhatsApp (ideias em `docs/prompt-do-agente-wpp.md`): conduz essa conversa, com segurança primeiro (pessoa presa no elevador → 193), separa rua de prédio e coleta os danos depois da volta. Simulado no MVP.
- Confirmação pelo síndico (decidido em 28/11): na queda, **uma mensagem por prédio** ao síndico ou à portaria, com resposta de um toque e o link "Estou sem luz" para o grupo dos moradores. Nunca mensagem para cada morador (custo por conversa). Sem resposta em alguns minutos, o fluxo segue com sensor e site; nunca bloqueia. No MVP a mensagem é simulação rotulada.

### 5.5 Proposta v1.1: motor de causa e confirmação (Samuel valida às 11h)

Detalhe completo na seção 9 da metodologia (`docs/05b-metodologia-motor-de-causa.md`, doc https://claude.ai/artifact/MH65ZcJkhKfnob12UFp17A). Tudo abaixo é aditivo: a v1 continua válida.

**Ferramenta `calcular_probabilidades`**
- Entrada: `trecho_id`; `sinais` com as 8 chaves `vento_forte`, `chuva_forte`, `pico_tensao`, `simultaneidade`, `calor_pico`, `chamado_1746`, `instabilidade_previa`, `tensao_baixa`, cada uma com `valor` (1, 0 ou `sem_dado`), `medida`, `fonte` e `horario`; `contexto` com `trechos_afetados`, `predios_afetados`, `inicio`, `manutencao_programada`, `ponto_unico_no_trecho`, `relatos_convergentes`, `confirmacao_direta` e `modo` (`ao_vivo` ou `cache`).
- Saída: `regra_aplicada` (R1 a R5 ou null; se não for null, as probabilidades vêm null), `probabilidades` (`{causa, prob}` das 7 causas, somando 1), `causa_mais_provavel`, `confianca_reportada` (teto de 0,85 sem confirmação direta), `decisao` (`acionar` se o topo for 0,50 ou mais, senão `investigar`), `motivos` (os 3 sinais de maior fator, `{sinal, medida, fonte, fator}`), `priors_usados` e `parametros`.

**`POST /ocorrencias` v1.1** mantém a v1 e acrescenta:
- `tipo_falha: "indeterminada"` e `status: "escalada"` como novos valores.
- `causa_provavel.confianca` null quando uma regra dura decide.
- `motivos`, `hipoteses_alternativas` (`{causa, prob}` das duas seguintes) e `motor` (`{regra_aplicada, probabilidades, priors_usados, parametros}`). É daqui que o front tira as barras e os 3 motivos.
- `causa_confirmada`, `confirmado_por` (`sindico`, `foto_sindico`, `foto_morador` (com auditoria de 300 m e 1 h, w = 0,5 por foto; "confirmada no local" com 2 fotos convergentes ou 1 que bate com os sensores; regra em `docs/05b-metodologia-motor-de-causa.md` §9) ou `concessionaria`), `evidencia_url` e `confirmado_em`, preenchidos pelo `PATCH /ocorrencias/{id}`. Esse PATCH é o que soma a confirmação nas contagens Dirichlet do trecho.

### 5.6 Lacunas: proposta da revisão final (Samuel valida às 11h)
Detalhe em `docs/04-arquitetura-e-contratos.md`, seção "Lacunas".
- Resposta do `POST /relatos`: `relato_id`, `recebido_em`, `ja_relatado`, `vizinhos_na_area`, `ocorrencia_id` (ou null), `causa` `{categoria, confianca, nivel_confirmacao}`, `protocolo`, `poligono`, `previsao_volta` (sempre null, salvo fonte oficial) e `mensagem` (o `mensagem_relato` do agente). Nada de "previsão de volta" inventada.
- Mensagens do WebSocket, todas com `tipo` e `timestamp`: `ponto_atualizado`, `incidente_aberto`, `agente_passo` `{passo, ferramenta, titulo, resultado, fonte, conclusao}`, `ocorrencia_enviada`, `relato_recebido`, `causa_confirmada`, `energia_voltou`.
- `GET /estado`: pontos, incidentes abertos, ocorrências e relatos. É o estado inicial do mapa e o plano B do WebSocket.
- Fim da queda na ocorrência: `fim` (ISO) e `duracao_min`, preenchidos no `PATCH` quando chega `energia_voltou`.
- Endereço → coordenada: o back converte por uma lista fixa de ruas de Laranjeiras em `/data` (sem serviço externo).

### 5.7 Proposta v1.2 e v1.3: síndico e pivô (aditivas; Samuel valida)
- **v1.2:** `POST /relatos` aceita `canal: "sindico"` com `predio_id`; tem peso de sensor e conta sozinho (`docs/04-arquitetura-e-contratos.md` §6f).
- **v1.3** (detalhe em `docs/13-pivo-prova-e-acao-conjunta.md` §5):
  - `GET /dossies/{ocorrencia_id}?predio_id=...`: o dossiê medido de um prédio (início, volta, duração, trechos, prédios, causa com fontes e confiança, protocolo, linha do tempo com hash).
  - `PATCH /dossies/{ocorrencia_id}`: o síndico preenche `danos[]` `{tipo, descricao, valor_estimado_pelo_sindico, comprovante_url}`. O agente nunca estima dano.
  - `GET /acao-conjunta/{incidente_id}`: `predios[]` `{predio_id, nome_simulado, aderiu}` e `dossie_conjunto_url`.
  - `POST /acao-conjunta/{incidente_id}/adesao`: `{predio_id}`.
  - `GET /casos-semelhantes?categoria=...&dano=...`: `casos[]` `{processo, tribunal, data, resumo, tipo_dano, resultado, link, exemplo}`; `exemplo: true` quando a amostra estiver vazia.
  - WebSocket: `acao_conjunta_atualizada`.

## 6. Fontes de dados

Os brutos estão em `/dataset` (status real em `dataset/README.md`). Baixados e conferidos em 28/11: Alerta Rio (pluviométricas e meteorológicas, leituras de 5 min), 1746 de poda e árvore da Zona Sul (13.358 chamados), manutenção programada da Light, atributos dos conjuntos ANEEL da Light, limites de bairros. **Faltam** as interrupções da ANEEL e os limites de DEC/FEC. Os recortes em `/data` são feitos no dia, com commit, a partir de `/dataset`.

| Fonte | O que traz | Granularidade | Uso | Status |
|---|---|---|---|---|
| ANEEL dados abertos (DEC/FEC e interrupções) | Duração, frequência e causa de interrupções por conjunto | Por conjunto e por interrupção | Prior por trecho no motor; contexto no relatório; backtest | A validar |
| 1746 (data.rio) | Chamados de poda e queda de árvore | Por chamado | Evidência de `arvore`; pedido à Comlurb | A validar |
| Alerta Rio, estações pluviométricas | Chuva por estação | 5 min | Evidência de chuva | Baixado |
| Alerta Rio, estações meteorológicas | Vento, direção, temperatura | 5 min | Evidência de vento (Vidigal = referência da Zona Sul) | Baixado |
| OpenStreetMap | Postes e transformadores, onde mapeados | Por objeto | Grafo aproximado da rede | Cobertura parcial |
| Agenda de manutenção da concessionária | Desligamentos programados | Por aviso | Não tratar como falha | CSV baixado da lista pública, recortado em `/data`; sem scraping |
| Sensores (simulados) e notebook-sensor | Heartbeat, last gasp, volta | Segundos | Início, fim e abrangência | Simulado |
| Relato gratuito | "Estou sem luz" com GPS ou endereço | Por relato | Abrangência; funil | No MVP |

Não existe feed público de quedas em tempo real nem API da concessionária. Sensores e relatos são o "agora"; as fontes públicas são contexto e evidência. Tipo de rede por região vira um campo `tipo_rede` em `/data`. Detalhes de cada arquivo: `docs/08-dados-e-dataset.md`.

**Achado do dataset: em 29/07/2026 não choveu, só ventou.** As estações registraram 0,0 mm de chuva. O vento máximo foi de 60,4 km/h no Vidigal, a estação com anemômetro mais próxima da Zona Sul; o Jardim Botânico estava sem dado de vento. No backtest, o sinal de chuva desse dia é 0 e o vento de referência é o do Vidigal. O exemplo do contrato 5.2 já usa esses valores.

## 7. Motor de causa, regras do agente e as 8 categorias

**O LLM não estima a causa.** Um motor estatístico calcula a probabilidade de cada categoria, e o LLM orquestra: escolhe as fontes, monta os sinais, chama a ferramenta `calcular_probabilidades`, decide pelo limiar e escreve o relatório. Cada porcentagem fica auditável. Especificação completa em `docs/06-prompt-do-agente.md`; a metodologia com as fórmulas está em `docs/05b-metodologia-motor-de-causa.md` (doc https://claude.ai/artifact/MH65ZcJkhKfnob12UFp17A). Exemplo trabalhado do vendaval: árvore 97,6% no motor, 85% reportado por causa do teto. Dono do motor: Samuel, que combina a interface (sinais de entrada e resposta) até as 11h.

O motor tem três camadas, sem treino de modelo:
1. **Regras duras.** Decidem sem Bayes, e a confiança fica `null`: falha local (um prédio só), manutenção programada (corte na janela anunciada), indeterminada e sinal perdido.
2. **Naive Bayes.** Sinais binários vindos das ferramentas: v vento forte, c chuva forte, p pico de tensão, s simultaneidade entre trechos, q calor e horário de pico, a chamado 1746 de árvore, i instabilidade prévia, b tensão baixa antes do corte. Cada um vale 1, 0 ou `sem_dado`; fonte que falhou é `sem_dado`, nunca 0. O prior de cada causa é por trecho e vem dos dados (interrupções da ANEEL, 1746, tipo de rede), com suavização de Laplace. Sem confirmação direta (foto ou causa registrada pela concessionária), a confiança reportada tem teto (valor inicial 0,85, a calibrar).
3. **Aprendizado por contagens Dirichlet.** Cada causa confirmada soma +1 na contagem daquela causa no trecho, e o prior é atualizado na hora. É o ciclo de confirmação virando aprendizado.

Limiar de decisão: causa mais provável com **50% ou mais** segue para relatório e acionamento. **Abaixo de 50%**, a falha de rede é reportada mesmo assim, como `desconhecida` e "causa em investigação", sem acionar a Comlurb. O agente investiga (pede foto ao síndico, chama as fontes que faltaram) e recalcula.

No front: **"Força da prova"** (Forte, Média ou Fraca, contando 4 provas: rede da rua, quedas repetidas no trecho, vento abaixo de temporal, poda pedida no 1746) e os motivos, **sem % nem barras**, com o link "ver metodologia". As fórmulas ficam na metodologia e no README.

Regras gerais do agente:
1. **Antes de tudo**, conferir se a área está na manutenção programada.
2. Agrupar quedas próximas no tempo e no espaço (ponto de partida: raio de 500 m e janela de 2 min, a ajustar). Vários prédios = falha de rede; um prédio só = falha local, e o aviso vai para o zelador.
3. Só para falha de rede, buscar chuva, vento e chamados de árvore da região.
4. O tipo de rede muda o peso: em rede aérea pesam árvore, poste caído e raio; em subterrânea, sobrecarga e água na câmara.
5. A confiança vem só do motor. O agente não inventa nem ajusta números, cita as evidências que vieram das ferramentas e explica as contas em uma ou duas frases.
6. Relato isolado fica registrado mas não dispara acionamento. Só conta quando 3 ou mais relatos convergem em até 500 m e 10 min, ou quando um relato bate com sensor ou clima (decidido em 28/11).
7. Morador com equipamento médico eleva a gravidade; é só uma flag com consentimento (LGPD).
8. Causa `arvore` com 50% ou mais aciona também a Comlurb.
9. Quando a energia volta, o agente fecha o relatório com a duração e pergunta a causa real ao síndico (ciclo de confirmação, que alimenta a camada 3).
10. Falha local (R3) e manutenção programada (R2) não viram caso contra a distribuidora: o agente avisa o síndico e para, sem dossiê nem ação conjunta.
11. A causa vira argumento ("por que isso fortalece seu caso"), sempre com fonte; o agente nunca dá parecer jurídico nem prevê resultado.

Missão do agente (`docs/06-prompt-do-agente.md`, reescrito em 28/11 12h15): (1) confirma que existe caso (rua ou prédio; interno para), (2) prova a causa ("por que isso fortalece seu caso"), (3) escolhe os casos reais, (4) monta o dossiê e o pedido de ressarcimento, (5) propõe a ação conjunta, (6) conduz a escada até o advogado parceiro. Ferramentas (21, proposta em `docs/06`, organizadas por esses passos): `consultar_trecho`, `consultar_relatos`, `consultar_predio`, `consultar_manutencao_programada`, `consultar_tipo_rede`, `buscar_chuva`, `buscar_vento`, `buscar_chamados_1746`, `buscar_descargas_atmosfericas` (opcional), `consultar_dec_fec`, `calcular_probabilidades`, `enviar_ocorrencia`, `enviar_pedido_comlurb`, `notificar_condominio`, `preparar_escalonamento`, `pedir_confirmacao_causa`, `registrar_prova`. **Depois do pivô, mais 4:** `montar_dossie` (dossiê do prédio a partir do relatório), `buscar_casos_semelhantes` (lê a amostra em `/data`; só casos reais coletados; `exemplo: true` se vazia), `propor_acao_conjunta` (agrupa os prédios do incidente) e `preparar_pedido_ressarcimento` (pedido à distribuidora, ouvidoria, ANEEL ou Procon, conforme o degrau). Nenhuma ferramenta escreve parecer jurídico. O system prompt é escrito no dia, no repositório; `docs/06` é só referência de ideias.

| Categoria | Assinatura nos sensores | Cruza com |
|---|---|---|
| `arvore` | Corte simultâneo em vários pontos de rede aérea | Vento (Alerta Rio), chamados de árvore (1746) |
| `raio` | Pico de tensão seguido de corte | Tempestade e descargas (INPE/ELAT, acesso a confirmar) |
| `poste_caido` | Corte brusco e simultâneo em vários pontos | Sem vento: suspeita de acidente; com vento: árvore ou poste. Pede foto ao síndico |
| `desgaste` | Oscilações, microinterrupções, tensão fora da faixa antes do corte | Histórico do trecho |
| `sobrecarga` | Tensão baixa antes do corte | Calor e horário de pico |
| `agua_camara` | Corte em rede subterrânea | Chuva forte e alagamento; confiança sempre baixa |
| `manutencao_programada` | Corte na janela anunciada | Agenda da concessionária |
| `desconhecida` | Nenhum sinal acima | Confiança baixa |

Os limiares de cada assinatura são a calibrar no backtest. Furto de cabos e ligações clandestinas estão fora: o sistema só detecta e registra.

Modelador (só README e slide, não entra no build): kWh = soma das potências essenciais (kW) × horas desejadas ÷ profundidade de descarga útil (ex.: 0,8). A faixa de custo vem da tabela de preço por kWh do Plácido, marcada como estimativa.

## 8. Boas práticas para a integração não quebrar

**Contratos congelados e versionados**
- A seção 5 é o contrato v1. Congela às 11h.
- Mudança depois disso: só campo novo opcional, nunca renomear ou remover. Avisa no grupo e registra aqui com a hora.
- Quebra inevitável vira v2, e a v1 continua aceita até o próximo checkpoint.

**Um schema compartilhado, no primeiro commit**
- O primeiro commit do repositório é o schema compartilhado dos contratos em `/contracts`, com um exemplo de cada mensagem da seção 5. Ichiro faz às 10h, antes de qualquer outra peça.
- Back e front leem dali; ninguém redefine os campos no próprio código.

**Mocks primeiro**
- Cada peça nasce falando com um mock do vizinho, montado a partir dos exemplos de `/contracts`. O front não espera o back; o agente não espera o simulador.

**Deploy público, agente ao vivo (regra oficial do evento)**
- Back e front ficam no ar num serviço público (Render, Railway ou similar), com a chave do LLM como variável de ambiente **no servidor**. Só localhost desclassifica.
- O agente roda de verdade a cada queda. **Nenhum resultado fixo no código pode aparecer como ao vivo.** Sensores e concessionária são simulados e rotulados.
- As ferramentas de contexto leem o snapshot de `/data` (feito no dia, a partir dos dados brutos) e dizem `origem: snapshot de 29/07/2026`.
- Proteger os créditos: um disparo de queda por vez, com "Reiniciar" antes do próximo, e um limite simples de disparos por minuto.
- Reserva só para o palco, se a internet cair: rodar local. Se o LLM falhar, a tela diz "agente indisponível, tente de novo"; nunca mostra uma resposta gravada como se fosse ao vivo.

**Branches curtas e merge frequente**
- Uma branch por peça, no formato `feat/<peça>` (ex.: `feat/agrupador`, `feat/mapa`). Vida curta: horas, não o dia. Detalhe em `docs/boaspraticas.md`.
- Merge na `main` em todo checkpoint: **12h30, 14h e 16h30**. Antes do merge, atualiza a branch com a `main` e roda o fluxo.
- Commits pequenos, no padrão Conventional Commits, com a descrição em português (ex.: `feat(agente): chama o motor de causa`).

**`main` sempre demonstrável**
- Nada entra na `main` sem rodar o fluxo queda → relatório → dossiê.
- Checkpoints: 12h30 = queda → relatório no deploy público; 14h = relato no mapa, dossiê gerado e proposta de ação conjunta, corte de escopo, primeira entrega no formulário; 16h30 = código congelado, deploy final testado por alguém de fora do time.
- Marcar cada checkpoint que funcionou com uma tag: `v0.1` às 12h30, `v0.2` às 14h, `v1.0` no code freeze das 16h30. Entrega pelo formulário até 17h30 (entregar cedo; vale a última).

**Variáveis de ambiente**
- Tudo que muda por máquina vem de variável de ambiente: chave e modelo do LLM, URL do backend, seed, pasta de dados.
- `.env` nunca vai para o git. `.env.example` vai, com os nomes e sem nenhum segredo.

**Seeds fixas, demo determinística**
- Simulador e cenários usam seed fixa (`20260729`, decidido em 28/11), para a demo sair igual nos ensaios e no palco.
- Os dados de clima e 1746 da demo vêm do snapshot em `/data`, não da internet ao vivo.

**Plano B de cada peça**
| Peça | Plano B |
|---|---|
| Notebook-sensor | Botão "derrubar trecho X" no simulador, que manda o mesmo evento |
| Portais de dados | Snapshot em `/data` baixado cedo |
| LLM | Mensagem "agente indisponível, tente de novo" e nova tentativa; nunca resposta gravada como ao vivo |
| Internet do palco | Hotspot 4G; em último caso, rodar local só no palco (o deploy continua sendo a entrega) |
| API da concessionária | Mock rotulado "simulação"; texto pronto para os canais atuais (app, WhatsApp, ANEEL) |
| GPS do navegador | Endereço digitado |
| Tempo real | Recarregar o estado pela rota de estado inicial |
| Demo ao vivo | Vídeo opcional de até 60 s, gravado do deploy |

**Não inventar números**
- Nenhum número entra na tela, no relatório ou no pitch sem fonte. Número de cenário simulado é dito como simulado; estimativa é marcada como estimativa.
- Os números dos exemplos de contrato são ilustrativos.
- O agente só cita evidência que veio de uma ferramenta.

## 9. README: entregável crítico

O README é obrigatório pelo regulamento e é o que a banca lê antes de testar. Dono: Ichiro. Estrutura completa em `docs/12-readme-do-repo-e-video.md`. Ele precisa ter, no mínimo: nome do time, integrantes, **Trilha 2**, problema, resumo, o usuário com nome (o síndico, com autorização), arquitetura com **como a IA foi usada para construir**, **"O que veio pronto"** (os `.md` de `docs/`, este `CLAUDE.md`, os exemplos de contrato e os dados brutos), o **link do deploy com o passo a passo para o jurado testar**, e:
1. **Link do deploy e GIF no topo**; vídeo opcional de até 60 s.
2. **Problema com números**, cada um com fonte (ex.: vendaval de 29/07/2026, apagão de Copacabana em jan/2026). Nada sem fonte.
3. **Capturas** do mapa, do relatório (com a escada de reclamação), do Dossiê, da Ação conjunta e da página "Estou sem luz".
4. **Diagrama** da arquitetura (seção 4).
5. **Teste em 3 passos para o jurado** no deploy (o que clicar, o que digitar, onde ver o resultado) e, abaixo, como rodar local.
6. **Seção "Real vs. simulado"**: o que é dado público real (Alerta Rio, 1746, ANEEL, Light, casos semelhantes coletados à mão), o que é simulado (sensores, quedas, API da concessionária, Comlurb, nomes dos prédios, adesões dos síndicos) e o que é visão (prevenção, sensor físico, 4G ou LoRa, rede de advogados parceiros).
7. **Time**: os quatro, com o papel de cada um.

Também entram a metodologia do motor de causa (com as fórmulas), a visão da prevenção e o resultado do backtest, se houver.

## 10. Como Claude deve trabalhar neste repositório

- Ler esta seção de contratos antes de mexer em qualquer rota, evento ou mensagem. Não mudar contrato sem o time pedir.
- Não adicionar funcionalidade fora do escopo da seção 2. Se algo parecer faltar, perguntar.
- Preferir a solução mais simples que funcione até o code freeze das 16h30. Sem infraestrutura nova.
- Rotular tudo que é mock ou simulação, na tela e no texto.
- Nunca escrever segredo em arquivo versionado.
- Nunca usar IP para localização.
- Responder e comentar em português.
- Nunca dar conselho jurídico nem inventar decisão judicial: casos semelhantes só reais e coletados à mão, ou o placeholder rotulado "exemplo".

## 11. Decisões em aberto (preencher no evento)
- Nome do produto: **BREU** (decidido pelo time em 28/11). "Rede de Pontos de Chakra" está aposentado.
- Provedor e modelo do LLM: fechado, Claude Sonnet 5.5 (`claude-sonnet-5-5`).
- Lacunas de contrato (seção 5.6), v1.1 (5.5), v1.2 e v1.3 (5.7): proposta pronta, `[Samuel valida]`
- Casos semelhantes: **prontos** (28/11, 12h), 13 decisões públicas reais em `dataset/jurisprudencia.csv`, com os limites em `dataset/jurisprudencia.md` (números mascarados, ré nem sempre nomeada); recorte para `/data` no dia
- Prazos da escada administrativa (REN ANEEL 1.000/2021): resumo do IDEC e da AGR-GO em `dataset/jurisprudencia.md`; o texto oficial não foi conferido, então a tela cita a fonte do resumo
- Relatos convergentes: 3 em até 500 m e 10 min, ou 1 que bata com sensor ou clima (decidido em 28/11)
- Sensor em comodato, incluído na assinatura (decidido em 28/11)
- Abaixo de 50%: `confianca: null`, 2 causas mais prováveis em `hipoteses_alternativas`, painel mostra "—" (decidido em 28/11)
- Seed da demo: `20260729` (decidido em 28/11)
- Contrato v1.1 aceito; para corrigir, versão e changelog conforme `docs/boaspraticas.md` §4.1
- Escalonamento em dois degraus: reiterar a cobrança à concessionária em 30 min; ANEEL e Procon em 2 h. Em crise (mais de 20% dos trechos sem energia ao mesmo tempo, ou alerta de temporal do Alerta Rio), até 2 h a mais. Todos ajustáveis (decidido em 28/11)
- Ticket: base por faixa de kWh da área comum (R$100 / R$130 / R$160), +R$20 se precisa de 4G, +R$30 por sensor extra, piso R$100, teto R$300; portaria remota não encarece, só dispensa o 4G (decidido em 28/11, tarde; substitui o R$/m²)
- Na tela, "Força da prova" (Forte 3–4, Média 2, Fraca 0–1 de 4 provas) no lugar do anel, das barras e do "teto"; a % do motor fica no back, no contrato e na metodologia (28/11, 12h35)
- Tempo de pitch e critérios da banca: fechados pelo README oficial (6 min; pesos em `docs/readmefirst.md` §2)
