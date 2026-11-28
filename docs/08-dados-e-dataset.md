# 08 · Dados e dataset

> **PIVÔ (28/11, 11h50), já incorporado:** entram a jurisprudência real (`dataset/jurisprudencia.csv`, para casos semelhantes) e um uso novo do 1746 (poda pedida antes da queda, como evidência no dossiê). No repositório, os brutos estão em `/dataset`; os recortes do dia, em `/data`.

**Para quem é este arquivo:** o Claude do Plácido (dados, backtest e números) e o do Samuel (ferramentas de contexto e snapshot). Fonte: `Legacy/dataset/README.md`, revisado. A explicação detalhada de cada base (o que é, colunas, uso por peça, lacunas) está em `Legacy/dataset/dataset.md`.

## Onde estão os arquivos

Baixados em 28/11/2026, entre 1h e 1h40, pelo Chrome do Ichiro. **Ficam em `Legacy/dataset/`** (copiados do Downloads do notebook do Ichiro), com prefixo `dados-hackathon_` ou `datasetBuildersDay_`. Levar ao repositório só os recortes feitos no dia, em `/data` (os ZIPs da ANEEL passam de 1 GB e não vão para o git).

Não existe código de limpeza: os dados estão brutos. Qualquer leitura, filtro ou recorte é escrito no evento, a partir das 10h.

## Inventário

| Arquivo | Fonte | Período | Uso |
|---|---|---|---|
| `dados-hackathon_aneel_limites-DEC-FEC_LIGHT.csv` (**não baixado**) | ANEEL | 1990+ | Contexto (`consultar_dec_fec`) |
| `dados-hackathon_aneel_atributos-conjuntos_LIGHT.csv` (24.735 linhas) | ANEEL | 2008+ | Contexto |
| `..._indicadores-continuidade-coletivos-2020-2029.zip` (146 MB, **não baixado**) | ANEEL | 2020–2026, Brasil | DEC/FEC apurados; filtrar `SigAgente == 'LIGHT SESA'` |
| `..._compensacao-2020-2029.zip` (316 MB, **não baixado**) | ANEEL | 2020–2026 | Compensações por conjunto e mês |
| `..._interrupcoes-energia-eletrica-2024/2025/2026.zip` (256 + 411 + 265 MB, **não baixado**) | ANEEL | 2024–2026 | **Melhor base para o prior e o backtest**: uma linha por interrupção, com causa |
| `..._ocorrencias-emergenciais-...-2024/2025/2026.zip` (~352 MB cada, **não baixado**) | ANEEL | 2024–2026 | Contexto; o dicionário muda em jan/2026 |
| `datasetBuildersDay_aneel_*.pdf` | ANEEL | — | Dicionários (mapear o código de causa para as 7 categorias) |
| `datasetBuildersDay_datario_limite-bairros.geojson` | data.rio | — | Polígonos de bairro |
| `dados-hackathon_alertario_estacoes.geojson` | Alerta Rio | — | 33 estações; **Laranjeiras = código 31** (R. Cardoso Júnior, 479) |
| `dados-hackathon_alertario_pluviometricos_2026_laranjeiras.zip` (só a estação 31) | Alerta Rio | jan–nov/2026 | Chuva a cada 5 min (`buscar_chuva`) |
| `dados-hackathon_alertario_meteorologicos_2026_vidigal-jardimbotanico.zip` (só Vidigal e Jardim Botânico) | Alerta Rio | jan–nov/2026 | Vento (`VelVento`, km/h) e temperatura (`buscar_vento`) |
| `dados-hackathon_light_manutencao-programada.csv` (3.500 registros; 3 em Laranjeiras) | Light | jan–nov/2026 | `consultar_manutencao_programada`; há uma data com ano 2240 (erro de digitação) |
| `datasetBuildersDay_1746_poda-arvore_zonasul_2024-2026.csv` (13.358 linhas) | 1746 via BigQuery (data.rio) | 2024–2026, 18 bairros | `buscar_chamados_1746`, ajuste rₜ do prior e poda pedida antes da queda (dossiê) |
| `jurisprudencia.csv` + `jurisprudencia.md` (13 decisões) | TJRJ, TJGO (LegJur e páginas públicas, lidas uma a uma, sem scraping) | 2017–2026 | `buscar_casos_semelhantes` (recorte em `/data`); limites em `jurisprudencia.md`; no repo pelo PR #1 |

Formatos: ANEEL com `;`, vírgula decimal e BOM UTF-8. Alerta Rio em `.txt` latin-1, colunas separadas por espaços, 5 linhas de cabeçalho, "ND" = sem dado. Manutenção: `data` em UTC e `timerange` em texto ("Das 10:00 às 17:00"). 1746: colunas `id_chamado`, `data_inicio`, `data_fim`, `categoria`, `tipo`, `subtipo`, `status`, `bairro`, `latitude`, `longitude`, `nome_unidade_organizacional`, `reclamacoes`. A consulta de procedência do 1746 (filtro por subtipo "poda" ou "árvore" nos 18 bairros, 2024–2026) está registrada no README original do dataset.

