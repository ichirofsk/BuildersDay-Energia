# dataset · O que são os dados reais e como cada peça usa

**Para quem é este arquivo:** todos, e principalmente o Claude do Plácido (dados, backtest, números) e o do Samuel (ferramentas de contexto e snapshot). Ele explica, fonte por fonte, **o que cada base é, o que tem dentro, para que serve no produto e o que falta**. O inventário curto e as tarefas do dia estão em `../docs/08-dados-e-dataset.md`; a procedência completa (inclusive a consulta do 1746) está no `README.md` desta pasta.

Regra oficial do evento: dado bruto pode vir pronto, **dado tratado antes do evento fica de fora**, e scraping não é permitido. Os dados chegaram **brutos**. Nenhum código de leitura, limpeza ou filtro existe antes das 10h; tudo isso é escrito no evento. Este arquivo descreve os dados, não traz código.

> **Status em 28/11, 11h30 (Rio).** Estão nesta pasta: o 1746, a manutenção programada da Light, as estações do Alerta Rio, os atributos dos conjuntos e o dicionário `dm-indicadores-continuidade.pdf` da ANEEL, o limite de bairros, e o Alerta Rio de 2026 (chuva da estação Laranjeiras; vento e chuva de Vidigal e Jardim Botânico). **Ainda não baixados:** os arquivos da ANEEL de interrupções, limites de DEC/FEC, indicadores, compensações e ocorrências, e as demais estações do Alerta Rio. Tudo que depende das interrupções e dos limites de DEC/FEC continua "a conferir". Status e links no `README.md` desta pasta.
>
> **Conferido nos arquivos brutos em 28/11, 11h30:** em 29/07/2026 o vento máximo no Vidigal foi **60,4 km/h às 16h45** (direção 218°; o segundo pico foi 57,5 km/h às 23h15), e a chuva somou **0,0 mm** no Vidigal, no Jardim Botânico e na estação Laranjeiras (287 leituras de 5 min, 5 sem dado). O anemômetro do Jardim Botânico ficou **sem dado (ND) o dia inteiro**. Os números da especificação estão certos.

## 1. Onde os arquivos estão e como organizar

Os arquivos foram baixados em 28/11/2026, entre 1h e 1h40, pelo Chrome do Ichiro, com os prefixos `dados-hackathon_` (primeira leva) e `datasetBuildersDay_` (segunda). Eles ficam nesta pasta, `Legacy/dataset/`, ao lado de `Legacy/docs/`.

Organização:

1. Todos os arquivos brutos com os dois prefixos ficam em `Legacy/dataset/`, junto deste `dataset.md` e do `README.md` com a procedência.
2. O `bquxjob_<código>.csv` (nome automático do BigQuery) é renomeado para `datasetBuildersDay_1746_poda-arvore_zonasul_2024-2026.csv`.
3. Arquivos parciais da tentativa de filtrar a Light no navegador, se aparecerem (`dados-hackathon_aneel_DEC-FEC_..._LIGHT.csv`, `..._compensacoes_...`, `..._interrupcoes_2026_LIGHT.csv`), são apagados: os ZIPs completos os substituem.
4. Cópia no pendrive e na nuvem do time.
5. No repositório entram **só os recortes feitos no dia**, em `/data`, com a fonte citada. Esta pasta não vai para o git (passa de 2 GB).

```
Legacy/
  docs/      → vira /docs no repositório (o CLAUDE.md vai para a raiz)
  dataset/   → fica fora do git (pendrive e nuvem)
    dataset.md, README.md
    arquivos brutos da ANEEL, Alerta Rio, Light, 1746 e data.rio
```

## 2. Formatos (vale para todas as leituras)

| Fonte | Formato |
|---|---|
| ANEEL | CSV com `;` como separador, vírgula decimal ("10,00"), BOM UTF-8. ZIPs nacionais com um CSV dentro. A Light aparece como **`LIGHT SESA`**. |
| Alerta Rio | `.txt` em latin-1, colunas separadas por espaços, 5 linhas de cabeçalho, um arquivo por estação e mês. **"ND" = sem dado** (vira `sem_dado` no motor, nunca zero). |
| Light | CSV; `data` em UTC; `timerange` em texto ("Das 10:00 às 17:00"); uma data com ano 2240 (erro de digitação, descartar). |
| 1746 | CSV exportado do BigQuery, com latitude e longitude. |
| data.rio | GeoJSON em WGS84. |

## 3. Fonte por fonte

### 3.1 ANEEL: continuidade, compensações e interrupções

**O que é:** os dados regulatórios de qualidade do fornecimento, publicados pela ANEEL em dadosabertos.aneel.gov.br. É a única fonte oficial de "quanto falta luz" por região.

