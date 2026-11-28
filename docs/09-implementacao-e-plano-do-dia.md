# 09 · Implementação e plano do dia (sáb 28/11/2026)

> **PIVÔ (28/11, 11h50), já incorporado:** a integração das 13h–14h termina no dossiê e na ação conjunta, não no painel da concessionária. Agenda por pessoa em `passo-a-passo.md`; resumo do pivô em `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** os quatro, e o Claude de cada um, para saber o que construir em que ordem, quando integrar e o que cortar. Base: Roteiro do hackathon, corrigido (sem camada de risco, sem INMET, sem modelador) e ajustado às regras oficiais do evento.

**Regras oficiais (prevalecem; `readmefirst.md` §2):** repositório criado e primeiro commit depois das 10h; código, prompts, dados tratados e protótipos feitos antes ficam de fora; **deploy público obrigatório** (só localhost desclassifica); agente ao vivo, sem resultado fixo apresentado como ao vivo; **entrega pelo formulário até 17h30**, entregar cedo (vale a última); vídeo opcional até 60 s; finalistas às 18h30, 6 min cravados. Antes das 10h só ambiente, leitura destes .md e organização dos dados brutos.

## Marcos

| Hora | Marco | Critério de pronto | Tag |
|---|---|---|---|
| 10h | Commit 1 | Repositório novo; schema dos contratos em `/contracts`; `.gitignore` com `.env` | — |
| 10h30 | Notebook-sensor | O notebook do palco detecta o carregador saindo (`chargingchange`) | — |
| 11h | Contratos congelados | Samuel valida a v1.1 e as lacunas (`04` §5 e §6) | — |
| **12h30** | **Checkpoint 1 + primeiro deploy** | Disparar "vendaval" → pontos âmbar → um relatório sai, mesmo feio, com mocks, **no link público** | `v0.1` |
| **14h** | **Checkpoint 2 + corte de escopo + 1ª entrega** | Relato da página aparece no mapa; dossiê gerado e proposta de ação conjunta; **formulário enviado** com repo e deploy | `v0.2` |
| 15h30 | Teste de fora | Alguém de fora do time segue o passo a passo do README no deploy, sozinho | `v0.3` (opcional) |
| **16h30** | **Code freeze** | Deploy final estável; README completo | `v1.0` |
| **até 17h30** | **Entrega final** | Formulário reenviado com os links finais (alvo: 17h) | — |
| 18h30 | Finalistas | Pitch de 6 min cravados, se classificar (ver `11`) | — |

## Hora a hora

> **O `passo-a-passo.md` (revisado às 11h55, com o pivô) é a agenda por pessoa e prevalece sobre esta tabela** onde houver diferença; esta é a visão geral.

| Horário | Ichiro (PO/PM, agente, integração) | Samuel (back e motor) | Luiz (front) | Plácido (dados, backtest, números) |
|---|---|---|---|---|
| 9h–10h | Abertura: tirar dúvidas de regra e créditos de API. Ler `readmefirst` com o time. Pedir ao síndico autorização para usar o nome | Contas no Render ou Railway; ambiente Python (nada de código antes das 10h) | Ambiente React | Mover os arquivos brutos do Downloads para `Legacy/dataset/` |
| 10h–10h20 | **Commit 1 com o Samuel: repositório novo e schema dos contratos** | **Commit 1** | Esqueleto React com as 4 abas, mock local dos contratos, tiles OSM com atribuição | Começar os recortes de `/data` (Alerta Rio 31 e Vidigal), com commit |
| 10h20–11h30 | Agente: **system prompt escrito no dia** (o `06` é só ideia), as 21 ferramentas da missão em 6 passos, orquestração | FastAPI, `POST /eventos`, simulador (seed 20260729) e WebSocket; motor de causa com o caso de teste do `05` | **10h30: teste do notebook-sensor**; mapa ao vivo | 1746 do dia, agenda de manutenção, `tipo_rede`, lista de ruas |
| 11h | Validar contratos v1.1 com o Samuel | Validar v1.1 e lacunas | — | — |
| 11h30–12h30 | Ligar agente → motor → relatório | Agrupador; `POST /relatos`; ferramentas lendo `/data`; **primeiro deploy (back e front)** | Relatório (causa, anel, barras, "Por quê", ação) | Prior do trecho pela ANEEL (se der); começar o backtest |
| **12h30** | **Checkpoint 1: merge, deploy, tag `v0.1`** | | | |
| 12h30–13h | Almoço em turnos | | | |
| 13h–14h | Agente → `POST /ocorrencias` (trilha de prova) → `montar_dossie` → `propor_acao_conjunta` → `preparar_pedido_ressarcimento` | Mock da concessionária como destinatária (protocolo), Comlurb, `GET /estado`; rotas v1.3 (dossiê, ação conjunta, casos semelhantes); limite de disparos no deploy | Relatório e "Estou sem luz"; início da aba Seu caso | Recorte da jurisprudência em `/data`; README: números do problema |
| **14h** | **Checkpoint 2: corte de escopo, tag `v0.2`, 1ª entrega no formulário** | | | |
| 14h–15h30 | `buscar_casos_semelhantes`; ponta a ponta no deploy; README: arquitetura, "como a IA foi usada", "O que veio pronto" | Robustez do deploy (WebSocket, CORS, reinício) | Aba Ressarcimento (dossiê, escada, ação conjunta, casos); P1 do front; capturas de tela | README: problema com números, usuário (síndico), "Real vs. simulado" |
| 15h30–16h30 | Teste de fora com o passo a passo; vídeo opcional de até 60 s | Corrigir o que quebrar no teste | Operar o vídeo; GIF do topo | README: backtest e fontes |
| **16h30** | **Code freeze, tag `v1.0`** | | | |
| 16h30–17h | README final; **entrega no formulário** (alvo 17h, limite 17h30) | Conferir o deploy de uma rede de fora (4G) | Conferir links e imagens | Conferir números e fontes |
| 17h–18h30 | Ajustar o deck e ensaiar o pitch de 6 min (ver `11`) | | | |

Se alguém travar mais de 20 minutos, avisa o Ichiro, que decide entre ajudar, simplificar ou cortar.

## Ordem de construção

1. Schema compartilhado (commit 1), antes de qualquer esqueleto.
2. Esqueletos e `.env` fora do git.
3. Simulador e `POST /eventos` (Samuel) em paralelo com o mapa lendo o mock (Luiz).
4. Notebook-sensor (teste às 10h30; se `getBattery()` falhar, fica o botão).
5. Motor de causa com o caso de teste (árvore 97,6% / 0,85) antes de ligar o LLM.
6. Agente: system prompt escrito no dia, ferramentas. Primeiro deploy às 12h30.
7. Relatório, "Estou sem luz", aba Seu caso (dossiê, escada, ação conjunta).
8. Casos semelhantes lendo a amostra real; backtest (P1).
9. README (todos, 14h–17h) e vídeo opcional de até 60 s.

## Cortes (o primeiro sai primeiro)

1. Notebook-sensor → botão "Derrubar trafo-lrj-07".
2. Backtest no código → resultado escrito no README, ou some.
3. Painel "Aprendizado do agente", pergunta de causa no celular, mini mapa, animações de entrada.
4. Casos semelhantes → placeholder "exemplo".
5. Comlurb → só a concessionária.

**Nunca cortar:** queda → agente ao vivo → relatório → dossiê → ação conjunta, "Estou sem luz", **deploy público** e README. O vídeo é opcional.

## Roteiro do cenário (para ensaio e para o teste do jurado)

Relógio começa em 14:05:00; após a queda, anda 20× mais rápido. Clique em "Derrubar trafo-lrj-07" → blecaute → 18 pontos de trafo-lrj-07 e trafo-lrj-08 apagam (150 ms cada) → em 3 s abre o incidente → 6 passos do agente (1,4 s cada) → 11 relatos aparecem → `POST /ocorrencias → 201` (protocolo) → "Montar dossiê de ressarcimento" → editar um prejuízo, "Gerar pedido", "Entrar na ação conjunta" (4 de 9), casos semelhantes reais → "Religar trecho" fecha o relatório e o dossiê com a duração. Detalhe em `07-front-prototipo.md` §7.

## O que levar

Notebook do palco com carregador e Chrome atualizado (é o sensor, abrindo a página do deploy), celular para "Estou sem luz", hotspot 4G de reserva (a demo depende de internet), adaptador HDMI e USB-C, pendrive com os dados e o repo, extensão.
