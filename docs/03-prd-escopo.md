# 03 · PRD e escopo da entrega

> **PIVÔ (28/11, 11h50), já incorporado nas tabelas abaixo:** o cliente é o condomínio; o build termina em dossiê, casos semelhantes, ação conjunta e escada de reclamação; o centro de operações da concessionária saiu. Resumo em `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** todo Claude, antes de propor ou construir qualquer coisa. O escopo está **congelado desde 27/11/2026 às 23h45**. Nada entra sem o time concordar no evento, e Claude não sugere funcionalidade nova.

Fonte: PRD (https://claude.ai/artifact/5oJHitvGzSZpZDPG6Z9DVM), seção "Versão final", corrigida pelas decisões fechadas do `readmefirst.md`. O corpo do PRD abaixo da "Versão final" está desatualizado em vários pontos (veja "Onde o PRD antigo diverge").

> O escopo abaixo é o do **build**. O produto completo, com o que é mostrado e documentado, está em `00-escopo-completo.md`.

## Nunca cortar (o núcleo da demo)

Queda simulada → agente → relatório → **dossiê do prejuízo** → **ação conjunta**, mais a página "Estou sem luz", o deploy público e o README.

## Dentro (P0)

| # | Item | Dono | Spec |
|---|---|---|---|
| 1 | Simulador: 7 trechos × 9 pontos em Laranjeiras, cada um com `trecho_id`, heartbeat e `last_gasp`; cenários "vendaval", "oscilação" e "queda de um prédio só"; botão "derrubar trecho X" | Samuel | `04`, `07` §3.3 |
| 2 | Notebook-sensor: página `/sensor` com `navigator.getBattery()` (tirar o carregador = `last_gasp`; recolocar = `energia_voltou`). **Primeiro corte** | Samuel (endpoint) + Luiz (página); Ichiro testa às 10h30 | `07` §6.4 |
| 3 | Agrupador: raio de 500 m e janela de 2 min (a ajustar); rede vs. local | Samuel | `04` |
| 4 | Agente: ferramentas, motor de causa, relatório | Ichiro (prompt, orquestração) + Samuel (motor e ferramentas) | `05`, `06` |
| 5 | Relatório de ocorrência: local, início, abrangência, causa e evidências, gravidade, autonomia restante, ação recomendada | Agente + Luiz (tela) | `06`, `07` §4 |
| 6 | Aviso como trilha de prova: `POST /ocorrencias` para a API mockada da concessionária (devolve o protocolo) e pedido mock à Comlurb quando `arvore` | Samuel | `04`, `13` §4 |
| 7 | Mapa ao vivo: pontos por status, polígono, relatos como pontos humanos, chamado 1746 (simulado) | Luiz | `07` §3 |
| 8 | **Tela Dossiê** (medido, danos do síndico, selo, casos semelhantes) e **tela Ação conjunta** (prédios do incidente, adesão com um toque, dossiê conjunto); **escada de reclamação** no relatório; rotas v1.3 | Luiz (telas) + Samuel (rotas) + Ichiro (ferramentas `montar_dossie`, `propor_acao_conjunta`, `preparar_pedido_ressarcimento`) | `07` §5, `13` |
| 8b | **Casos semelhantes:** 3 a 5 decisões públicas reais coletadas à mão em `/data`, ou placeholder "exemplo"; ferramenta `buscar_casos_semelhantes` | Plácido (amostra) + Ichiro (ferramenta) + Samuel (rota) | `13` §3 |
| 9 | Página "Estou sem luz": um toque, GPS, endereço se negar, nunca IP, um relato por aparelho por ocorrência, LGPD | Luiz (tela) + Samuel (rota) | `07` §6 |
| 10 | Deploy público (Render ou Railway) com o agente ao vivo; snapshot das fontes em `/data` | Samuel + Ichiro | `04` §7, `readmefirst` §2 |

## Dentro (P1, só se o P0 estiver verde às 14h)

- Backtest do vendaval de 29/07/2026 (Plácido + Samuel). Se não rodar no código, vira resultado escrito no README ou some.
- Raciocínio do agente ao vivo (6 passos), caixa de confirmação do síndico, painel "Aprendizado do agente".
- Confirmação da queda pelo síndico (`02`, "Confirmação da queda pelo síndico"): uma mensagem por prédio, **simulada e rotulada** na tela, com o botão "confirma" e o link "Estou sem luz" para o grupo dos moradores. Sem resposta em alguns minutos, o fluxo segue com sensor e site. A integração real com o WhatsApp fica fora (exige verificação da Meta). Relatório pronto para os canais atuais.

## Fora do build (só README e slide, como visão)

Toda a **prevenção**: mapa e camada de risco, pedido de poda priorizado, alerta de desgaste, modelador de bateria. O **centro de operações da concessionária** (fila priorizada, SLA visual, "Despachar equipe", KPIs, mapa de calor, trechos recorrentes, saúde dos sensores), que saiu no pivô; se já houver uma lista simples de ocorrências recebidas, ela fica, sem mais tempo gasto. Parecer jurídico, petição e envio real dos pedidos administrativos. Também: integração real com concessionária ou Comlurb, hardware real (ESP32), 4G ou LoRa de verdade, login, cobrança, multi-tenant, app mobile, previsão com modelo treinado, pedido formal à ANEEL, detecção de "energia limpa", compensação automática na fatura (resposta de reserva para a banca).

## Ordem de corte se atrasar (o primeiro sai primeiro)

1. Notebook-sensor (fica o botão "Derrubar trafo-lrj-07", que manda o mesmo evento).
2. Backtest ao vivo (vira resultado no README).
3. Painel "Aprendizado do agente", depois a pergunta de causa no celular e o mini mapa, depois as animações de entrada (cortes do front).
4. Casos semelhantes viram o placeholder "exemplo".
5. Pedido à Comlurb (fica só a concessionária; o chamado 1746 continua como evidência).

**Dossiê e ação conjunta não saem.**

## Requisitos não funcionais

- Do `last_gasp` ao relatório em menos de 60 s na demo (meta).
- Toda causa com evidências e confiança; o agente diz "desconhecida" quando faltam dados.
- Dados de clima e 1746 em cache local; demo determinística (seed fixa).
- Dado de saúde é só uma contagem de moradores com equipamento médico, com consentimento (LGPD). Nenhum dado pessoal sai na ocorrência.
- Tudo o que é mock ou simulado aparece rotulado na tela e no texto.

## Métricas

| Métrica | Meta |
|---|---|
| Tempo da queda ao relatório | Menos de 60 s na demo |
| Acerto da causa (top-1) | Medido no backtest e, depois, contra a causa confirmada |
| Prédios pagantes | 5 a 10 num piloto em Laranjeiras (estimativa) |
| Pedidos de ressarcimento enviados com o dossiê | Pelo menos 1 no piloto |
| Ações conjuntas formadas (2 ou mais prédios) | Pelo menos 1 no piloto |

## Onde o PRD antigo diverge (não seguir o corpo do PRD nestes pontos)

| O PRD antigo diz | O que vale |
|---|---|
| Vento do INMET (Versão final, RF04, sandbox, partida a frio) | Vento e chuva do Alerta Rio. Não citar o INMET |
| Modelador de bateria e camada de risco dentro do MVP | Fora do build; prevenção só no README e no slide |
| Morador recebe "previsão de volta" | Só previsão oficial; senão "ainda não informada" |
| ESP32 real desejável | Não haverá sensor real; notebook-sensor ou botão |
| "Fase 1 / fase 2" nas personas e no modelo | Pode existir nos docs internos, nunca no pitch |
| Assinatura de R$50 a R$200/mês e sensor de R$100 a R$500 por prédio | Ticket de referência R$100/mês, sensor em comodato incluído na assinatura (decidido em 28/11); ticket de R$100 a R$300/mês por faixa de kWh da área comum e estrutura de internet (28/11, tarde; substitui o R$/m²; ver `10`) |
| Agente cruzando "Alerta Rio, INMET e 1746" e "estimando a causa" | O motor calcula; o LLM orquestra e explica |
| Painel da concessionária no núcleo da demo; concessionária como cliente futuro | Pivô de 28/11: o centro de operações saiu; a concessionária é destinatária; o núcleo termina no dossiê e na ação conjunta (`13`) |