| Arquivo | O que tem | Colunas-chave |
|---|---|---|
| Limites DEC/FEC da Light (11.324 linhas, 1990+) | A meta regulatória de cada conjunto por ano | `IdeConjUndConsumidoras`, `DscConjUndConsumidoras`, `SigIndicador` (DEC ou FEC), `AnoLimiteQualidade`, `VlrLimite` |
| Atributos dos conjuntos da Light (24.735 linhas, 2008+) | Características de cada conjunto: número de consumidores, extensão de rede etc. | `IdeConjUndConsumidoras`, `SigIndicador`, `AnoIndice`, `NumPeriodoIndice`, `VlrIndiceEnviado` |
| DEC/FEC apurados 2020–2026 (ZIP, 146 MB, Brasil) | O que de fato aconteceu: horas e vezes sem luz por conjunto e mês | Filtrar `SigAgente = LIGHT SESA` e os conjuntos da Zona Sul |
| Compensações 2020–2026 (ZIP, 316 MB) | Quanto a distribuidora pagou aos consumidores por violar os limites (DIC, FIC, DMIC) | Mesmo filtro, por conjunto e mês |
| Interrupções 2024, 2025 e 2026 (ZIPs, 256 + 411 + 265 MB) | **Uma linha por interrupção**: conjunto, início, fim, causa declarada, consumidores atingidos | Conjunto, datas de início e fim, código de causa, número de consumidores |
| Ocorrências emergenciais 2024–2026 (ZIPs, ~352 MB cada) | Atendimentos das equipes de emergência | O dicionário muda em jan/2026 (há dois PDFs) |
| Dicionários em PDF | O significado de cada coluna e de cada código de causa | Usar para mapear o código de causa da ANEEL nas categorias do motor |

**Conjuntos da Zona Sul.** Os nomes são de subestações, não de bairros. **Não existe conjunto "Laranjeiras".** Os candidatos são **15078 SAMARITANO AEREO URBANO** e **15022 HUMAITA AEREO**, por geografia; é um palpite, a confirmar nas interrupções (onde houver bairro ou endereço) ou com a Light. Outros conjuntos: 15067 e 15064 Botafogo (aéreo e subterrâneo), 15012 Copacabana, 15050 e 15041 Leme, 15077 e 15075 Posto Seis, 15059 Humaitá subterrâneo, 15071 Jardim Botânico aéreo, 14992 Leblon, 15076 Samaritano subterrâneo, 15053 e 15079 São Conrado, e perto do Centro 15049 Frei Caneca e 15085 Santo Antônio.

**Como o produto usa:**

- **Motor de causa, prior por trecho:** as interrupções dão a frequência de cada causa por conjunto (contagem + Laplace, `05` e `05b`). É daqui que sai a ideia de que, em rede aérea, árvore pesa mais.
- **Backtest:** as interrupções de 29/07/2026, jan/2026 (Copacabana e Leme) e out/2025 (Laranjeiras) são o gabarito. É um rótulo ruidoso (a causa é declarada pela distribuidora), e o README diz isso.
- **Agente, ferramenta `consultar_dec_fec`:** DEC e FEC apurados contra o limite, para o relatório dizer se o conjunto já estourou a meta.
- **Pitch e README (`01`, `10`, `11`):** os números do problema e o argumento das compensações (o registro independente confere o que a fatura deveria compensar).
- **Tipo de rede:** os nomes "AEREO" e "SUBTERRANEO" ajudam a preencher o campo `tipo_rede`.

**O que não foi baixado:** interrupções e ocorrências de 2017 a 2023 e DEC/FEC de 2000 a 2019, por tamanho. Estão no mesmo portal, se o backtest pedir mais histórico.

### 3.2 Alerta Rio: chuva e vento

**O que é:** a rede de monitoramento da Prefeitura (GeoRio). Pluviômetros a cada 15 minutos e estações meteorológicas com vento.

| Arquivo | O que tem | Colunas-chave |
|---|---|---|
| Estações (GeoJSON) | 33 estações pluviométricas com código, nome, endereço e ponto | Código, nome, coordenada. **Laranjeiras = código 31** (R. Cardoso Júnior, 479) |
| Pluviométricos 2025 e jan–nov/2026 (ZIPs de ~12 MB) | Chuva acumulada a cada 5 min (conferido), por estação e mês (ex.: `laranjeiras_202607_Plv.txt`) | `Dia`, `Hora`, chuva em 05 min, 10 min, 15 min, 01 h, 04 h, 24 h e 96 h (mm) |
| Meteorológicos 2025 e jan–nov/2026 (ZIPs de ~2 MB) | 8 estações com vento e temperatura: Vidigal, Jardim Botânico, São Cristóvão, Alto da Boa Vista, Irajá, Riocentro, Guaratiba, Santa Cruz | `Dia`, `Hora`, `Chuva`, `DirVento` (graus), `VelVento` (km/h), `Temperatura`, `Pressao`, `Umidade` |