## O que faltou

- **INMET**: portal e cópia do data.rio fora do ar ou 403. **Não citar o INMET** em lugar nenhum. O vento vem do Alerta Rio.
- **Descargas atmosféricas (INPE/ELAT)**: "500 Proxy Error". `buscar_descargas_atmosfericas` devolve `erro: indisponivel` e o sinal vira `sem_dado`.
- **Inventário arbóreo**: não existe no data.rio.

> **Status (28/11, 11h30):** baixados o 1746, a manutenção da Light, as estações, os atributos dos conjuntos, um dicionário da ANEEL, o limite de bairros e o Alerta Rio de 2026 (Laranjeiras, Vidigal e Jardim Botânico). Faltam os arquivos da ANEEL de interrupções e de limites de DEC/FEC; ver `Legacy/dataset/README.md`.

## Achado principal: em 29/07/2026 não choveu, só ventou (conferido nos arquivos brutos em 28/11)

**Conferido nos arquivos brutos em 28/11, 11h30:** em 29/07/2026 o vento máximo no Vidigal foi **60,4 km/h às 16h45** (direção 218°; o segundo pico foi 57,5 km/h às 23h15), e a chuva somou **0,0 mm** no Vidigal, no Jardim Botânico e na estação Laranjeiras (287 leituras de 5 min, 5 sem dado). O anemômetro do Jardim Botânico ficou **sem dado (ND) o dia inteiro**. Os números da especificação estão certos.

- Chuva: **0,0 mm** em todas as estações.
- Vento máximo: **60,4 km/h no Vidigal às 16h45** (referência da Zona Sul). Guaratiba e São Cristóvão não foram baixados. O **Jardim Botânico estava sem dado** de vento (ND).
- No motor: `chuva_forte = 0`, `vento_forte = 1` pela estação Vidigal. Os exemplos antigos (22 mm/h, 68 km/h, confiança 0,72) estão superados.

## Conjuntos da Light na Zona Sul

Os nomes são de subestações, não de bairros, e a distribuidora aparece como `LIGHT SESA`. Não existe conjunto "Laranjeiras": os candidatos são **15078 SAMARITANO AEREO URBANO** e **15022 HUMAITA AEREO** (palpite pela geografia, a confirmar). Outros: 15067/15064 Botafogo, 15012 Copacabana, 15050/15041 Leme, 15077/15075 Posto Seis, 15059 Humaitá subterrâneo, 15071 Jardim Botânico aéreo, 14992 Leblon, 15076 Samaritano subterrâneo, 15053/15079 São Conrado.

## Snapshot da demo em `/data` (Plácido, até 11h30)

1. Alerta Rio de 29/07/2026: estação Laranjeiras (31) para chuva e Vidigal para vento, nas horas do cenário.
2. 1746: chamados de árvore em Laranjeiras de 29/07/2026. **Conferir se há chamado real perto do trafo-lrj-07**; se não houver, o chamado a 300 m segue rotulado "simulado".
3. Agenda de manutenção de Laranjeiras do dia (esperado: nenhuma janela).
4. Campo `tipo_rede` por região (Laranjeiras = aérea).
5. Lista fixa de ruas de Laranjeiras com coordenada (para o endereço digitado).
6. (Removido pela regra oficial: nenhuma resposta do LLM é gravada para aparecer como ao vivo.) Todo recorte desta lista é feito a partir das 10h, com commit, porque dado tratado antes do evento fica de fora.

## Backtest (P1, Plácido + Samuel)

- Casos narrados: vendaval de 29/07/2026 (árvore e vento, rede aérea), Copacabana e Leme em jan/2026 (subterrânea), Laranjeiras em out/2025 (quedas repetidas).
- Gabarito: causa nas interrupções da ANEEL (rótulo ruidoso) e notícias.
- Sinais calibráveis com histórico: v, c, q e a. Os sinais p, s, i e b dependem dos sensores e ficam `sem_dado` no histórico (s pode ser aproximado por interrupções do mesmo conjunto em 2 min).
- Divisão temporal: calibrar em 2024–2025, testar em 2026.
- Métricas: acerto top-1 (a do pitch), Brier, log-loss, curva de confiabilidade. O motor tem de bater "só o prior" e "a causa mais frequente do conjunto".
- O que cabe no dia: o caso do vendaval com os dados reais. A calibração completa fica como próximo passo no README. **Nunca inventar acerto**: se não rodar, o slide diz "rodando no evento".

## Números do README (Plácido, até 15h)

Todos os números da tabela de `01-problema.md`, cada um com link para a fonte, mais o resultado do backtest (se houver) e a seção "Real vs. simulado".
