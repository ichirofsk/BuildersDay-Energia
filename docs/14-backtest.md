# Backtest do motor de causa (dados reais, sem simulação)

Gerado por `backend/backtest.py` em 28/11/2026 15:48. Tabela do motor: v0, estimativa inicial (sem calibração).

## 1. Vendaval de 29/07/2026, 17h, Laranjeiras (rede aérea)

Gabarito: **árvore** (346 árvores derrubadas; Agência Brasil). É rótulo de notícia, não a causa declarada na ANEEL, que não foi baixada.

| Sinal | Valor | Medida | Fonte |
|---|---|---|---|
| vento_forte | 1 | 60,4 km/h | Alerta Rio, estação Vidigal |
| chuva_forte | 0 | 0,0 mm/h | Alerta Rio, estação Laranjeiras |
| calor_pico | 0 | 34,0 °C às 17:00 | Alerta Rio |
| chamado_1746 | 0 | nenhum chamado no raio | 1746 (data.rio) |
| pico_tensao, simultaneidade, instabilidade_previa, tensao_baixa | sem_dado | dependem do sensor, que não existe no histórico | — |

| Método | Causa mais provável | Acertou? |
|---|---|---|
| Motor (prior neutro + sinais reais) | arvore (44,1%; reportado 44,1%; decisão `investigar`) | sim |
| Baseline: só o prior | arvore (30,0%) | sim |
| Baseline: causa mais frequente (rede aérea) | arvore | sim |

Os três acertam o topo, então um caso só não separa o motor dos baselines. O motor sobe árvore de 30,0% (prior) para 44,1% com o vento medido, mas **não cruza o limiar de 50%**: só com dados públicos, o motor manda investigar.

Posterior completa: arvore 44,1%, raio 7,9%, poste_caido 17,8%, desgaste 15,8%, sobrecarga 0,7%, agua_camara 0,2%, desconhecida 13,5%

**E com o sensor?** Repetindo o mesmo caso e acrescentando só a simultaneidade entre trechos (o sinal que o sensor âncora mede; aqui ele é **simulado**, porque não havia sensor em 29/07), árvore vai a 65,3% e a decisão vira `acionar`. O sensor é o que transforma a suspeita em prova suficiente para acionar.

## 2. Varredura de controle: 331 dias de 2026, às 17h, no ponto do trafo-lrj-07

Pergunta: se caísse a luz nesse instante, o que o motor diria só com os dados públicos? Não há gabarito; isto mede quando o motor se compromete, não o acerto.

- Dias com vento forte (≥ 50 km/h no Vidigal nas 2 h antes): **1**; sem dado de vento: 0.
- Dias com chamado real de árvore no 1746 a até 500 m (6 h antes a 2 h depois): **53**.
- Dias em que o motor decidiria `acionar`: **0** de 331 (0 com árvore no topo).
- Causa no topo: desgaste 274, arvore 54, raio 3.

| Dia | Vento | Sinais (v, c, q, a) | Topo | Posterior | Decisão |
|---|---|---|---|---|---|
| — | — | — | — | — | nenhum dia acionaria |

## 3. O que não rodou e por quê

- **Copacabana e Leme, jan/2026 (subterrânea):** sem gabarito no repo: a causa viria das interrupções da ANEEL, que não foram baixadas; sem horário exato do início; e o motor só tem cadastro de trechos aéreos de Laranjeiras.
- **Laranjeiras, out/2025 (quedas repetidas):** sem dado de clima: os arquivos do Alerta Rio no repo cobrem só jan–nov/2026.

## 4. Limites

- Um caso com gabarito não é métrica de acerto. A métrica de verdade (top-1, Brier, log-loss, curva de confiabilidade, treino 2024–2025 e teste 2026) precisa das interrupções da ANEEL, que não foram baixadas. É o próximo passo.
- O gabarito do vendaval vem de notícia, não da causa registrada caso a caso.
- A tabela θ e o prior são estimativa inicial (`v0`), não calibrados.
- Os sinais de sensor ficam sem dado no histórico, então o backtest testa só v, c, q e a.
- O vento de referência é o do Vidigal; o anemômetro do Jardim Botânico estava sem dado em 29/07.
