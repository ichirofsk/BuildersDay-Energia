# 14 · Treino do motor de causa com dados reais (28/11/2026)

Escrito no evento, na branch `feat/treino-motor`. Troca as **[estimativas iniciais]** do motor (`v0`) por números medidos, seguindo o plano do `05b` §7. O motor continua o mesmo (regras R1–R5, Naive Bayes, contagens Dirichlet); mudaram os números que ele usa.

## O que foi feito

| Passo | Arquivo | O que faz |
|---|---|---|
| 1 | `treino/preparar_eventos.py` | Lê as interrupções da ANEEL 2024–2026 (parquet, ~960 MB, fora do git), filtra Light + Zona Sul + não programadas + 5 ou mais consumidores, mapeia a causa registrada para as 7 causas do motor → `data/treino/eventos_light_zonasul.csv` |
| 2 | `treino/sinais_historicos.py` | Reconstrói, para cada queda, os sinais que o agente teria: vento e temperatura (Alerta Rio, Vidigal/Jardim Botânico), chuva (Laranjeiras), chamados de árvore caída no 1746 e quedas simultâneas |
| 3 | `treino/treinar_motor.py` | Ajusta prior, θ, limiares, k, γ, β e τ; avalia; grava `backend/app/motor_calibrado.json` e `data/treino/relatorio_treino.json` |
| 4 | `backend/app/motor.py`, `contexto.py` | O motor carrega o JSON calibrado (ou a v0 com `MOTOR_VERSAO=v0`); as ferramentas de contexto usam os limiares calibrados |

Para refazer: `uv venv .venv-treino && uv pip install --python .venv-treino/bin/python pandas pyarrow`, baixar os parquets (links em `dataset/README.md`) para `dataset/aneel_brutos/` e rodar os dois scripts.

## Dados

- **36.707** interrupções da Light na Zona Sul (2024 a set/2026); **11.380** rotuladas para o treino (quedas de rede não programadas com causa dentro da taxonomia).
- 2024–2025 (8.002 quedas): prior por tipo de rede e histórico por conjunto.
- 2026 (3.378 quedas, jan–mar e mai–set; abr e out–nov ainda não publicados): θ, limiares e parâmetros. O clima do Alerta Rio no repositório só cobre 2026.
- Rótulos em 2026: desgaste 2.296 · árvore 544 · desconhecida 500 · raio 25 · poste caído 7 · sobrecarga 5 · água na câmara 1.

## Como foi validado

Um mês de fora por vez: o modelo que prevê o mês M foi ajustado sem o mês M. O corte "jan–jun treina, jul–set testa" também foi medido e é pior, porque as quedas por árvore com vento forte são de inverno e o modelo não as vê no treino (resultado abaixo, para comparação).

## Resultado (2026, fora do mês, 3.378 quedas)

| Modelo | Acerto top-1 | Log-loss | Brier | ECE |
|---|---|---|---|---|
| **Motor calibrado (v1)** | 68,0% | **0,880** | **0,463** | 0,037 |
| Só o prior | 68,0% | 0,909 | 0,483 | 0,029 |
| Sempre a causa mais frequente | 68,0% | 0,929 | 0,502 | 0,115 |
| Motor v0 (tabela à mão) | 65,5% | 1,305 | 0,633 | 0,248 |
| Corte estrito jan–jun → jul–set | 55,7% | 1,098 | 0,598 | 0,116 |

- **Contra a v0:** log-loss 33% menor e erro de calibração 7 vezes menor. As porcentagens agora são honestas: quando o motor diz 80–90%, acerta 82%; quando diz 70–80%, acerta 72%.
- **Contra as linhas de base:** ganha em log-loss e Brier, empata no acerto top-1. O top-1 empata porque 68% das quedas são registradas como "falha de material ou equipamento" (desgaste), e com só os sinais públicos o motor quase sempre aposta nela.

## Parâmetros escolhidos

| Parâmetro | v0 | Calibrado | Leitura |
|---|---|---|---|
| Vento forte | ≥ 50 km/h | **≥ 40 km/h** | |
| Chuva forte | ≥ 15 mm/h | **≥ 5 mm/h** | |
| Calor | ≥ 32 °C, 18h–22h | ≥ 32 °C, 18h–22h | pouco informativo |
| Janela do 1746 | 6 h antes a 2 h depois | **6 h antes a 6 h depois**, só "Retirada de árvore caída" | o chamado costuma ser aberto depois da queda |
| k (força do prior) | 10 | **50** | o histórico por conjunto pouco acrescenta ao tipo de rede |
| γ (ajuste do 1746 no prior) | 0,5 | **0** | a densidade de chamados por bairro não mudou a mistura de causas |
| β (temperatura) | 1 | **0,5** | os sinais são correlacionados (tempestade liga vento, 1746 e simultaneidade juntos) |
| τ (teto sem confirmação) | 0,85 | **0,83** | acerto observado quando o motor diz 80% ou mais |

