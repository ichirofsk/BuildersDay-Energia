# datasetBuildersDay

Bases públicas para o Builders Day (28/11/2026), baixadas em **28/11/2026, entre 1h e 1h40 (horário de Brasília)** pelo Chrome do Ichiro.

**Onde estão os arquivos:** os baixados estão em `dataset/` (no repositório) ou em `Legacy/dataset/` (na pasta do projeto). Originalmente, na pasta de Downloads do Chrome, com o prefixo `dados-hackathon_` (a primeira leva) ou `datasetBuildersDay_` (a segunda). O Chrome não deixa criar subpastas pelo navegador, então é preciso mover todos para `datasetBuildersDay/` junto com este README.

Nenhum código de limpeza foi escrito para o projeto. Os dados chegam brutos; o único filtro foi o da Light nos dois CSVs que vieram da API da ANEEL.

> **Correção de 28/11, 11h15 (Rio): o status abaixo foi revisado.** A pasta de Downloads do Chrome tinha só **5 arquivos** dessa madrugada (todos agora nesta pasta; o Alerta Rio de 2026 foi baixado de novo em 28/11, 11h25): o CSV do 1746 (`job_FBWvheUss-O_yFEWCAmnT3fH-VG3.csv`), `dm-indicadores-continuidade.pdf`, `dados-hackathon_light_manutencao-programada.csv`, `dados-hackathon_alertario_estacoes.geojson` e `dados-hackathon_aneel_atributos-conjuntos_LIGHT.csv`. Os outros estavam marcados "OK", mas **nunca foram salvos**. Eles estão marcados como **"Não baixado"**, com o link da fonte, e precisam ser baixados hoje (dado bruto pode ser baixado durante o evento).
>
> **Números que ainda dependem de arquivo não baixado:** interrupções e causas (prior por trecho e backtest) e limites de DEC/FEC, da ANEEL.
>
> **Conferido nos arquivos brutos em 28/11, 11h30:** em 29/07/2026 o vento máximo no Vidigal foi **60,4 km/h às 16h45** (direção 218°; o segundo pico foi 57,5 km/h às 23h15), e a chuva somou **0,0 mm** no Vidigal, no Jardim Botânico e na estação Laranjeiras (287 leituras de 5 min, 5 sem dado). O anemômetro do Jardim Botânico ficou **sem dado (ND) o dia inteiro**. Os números da especificação estão certos.
>
> **Tentativas da nuvem em 28/11, 11h20:** o `websempre.rio.rj.gov.br` (Alerta Rio) recusa acesso automático ("Request Rejected") e o `dadosabertos.aneel.gov.br` derruba a conexão. Esses arquivos precisam ser baixados por alguém do time, no navegador.

## Resumo

