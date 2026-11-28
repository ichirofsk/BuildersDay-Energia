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