**Como o produto usa:**

- **Agente, ferramentas `buscar_chuva` e `buscar_vento`:** o snapshot de 29/07 em `/data` alimenta os sinais `chuva_forte` e `vento_forte` do motor. Chuva pela estação Laranjeiras (31); vento pelo **Vidigal**, a estação mais próxima com anemômetro funcionando.
- **Sinal `calor_pico`:** a temperatura das estações meteorológicas (para a categoria sobrecarga).
- **Backtest:** os mesmos sinais para cada data histórica.
- **Legenda do vídeo e da tela:** "clima real do Alerta Rio, 29/07/2026".

### 3.3 Light: manutenção programada

**O que é:** a lista pública que alimenta a página de manutenção programada da Light. 3.500 registros de jan a nov/2026, 1.736 no município do Rio e **3 em Laranjeiras**.

**Colunas-chave:** `Id`, `Created` (publicação), `data` (dia da manutenção, UTC), `timerange`, `city`, `surbub` (bairro, com essa grafia), `address` (rua).

**Como o produto usa:**

- **Regra R2 do motor e ferramenta `consultar_manutencao_programada`:** é o **primeiro passo do agente**. Se houver janela no bairro e na hora da queda, a ocorrência vira `manutencao_programada` e não é tratada como falha.
- **No cenário da demo:** nenhuma janela em Laranjeiras no dia, e o passo aparece como conferido.
- **Visão (documentado):** avisar o prédio com antecedência quando houver janela.

**Limite:** não há histórico anterior a 2026 nessa lista, então R2 só vale no backtest de 2026.

**Atenção à regra de scraping:** o CSV foi baixado da lista pública que alimenta a página da Light, sem raspar HTML. No produto, a ferramenta lê só esse arquivo baixado; nada de leitura automática da página no evento. No README, citar a fonte como "lista pública de manutenção programada da Light".

### 3.4 Chamados 1746: poda e queda de árvore

**O que é:** os chamados da central 1746 da Prefeitura, consultados no BigQuery público do data.rio. **13.358 chamados** de poda e de queda ou remoção de árvore, de 2024 a 2026, em 18 bairros da Zona Sul (Laranjeiras, Flamengo, Catete, Glória, Cosme Velho, Botafogo, Humaitá, Urca, Copacabana, Leme, Ipanema, Leblon, Lagoa, Jardim Botânico, Gávea, São Conrado, Vidigal e Rocinha).

**Colunas-chave:** `id_chamado`, `data_inicio`, `data_fim`, `categoria`, `tipo`, `subtipo`, `status`, `situacao`, `bairro`, `id_logradouro`, `numero_logradouro`, `latitude`, `longitude`, `nome_unidade_organizacional` (quem atende, como a Comlurb), `reclamacoes`.

**Procedência:** consulta feita em 28/11/2026 à 1h34, filtrando subtipo ou tipo com "poda" ou "árvore", nos 18 bairros, de 2024 a 2026, com o nome do bairro vindo da tabela mestre de bairros. O texto da consulta está registrado no `README.md` desta pasta (não é código do projeto).

**Como o produto usa:**

- **Agente, ferramenta `buscar_chamados_1746`:** chamado de árvore perto do trecho e perto da hora é o sinal `chamado_1746`, o mais forte do caso de teste (fator 3,0).
- **Prior por trecho, ajuste rₜ:** a densidade de chamados de árvore perto de cada trecho aumenta o peso da categoria árvore (`05b`).
- **Prevenção (mostrado):** o mapa de risco e a poda priorizada nascem desta base cruzada com as interrupções.
- **Acionamento da Comlurb:** a coluna `nome_unidade_organizacional` mostra que a Comlurb já é quem atende esses chamados, o que sustenta o pedido de desobstrução e poda.

- **"Por que isso fortalece seu caso" (pivô):** pedidos de poda abertos perto do trecho **antes** da queda (`data_inicio` anterior, `status` ainda aberto ou fechado depois) mostram que o risco era conhecido; entram no dossiê como evidência contra a defesa de força maior, com data e distância.

**Tarefa do snapshot:** conferir se existe chamado real perto do trafo-lrj-07 em 29/07/2026. Se existir, a demo usa o real; se não, o chamado a 300 m segue rotulado "simulado".

### 3.5 data.rio: limite de bairros

**O que é:** os polígonos oficiais dos bairros do Rio (IPP), em GeoJSON.

**Como o produto usa:** recortar Laranjeiras no mapa, atribuir bairro a chamados e estações, e validar a lista fixa de ruas usada quando o morador digita o endereço.

## 4. O achado de 29/07/2026: não choveu, só ventou (conferido nos arquivos brutos em 28/11)