| Arquivo | Fonte | Período | Coordenada? | Status |
|---|---|---|---|---|
| `dados-hackathon_aneel_limites-DEC-FEC_LIGHT.csv` | ANEEL | 1990 em diante | Não | **Não baixado** ([fonte](https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec)) |
| `dados-hackathon_aneel_atributos-conjuntos_LIGHT.csv` | ANEEL | 2008 em diante | Não | **Baixado** (1,9 MB) |
| `datasetBuildersDay_aneel_indicadores-continuidade-coletivos-2020-2029.zip` | ANEEL | 2020 a 2026 (Brasil) | Não | **Não baixado** ([fonte](https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec); ~146 MB, fora do git) |
| `datasetBuildersDay_aneel_indicadores-continuidade-coletivos-compensacao-2020-2029.zip` | ANEEL | 2020 a 2026 (Brasil) | Não | **Não baixado** ([fonte](https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec); ~316 MB, fora do git) |
| `datasetBuildersDay_aneel_interrupcoes-energia-eletrica-2024/2025/2026.zip` | ANEEL | 2024 a 2026 (Brasil) | Não | **Não baixado** ([fonte](https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao); 256 + 411 + 265 MB, fora do git) |
| `datasetBuildersDay_aneel_ocorrencias-emergenciais-rede-distribuicao-2024/2025/2026.zip` | ANEEL | 2024 a 2026 (Brasil) | Não | **Não baixado** (portal de dados abertos da ANEEL; ~352 MB cada, fora do git) |
| `datasetBuildersDay_aneel_*.pdf` | ANEEL | dicionários de dados | — | Só `dm-indicadores-continuidade.pdf` baixado (está nesta pasta); os outros dicionários **não baixado** ([fonte](https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao)) |
| `datasetBuildersDay_datario_limite-bairros.geojson` | data.rio / IPP | (cadastro) | Sim (polígonos) | **Baixado em 28/11, 11h20, no repositório** (4,2 MB, 167 bairros, WGS84). Fonte: ArcGIS da Prefeitura, `Cartografia/Limites_administrativos`, camada 4 "Limite de Bairros" (pgeo3.rio.rj.gov.br), sem tratamento |
| `dados-hackathon_alertario_estacoes.geojson` | Alerta Rio / GeoRio | (cadastro) | Sim | **Baixado** (6,8 KB; baixado de novo em 28/11, 11h20, para o repositório, da mesma camada ArcGIS) |
| `dados-hackathon_alertario_pluviometricos_2026_laranjeiras.zip` (era `..._33estacoes.zip`) | Alerta Rio | jan–nov/2026 | Via estações | **Baixado em 28/11, parcial:** só a estação Laranjeiras (31), 11 arquivos `laranjeiras_2026MM_Plv.txt`. As outras 32 estações seguem não baixadas |
| `dados-hackathon_alertario_pluviometricos_2025_33estacoes.zip` | Alerta Rio | 2025 | Via estações | **Não baixado** ([fonte](https://websempre.rio.rj.gov.br/dados/pluviometricos/plv/)) |
| `dados-hackathon_alertario_meteorologicos_2026_vidigal-jardimbotanico.zip` (era `..._8estacoes.zip`) | Alerta Rio | jan–nov/2026 | Via estações | **Baixado em 28/11, parcial:** só Vidigal e Jardim Botânico, 22 arquivos `<estacao>_2026MM_Met.txt`. As outras 6 estações seguem não baixadas |
| `dados-hackathon_alertario_meteorologicos_2025_8estacoes.zip` | Alerta Rio | 2025 | Via estações | **Não baixado** ([fonte](https://websempre.rio.rj.gov.br/dados/pluviometricos/met/)) |
| `dados-hackathon_light_manutencao-programada.csv` | Light | jan–nov/2026 | Não (endereço) | **Baixado** (383 KB) |
| `datasetBuildersDay_1746_poda-arvore_zonasul_2024-2026.csv` (era `job_FBWvheUss-O_yFEWCAmnT3fH-VG3.csv`, renomeado) | data.rio / BigQuery | 2024 a 2026 | Sim (lat/long) | **Baixado** (2,9 MB; 13.358 linhas) |
| `jurisprudencia.csv` + `jurisprudencia.md` | TJRJ, TJGO (ementas públicas, lidas uma a uma, sem scraping) | 2017 a 2026 | Não | **Levantado à mão em 28/11, 12h** (13 decisões; no repo pelo PR #1). Limites em `jurisprudencia.md` |
| INMET horário (vento/rajada) | INMET | — | — | **Faltou** |
| Descargas atmosféricas | INPE/ELAT | — | — | **Faltou** |

## ANEEL (dadosabertos.aneel.gov.br)

Conjunto: "Indicadores Coletivos de Continuidade (DEC e FEC)", https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec . A distribuidora aparece como **`LIGHT SESA`** (e não "LIGHT"). Os dicionários de dados em PDF estão na mesma página.

- **Limites DEC/FEC** (`..._limites-DEC-FEC_LIGHT.csv`): 11.324 linhas. Colunas: `SigAgente`, `IdeConjUndConsumidoras`, `DscConjUndConsumidoras`, `SigIndicador` (DEC/FEC), `AnoLimiteQualidade`, `VlrLimite`. É a meta regulatória de cada conjunto por ano.
- **Atributos dos conjuntos** (`..._atributos-conjuntos_LIGHT.csv`): 24.735 linhas. Colunas: `IdeConjUndConsumidoras`, `DscConjUndConsumidoras`, `SigIndicador` (atributos como ERP, número de consumidores etc.), `AnoIndice`, `NumPeriodoIndice`, `VlrIndiceEnviado`.
- **DEC/FEC apurados 2020–2026** (`..._indicadores-continuidade-coletivos-2020-2029.zip`): Brasil todo, um CSV dentro. Filtre `SigAgente == 'LIGHT SESA'` e os conjuntos abaixo.
- **Compensações 2020–2026** (`..._compensacao-2020-2029.zip`): valores pagos aos consumidores por violação de continuidade, por conjunto e mês. Mesmo filtro.
- **Interrupções 2024–2026** (`..._interrupcoes-energia-eletrica-AAAA.zip`), do conjunto "Interrupções de Energia Elétrica nas Redes de Distribuição": cada linha é uma interrupção, com conjunto, início, fim, causa e número de consumidores. **É a melhor base para o backtesting** (vendaval de 29/07/2026, Copacabana em jan/2026 e Laranjeiras em out/2025).
- **Ocorrências emergenciais 2024–2026** (`..._ocorrencias-emergenciais-rede-distribuicao-AAAA.zip`): ocorrências atendidas pelas equipes de emergência. O dicionário muda em jan/2026 (há dois PDFs).
- Uma tentativa de filtrar só a Light dentro do navegador travou a aba e foi cancelada. Se aparecerem arquivos `dados-hackathon_aneel_DEC-FEC_..._LIGHT.csv`, `..._compensacoes_...` ou `..._interrupcoes_2026_LIGHT.csv` incompletos, apague: os ZIPs acima são a versão completa.

Decimais vêm com vírgula ("10,00"); os CSVs gerados usam `;` como separador e têm BOM UTF-8.

**Conjuntos da Light na Zona Sul** (código: nome). Os nomes são de subestações, não de bairros:
- 15067 BOTAFOGO AEREO URBANO · 15064 BOTAFOGO SUBTERRANEO
- 15012 COPACABANA · 15050 LEME AEREO URBANO · 15041 LEME SUBTERRANEO
- 15077 POSTO SEIS AEREO URBANO · 15075 POSTO SEIS SUBTERRANEO
- 15022 HUMAITA AEREO · 15059 HUMAITA SUBTERRANEO
- 15071 JARDIM BOTANICO AEREO · 14992 LEBLON
- 15078 SAMARITANO AEREO URBANO · 15076 SAMARITANO SUBTERRANEO
- 15053 SAO CONRADO AEREO · 15079 SAO CONRADO SUBTERRANEO
- Perto do Centro: 15049 FREI CANECA AEREO, 15085 SANTO ANTONIO AEREO URBANO

Não existe conjunto chamado "Laranjeiras" nem "Gávea". **A confirmar:** qual conjunto atende Laranjeiras. Os candidatos mais prováveis são SAMARITANO AEREO URBANO (a subestação Samaritano fica em Botafogo, na divisa) e HUMAITA AEREO. Isso é um palpite pela geografia, não uma informação oficial.

Também existem no portal, mas **não foram baixados** por tamanho: os anos de 2017 a 2023 de interrupções e de ocorrências, e o DEC/FEC de 2000 a 2019. Estão em https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao

## Alerta Rio (alertario.rio.rj.gov.br)

- **Estações** (`..._alertario_estacoes.geojson`): 33 estações pluviométricas com código, nome, endereço e ponto (WGS84). Fonte: https://pgeo3.rio.rj.gov.br/arcgis/rest/services/Geotecnia/Estacoes_AlertaRio/FeatureServer/0 . **A estação Laranjeiras é a de código 31** (Rua Cardoso Júnior, 479).
- **Pluviométricos 2025 e 2026** (ZIPs de ~12 MB cada): um `.txt` por estação e por mês (por exemplo `laranjeiras_202607_Plv.txt`), a cada 5 minutos (conferido no arquivo de 2026). Colunas: `Dia`, `Hora`, `HBV`, chuva acumulada em `05 min`, `10 min`, `15 min`, `01 h`, `04 h`, `24 h` e `96 h` (mm). As estações da Zona Sul incluem Laranjeiras, Copacabana, Urca, Rocinha, Vidigal, Jardim Botânico e Santa Teresa. Fonte: https://websempre.rio.rj.gov.br/dados/pluviometricos/plv/
- **Meteorológicos 2025 e 2026** (ZIPs de ~2 MB): 8 estações (Vidigal, Irajá, Jardim Botânico, Riocentro, Guaratiba, Santa Cruz, Alto da Boa Vista e São Cristóvão). Arquivos `<estacao>_<AAAAMM>_Met.txt` com `Dia`, `Hora`, `Chuva`, `DirVento` (graus), `VelVento` (km/h), `Temperatura`, `Pressao` e `Umidade`. "ND" quer dizer sem dado. Fonte: https://websempre.rio.rj.gov.br/dados/pluviometricos/met/
- Como ler: texto em latin-1, colunas separadas por espaços, 5 linhas de cabeçalho.

**Vendaval de 29/07/2026, o que os dados mostram:** não choveu (0,0 mm em todas as estações meteorológicas). O vento máximo registrado foi de 60,4 km/h no Vidigal (a estação mais próxima da Zona Sul com anemômetro funcionando), 64,2 km/h em Guaratiba e 43 km/h em São Cristóvão. **O Jardim Botânico estava sem dado de vento nesse dia** (o anemômetro aparece como ND). Para o backtesting, use o Vidigal como referência da Zona Sul.

## Light (light.com.br)

- **Manutenção programada** (`..._light_manutencao-programada.csv`): 3.500 registros, de jan/2026 a nov/2026, sendo 1.736 no município do Rio e 3 em Laranjeiras. Colunas: `Id`, `Created` (data de publicação), `data` (dia da manutenção, em UTC), `timerange` (ex.: "Das 10:00 às 17:00"), `city`, `surbub` (bairro) e `address` (rua). Fonte: a lista pública que alimenta https://www.light.com.br/SitePages/page-manutencao-programada.aspx . Há uma data com erro de digitação (ano 2240). O histórico anterior a 2026 não veio nessa lista.

## Chamados 1746 (BigQuery, data.rio)

- **Arquivo:** o BigQuery salva com um nome automático, `bquxjob_<código>.csv`, no Downloads. Renomeie para `datasetBuildersDay_1746_poda-arvore_zonasul_2024-2026.csv`.
- **13.358 chamados** de poda e de queda/remoção de árvore, de 2024 a 2026, em 18 bairros da Zona Sul (Laranjeiras, Flamengo, Catete, Glória, Cosme Velho, Botafogo, Humaitá, Urca, Copacabana, Leme, Ipanema, Leblon, Lagoa, Jardim Botânico, Gávea, São Conrado, Vidigal e Rocinha).
- **Colunas:** `id_chamado`, `data_inicio`, `data_fim`, `categoria`, `tipo`, `subtipo`, `status`, `situacao`, `bairro`, `id_bairro`, `id_logradouro`, `numero_logradouro`, `latitude`, `longitude`, `nome_unidade_organizacional` (o órgão que atende, como a Comlurb) e `reclamacoes`.
- **Acesso:** projeto sandbox `nice-psyche-516104-p1` ("My Project 8038"), na conta Google do Ichiro, sem faturamento. Consulta executada em 28/11/2026 às 1h34.
- **Procedência** (é texto, não código do projeto):
  ```sql
  SELECT c.id_chamado, c.data_inicio, c.data_fim, c.categoria, c.tipo, c.subtipo, c.status, c.situacao,
         b.nome AS bairro, c.id_bairro, c.id_logradouro, c.numero_logradouro, c.latitude, c.longitude,
         c.nome_unidade_organizacional, c.reclamacoes
  FROM `datario.adm_central_atendimento_1746.chamado` c
  LEFT JOIN `datario.dados_mestres.bairro` b ON c.id_bairro = b.id_bairro
  WHERE c.data_particao BETWEEN '2024-01-01' AND '2026-12-31'
    AND (LOWER(c.subtipo) LIKE '%poda%' OR LOWER(c.subtipo) LIKE '%rvore%' OR LOWER(c.tipo) LIKE '%rvore%')
    AND b.nome IN ('Laranjeiras','Flamengo','Catete','Glória','Cosme Velho','Botafogo','Humaitá','Urca','Copacabana',
                   'Leme','Ipanema','Leblon','Lagoa','Jardim Botânico','Gávea','São Conrado','Vidigal','Rocinha')
  ORDER BY c.data_inicio
  ```

## O que faltou (plano B: dataset fictício plausível a partir das notícias)

1. **Inventário arbóreo.** O data.rio não tem. O mais próximo são as camadas "Árvores Protegidas" e "Cobertura Vegetal e Uso da Terra 2018", que não foram baixadas.
2. **INMET (vento e rajada horários).** O portal `portal.inmet.gov.br/dadoshistoricos` e o arquivo `uploads/dadoshistoricos/2026.zip` deram página de erro no Chrome. A cópia do data.rio (`storage.googleapis.com/datario/share/meio_ambiente_clima/estacoes_inmet/data.csv.gz`) responde 403. Vale tentar de novo de manhã. As estações do Rio são A652 (Forte de Copacabana), A636 (Jacarepaguá), A621 (Vila Militar) e A602 (Marambaia). `tempo.inmet.gov.br` também deu erro. Testado de novo às 1h30: continua fora. Enquanto isso, o vento do Alerta Rio cobre o vendaval.
3. **Descargas atmosféricas (INPE/ELAT).** O site respondeu "500 Proxy Error" (falha de DNS do lado do INPE), nas duas tentativas.