Prior da rede aérea (2024–2025): desgaste 67,9% · árvore 16,1% · desconhecida 14,9% · o resto abaixo de 1%.

O que cada sinal diz (θ em 2026): vento forte aparece em **23%** das quedas por árvore contra **2,4%** das por desgaste (razão ~9,5); chamado de árvore caída no 1746 em **28%** contra **7,9%** (~3,6); quedas simultâneas em **18%** contra **5,9%** (~3,1).

## No cenário da demo

Com os sinais da queda simulada (vento, 1746 e simultaneidade ligados; sensor sem instabilidade antes do corte): **árvore 74,6%, decisão acionar**, motivos vento (×5,8) e 1746 (×3,1). Sem vento e sem 1746, a decisão vira **investigar**. Com instabilidade e tensão baixa no sensor antes do corte, **desgaste 94%**.

## Limitações (dizer na banca, se perguntarem)

1. **O gabarito é a causa que a Light registrou**, não uma causa confirmada em campo. "Falha de material ou equipamento" e causa não classificada ou não identificada somam 83% dos registros de 2026.
2. **No vendaval de 29/07, só com os dados públicos, o motor dá árvore 24% em média** nas 90 quedas de rede daquela tarde (86 registradas pela Light como vento ou árvore). A distribuidora também registrou "falha de equipamento" no mesmo dia e na mesma hora; o histórico público não separa as duas.
3. **É exatamente o que o sensor resolve.** Os sinais que separam desgaste de árvore (instabilidade e tensão baixa antes do corte, pico de tensão) só existem com o sensor do trecho, e não estão em nenhuma base pública. Por isso eles mantêm o θ da v0 até haver quedas medidas e confirmadas; cada confirmação soma na contagem do trecho (camada Dirichlet).
4. "Meio Ambiente / Vento" foi mapeado para árvore. Os bairros de cada conjunto e o tipo de rede de COPACABANA e LEBLON são aproximações.
5. Raio, poste caído, sobrecarga e água na câmara têm poucos casos (1 a 25); o θ delas é quase só a suavização de Laplace.

**Frase para o pitch:** "Calibramos o motor com 11 mil quedas reais da Light registradas na ANEEL. As porcentagens ficaram honestas, e o que os dados públicos não conseguem separar, árvore de desgaste, é justamente o que o nosso sensor mede."

## v1.1 (28/11, tarde): quedas agrupadas por evento e a pergunta "foi árvore?"

### Item 3: uma tempestade conta como um evento, não como 90 linhas
Quedas de rede não programadas que começam encadeadas em até 10 minutos na Zona Sul formam um evento. As 11.380 quedas rotuladas viram 6.277 eventos (2026: 3.378 quedas em 1.778 eventos; o maior tem 49 quedas). Cada queda pesa 1 ÷ (quedas do seu evento), na avaliação e no ajuste. Comparado fora do mês, o ajuste ponderado ganhou do ajuste sem peso em log-loss (0,802 contra 0,814), Brier (0,412 contra 0,416), ECE (0,025 contra 0,032) e na sensibilidade para árvore (52% contra 39%), e empatou na AUC (0,603 contra 0,600).

| Modelo (2026, fora do mês, cada evento pesa 1) | Acerto top-1 | Log-loss | Brier | ECE |
|---|---|---|---|---|
| **Motor v1.1** | 73,3% | **0,802** | **0,412** | 0,025 |
| Só o prior | 73,5% | 0,815 | 0,421 | 0,021 |
| Sempre a causa mais frequente | 73,5% | 0,834 | 0,434 | 0,006 |
| Motor v0 (tabela à mão) | 71,4% | 1,241 | 0,612 | 0,302 |

O acerto top-1 sobe de 68% para 73% só porque a conta mudou (dias de tempestade deixam de dominar); o motor continua empatando com o prior nesse número. A versão v1 anterior aparece no relatório com 0,794, mas é otimista: o θ dela foi ajustado com 2026 inteiro e avaliado nos mesmos meses.

### Item 4: "foi árvore?" na rede aérea (a pergunta do produto)
| Modelo (rede aérea, por evento) | AUC | Regra do motor (árvore é a 1ª e ≥ 50%) | Melhor limiar de p(árvore) |
|---|---|---|---|
| **Motor v1.1** | **0,603** | sensibilidade 0,1% | p ≥ 0,15: sensibilidade **52%**, precisão **24%** (F1 0,33) |
| Só o prior | 0,543 | 0% | p ≥ 0,15: 36% e 23% (F1 0,28) |
| Motor v0 | 0,549 | 3,7% (precisão 68%) | p ≥ 0,15: 20% e 29% (F1 0,23) |