- **Chuva:** 0,0 mm no Vidigal, no Jardim Botânico e na estação Laranjeiras (conferido).
- **Vento máximo:** **60,4 km/h no Vidigal às 16h45** (referência da Zona Sul; conferido). Guaratiba (64,2 km/h) e São Cristóvão (43 km/h) vêm da leitura da madrugada e **não foram conferidos**, porque essas estações não foram baixadas.
- **Jardim Botânico:** sem dado de vento no dia (ND). Não usar como zero.
- **No motor:** `chuva_forte = 0`, `vento_forte = 1`. Os exemplos antigos (22 mm/h, 68 km/h, confiança 0,72) estão superados.
- **Por que isso importa no pitch:** o vendaval derrubou árvores sem chuva. Um sistema que só olha chuva erraria a causa; o nosso cruza vento, 1746 e simultaneidade de trechos e chega a árvore com 85%.

## 5. O que falta, e como o produto lida

| Falta | Situação | Como o produto lida |
|---|---|---|
| INMET (vento e rajada horários) | Portal e cópia do data.rio fora do ar ou 403 nas tentativas da madrugada | **Não citar o INMET** em lugar nenhum. O vento vem do Alerta Rio. |
| Descargas atmosféricas (INPE/ELAT) | "500 Proxy Error" nas duas tentativas | `buscar_descargas_atmosfericas` devolve `erro: indisponivel` e o sinal fica `sem_dado`. A categoria raio continua no motor. |
| Inventário arbóreo | Não existe no data.rio | O 1746 faz o papel de proxy de "árvore perto da rede". |
| Conjunto ANEEL de Laranjeiras | Não existe com esse nome | Usar Samaritano (15078) ou Humaitá (15022) e dizer que é estimativa. |
| Sinais dos sensores no histórico (pico de tensão, instabilidade prévia, tensão baixa) | Não existem antes do produto | Ficam `sem_dado` no backtest; simultaneidade é aproximada por interrupções do mesmo conjunto em 2 min. |
| Dados da demo (63 pontos, 7 trechos, a queda, protocolo, histórico de confirmações) | Simulados por definição | Rotulados "simulado" na tela, no vídeo e no README. |

### 3.6 Jurisprudência: casos semelhantes (pivô)

**O que é:** `jurisprudencia.csv`, 13 decisões públicas sobre dano por falta de energia ou surto elétrico (12 contra concessionárias, quase todas do TJRJ, e uma ação civil pública da Defensoria contra a Light), cada uma lida na fonte linkada em 28/11. `jurisprudencia.md` traz o resumo, os limites e os prazos da REN ANEEL 1.000/2021 por resumos do IDEC e da AGR-GO.

**Colunas-chave:** `id`, `tribunal`, `processo` (quase sempre parcial), `data_julgamento`, `reu_concessionaria`, `condominio`, `categoria` (`surto_eletrico_elevador`, `interrupcao_prolongada_rede_aerea`, `arvore_vegetacao_rede`, `interrupcao_prolongada_lucro`, `acao_coletiva`), `tese`, `resultado`, `favoravel_consumidor`, `valor_detalhe`, `fonte_url`.

**Como o produto usa:** `buscar_casos_semelhantes` lê o recorte em `/data` por categoria; o dossiê mostra 2 ou 3 casos com tese, valor e link. J08 (vegetação na rede é fortuito interno) sustenta "por que isso fortalece seu caso"; J12 (desfavorável: laudo unilateral) mostra por que o registro independente importa.

**Limites (dizer sempre):** números do LegJur mascarados; só J01 e J13 nomeiam a Light; muitos autores são seguradoras; nenhum STJ verificado; prazos da ANEEL de fontes secundárias, só para o grupo B.

## 6. Mapa rápido: peça do produto → dado

| Peça | Dado |
|---|---|
| Motor, prior por trecho | Interrupções ANEEL + 1746 + tipo de rede |
| Motor, sinais do incidente | Alerta Rio (chuva, vento, temperatura), 1746, sensores (simulados) |
| Motor, regra R2 | Manutenção programada da Light |
| Agente, contexto do relatório | DEC/FEC e limites ANEEL, compensações |
| Mapa | data.rio (bairros), OpenStreetMap (tiles online, com atribuição), pontos simulados |
| Backtest | Interrupções ANEEL (gabarito) + Alerta Rio + 1746 nas datas |
| Dossiê e casos semelhantes | Jurisprudência (casos), 1746 (poda pedida antes da queda), Alerta Rio (vento medido), sensores (duração e quedas repetidas) |
| Pitch e README | ANEEL (DEC/FEC, compensações), 1746 (volume de chamados), achado de 29/07, jurisprudência |
| Prevenção (mostrado) | 1746 + interrupções ANEEL + tipo de rede |
