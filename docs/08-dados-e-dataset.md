# 08 · Dados e dataset

**Para quem é este arquivo:** o Claude do Plácido (dados, backtest e números) e o do Samuel (ferramentas de contexto e snapshot). Fonte: `Legacy/dataset/README.md`, revisado. A explicação detalhada de cada base (o que é, colunas, uso por peça, lacunas) está em `Legacy/dataset/dataset.md`.

## Onde estão os arquivos

Baixados em 28/11/2026, entre 1h e 1h40, pelo Chrome do Ichiro. **Ficam em `Legacy/dataset/`** (copiados do Downloads do notebook do Ichiro), com prefixo `dados-hackathon_` ou `datasetBuildersDay_`. Levar ao repositório só os recortes feitos no dia, em `/data` (os ZIPs da ANEEL passam de 1 GB e não vão para o git).

Não existe código de limpeza: os dados estão brutos. Qualquer leitura, filtro ou recorte é escrito no evento, a partir das 10h.

## Inventário

| Arquivo | Fonte | Período | Uso |
|---|---|---|---|
| `dados-hackathon_aneel_limites-DEC-FEC_LIGHT.csv` (11.324 linhas) | ANEEL | 1990+ | Contexto (`consultar_dec_fec`) |
| `dados-hackathon_aneel_atributos-conjuntos_LIGHT.csv` (24.735 linhas) | ANEEL | 2008+ | Contexto |
| `..._indicadores-continuidade-coletivos-2020-2029.zip` (146 MB) | ANEEL | 2020–2026, Brasil | DEC/FEC apurados; filtrar `SigAgente == 'LIGHT SESA'` |
| `..._compensacao-2020-2029.zip` (316 MB) | ANEEL | 2020–2026 | Compensações por conjunto e mês |
| `..._interrupcoes-energia-eletrica-2024/2025/2026.zip` (256 + 411 + 265 MB) | ANEEL | 2024–2026 | **Melhor base para o prior e o backtest**: uma linha por interrupção, com causa |
| `..._ocorrencias-emergenciais-...-2024/2025/2026.zip` (~352 MB cada) | ANEEL | 2024–2026 | Contexto; o dicionário muda em jan/2026 |
| `datasetBuildersDay_aneel_*.pdf` | ANEEL | — | Dicionários (mapear o código de causa para as 7 categorias) |
| `datasetBuildersDay_datario_limite-bairros.geojson` | data.rio | — | Polígonos de bairro |
| `dados-hackathon_alertario_estacoes.geojson` | Alerta Rio | — | 33 estações; **Laranjeiras = código 31** (R. Cardoso Júnior, 479) |
| `dados-hackathon_alertario_pluviometricos_2025/2026_33estacoes.zip` | Alerta Rio | 2025 e jan–nov/2026 | Chuva a cada 15 min (`buscar_chuva`) |
| `dados-hackathon_alertario_meteorologicos_2025/2026_8estacoes.zip` | Alerta Rio | 2025 e jan–nov/2026 | Vento (`VelVento`, km/h) e temperatura (`buscar_vento`) |
| `dados-hackathon_light_manutencao-programada.csv` (3.500 registros; 3 em Laranjeiras) | Light | jan–nov/2026 | `consultar_manutencao_programada`; há uma data com ano 2240 (erro de digitação) |
| `bquxjob_*.csv` → renomear para `datasetBuildersDay_1746_poda-arvore_zonasul_2024-2026.csv` (13.358 linhas) | 1746 via BigQuery (data.rio) | 2024–2026, 18 bairros | `buscar_chamados_1746` e ajuste rₜ do prior |

Formatos: ANEEL com `;`, vírgula decimal e BOM UTF-8. Alerta Rio em `.txt` latin-1, colunas separadas por espaços, 5 linhas de cabeçalho, "ND" = sem dado. Manutenção: `data` em UTC e `timerange` em texto ("Das 10:00 às 17:00"). 1746: colunas `id_chamado`, `data_inicio`, `data_fim`, `categoria`, `tipo`, `subtipo`, `status`, `bairro`, `latitude`, `longitude`, `nome_unidade_organizacional`, `reclamacoes`. A consulta de procedência do 1746 (filtro por subtipo "poda" ou "árvore" nos 18 bairros, 2024–2026) está registrada no README original do dataset.

## O que faltou

- **INMET**: portal e cópia do data.rio fora do ar ou 403. **Não citar o INMET** em lugar nenhum. O vento vem do Alerta Rio.
- **Descargas atmosféricas (INPE/ELAT)**: "500 Proxy Error". `buscar_descargas_atmosfericas` devolve `erro: indisponivel` e o sinal vira `sem_dado`.
- **Inventário arbóreo**: não existe no data.rio.

> **Atenção (28/11, 11h15):** só 5 arquivos foram salvos (1746, manutenção da Light, estações do Alerta Rio, atributos dos conjuntos e um dicionário da ANEEL). O resto da tabela acima está **não baixado**; ver o status em `Legacy/dataset/README.md` e baixar hoje, começando pelos meteorológicos e pluviométricos de 2026 do Alerta Rio, as interrupções da ANEEL e os limites de DEC/FEC. O limite de bairros já foi baixado (28/11, 11h20).

## Achado principal: em 29/07/2026 não choveu, só ventou (a conferir no download de hoje)

- Chuva: **0,0 mm** em todas as estações.
- Vento máximo: **60,4 km/h no Vidigal** (referência da Zona Sul), 64,2 km/h em Guaratiba, 43 km/h em São Cristóvão. O **Jardim Botânico estava sem dado** de vento (ND).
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