Taxa base de árvore na rede aérea: 15,7% dos eventos. Leitura: os dados públicos dão um sinal real mas fraco (AUC 0,60; 0,5 seria sorteio). Com a regra de decisão de hoje (≥ 50%), o motor quase nunca diz "árvore" só com dados públicos. Um alerta de "árvore provável" a partir de p ≥ 0,15 pegaria cerca de metade das quedas por árvore, com 1 acerto a cada 4 alertas. A decisão de acionar continua em 50%; a separação forte vem do sensor (cenário da demo: árvore 60%, decisão acionar; com instabilidade antes do corte, desgaste 95%).

## v1.2 (28/11, tarde): item 2, clima de 2024 e 2025

Baixados pelo formulário de exportação do Alerta Rio (websempre.rio.rj.gov.br), com autorização do time: Vidigal e Jardim Botânico (meteorológicas) e Laranjeiras (pluviométrica), 2024 e 2025, 12 meses cada, em `dataset/alertario_brutos/` (fora do git). Com isso o θ passa a usar as quedas de 2024–2026 (antes só 2026). O prior continua de 2024–2025 e a avaliação continua em 2026, um mês de fora por vez.

| Fora do mês, 2026, cada evento pesa 1 | Log-loss | Brier | ECE | AUC árvore (aérea) | Melhor limiar (p ≥ 0,15) |
|---|---|---|---|---|---|
| **v1.2 (θ com 2024–2026)** | **0,801** | **0,411** | 0,031 | **0,613** | sensibilidade **55%**, precisão 25% (F1 0,34) |
| v1.1 (θ só com 2026) | 0,802 | 0,412 | 0,025 | 0,603 | 52%, 24% (F1 0,33) |
| Só o prior | 0,815 | 0,421 | 0,021 | 0,543 | 36%, 23% (F1 0,28) |

Leitura: com três anos, a pergunta "foi árvore?" melhora um pouco (AUC 0,603 → 0,613) e a calibração piora um pouco (ECE 0,025 → 0,031); o log-loss empata. Os novos limiares escolhidos: vento ≥ 30 km/h, chuva ≥ 5 mm/h, β = 0,75.

O que os três anos mostram sobre cada sinal (θ árvore × θ desgaste): vento forte 18% × 7,5%; chuva forte 14% × 5,8%; chamado de árvore caída no 1746 14% × 5,2%; quedas simultâneas 4,0% × 3,2% (quase sem informação com mais dados).

**Atenção para a demo:** o cenário da demo continua em árvore → acionar, mas com margem menor: árvore 54,7% (v1.1: 60%). Se algum sinal do cenário mudar (por exemplo, o 1746 vier 0), a decisão vira "investigar". Com instabilidade antes do corte, desgaste 97%.

## v1.3 (28/11, tarde): localização pela BDGD da Light

Base geográfica da distribuidora (BDGD Light, base 31/12/2025, ANEEL, 1,14 GB, fora do git em `dataset/bdgd_brutos/`), lida com `treino/preparar_bdgd.py`. Cada interrupção é ligada ao seu alimentador (2026: pelo código `CTMT.COD_ID`, 79% das quedas; 2024–2025: pelo nome `CTMT.NOME`, 37–40%), e o sinal do 1746 passa a contar os chamados de árvore caída perto dos trechos de média tensão (`SSDMT`) daquele alimentador. Sem ligação, o sinal continua pelos bairros do conjunto.

| 1746 contado… (fora do mês, 2026, por evento) | Log-loss | Brier | AUC "foi árvore?" |
|---|---|---|---|
| Pelos bairros do conjunto (v1.2) | 0,801 | 0,411 | 0,613 |
| A até 500 m da rede do alimentador | 0,805 | 0,413 | 0,599 |
| A até 1.000 m da rede | 0,803 | 0,413 | 0,612 |
| **A até 2.000 m da rede (v1.3)** | **0,798** | **0,410** | **0,626** |

Leitura honesta: a localização exata **não melhorou** o motor. Com 500 m ficou um pouco pior; o melhor raio é 2.000 m, que já é escala de bairro, e o ganho sobre a v1.2 está na faixa do ruído. O chamado de árvore no 1746 funciona como sinal de "dia de árvore caindo na região", não de "árvore sobre este cabo" (o chamado costuma ser aberto horas depois e no endereço da árvore, não do cabo; a janela escolhida passou a ser de 6 h antes a 12 h depois).

Efeito no produto: a ferramenta `buscar_chamados_1746` passa a usar o mesmo raio do treino (2.000 m). No cenário da demo ela agora encontra 5 chamados **reais** de árvore caída em 29/07/2026 perto do trecho, além do chamado simulado; a demo deixa de depender só do simulado. Decisão da demo: árvore 53,8%, acionar.

O que sobra para subir a precisão de verdade é o que não está em base pública: os sinais do sensor antes do corte e as confirmações de causa no local.
