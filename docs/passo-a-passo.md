# Passo a passo do build (28/11, revisado às 11h55 com o pivô)

> **DEPLOY (12h40):** o dono do deploy é o **Luiz**, que tem a chave da API; passo a passo em `deploynoar.md`.

> **PIVÔ:** leia `13-pivo-prova-e-acao-conjunta.md` antes. O cliente é o condomínio; o agente termina em dossiê, casos semelhantes, ação conjunta e escada de reclamação. O centro de operações da concessionária saiu do build. As tabelas abaixo já estão ajustadas.

**Para quem é:** cada pessoa do time e o Claude Code dela. As regras oficiais estão em `docs/readmefirst.md` §2 e valem sobre este arquivo. Prazos: **12h30** primeiro deploy público, **14h** primeira entrega no formulário, **16h30** code freeze, **17h** entrega final (limite 17h30), **18h30** pitch de 6 min se formos finalistas.

## Para todos (5 minutos, agora)

1. Clonar o repositório: `github.com/ichirofsk/BuildersDay-Energia`.
2. Abrir o Claude Code na raiz. Ele carrega o `CLAUDE.md` sozinho. Primeira mensagem para ele: "Leia `docs/readmefirst.md`, `docs/boaspraticas.md` e o arquivo da minha parte (listado abaixo). Não escreva código ainda; me diga o plano."
3. Criar a sua branch: `feat/<peça>` (ex.: `feat/backend`, `feat/front`, `feat/agente`, `docs/readme`).
4. Commits pequenos, em português, no padrão `feat(escopo): descrição`. Nunca commitar `.env` ou chave.
5. Regras que valem para todo mundo: o agente roda de verdade (nada de resposta fixa apresentada como ao vivo), tudo o que é simulado aparece rotulado, nada de IP para localização, nada de INMET, nada de "remoção de árvore" como ação.

## Ichiro: contratos, agente e integração

**Arquivos para o seu Claude:** `docs/13-pivo-prova-e-acao-conjunta.md`, `docs/04-arquitetura-e-contratos.md`, `docs/05-motor-de-causa.md`, `docs/06-prompt-do-agente.md` (só como ideia).

| Hora | O que fazer | Pronto quando |
|---|---|---|
| 11h30–11h50 | **Commit dos contratos**, com o Samuel: `/contracts` com um exemplo JSON de cada mensagem de `04` §4–§6 (eventos, relatos com `canal: sindico`, ocorrências v1.1, Comlurb, WebSocket, `GET /estado`). `.env.example` com os nomes, sem valores | Samuel e Luiz leem dali |
| 11h50–12h30 | **System prompt escrito hoje**, no repositório, a partir das ideias do `06` (não colar o texto). Definições das ferramentas para tool use. Ligar agente → `calcular_probabilidades` → relatório | Uma queda gera um relatório, mesmo feio |
| 12h30 | **Checkpoint 1**: merge na `main` na ordem contratos → back → agente → front; rodar o fluxo no deploy; tag `v0.1` | Link público mostra queda → relatório |
| 13h–14h | Agente → `POST /ocorrencias` (trilha de prova) → `montar_dossie` → `propor_acao_conjunta` → `preparar_pedido_ressarcimento`; mensagem simulada ao síndico | Queda gera dossiê e proposta de ação conjunta |
| 14h | **Checkpoint 2** + corte de escopo + tag `v0.2` + **primeira entrega no formulário** (repo + deploy) | Formulário enviado |
| 14h–15h | `buscar_casos_semelhantes` lendo o recorte de `jurisprudencia.csv` em `/data`, por `categoria` (ou devolvendo `exemplo: true` se vazio) | Casos reais aparecem no dossiê, com link |
| 14h–16h30 | Ponta a ponta no deploy; seção "Arquitetura" e "Como a IA foi usada para construir" do README | Alguém de fora testa sozinho |
| 16h30 | **Code freeze**, tag `v1.0` | |
| 16h30–17h | README final; **entrega final** no formulário | Antes das 17h |

## Samuel: back

**Arquivos para o seu Claude:** `docs/13-pivo-prova-e-acao-conjunta.md` (§5, rotas novas), `docs/04-arquitetura-e-contratos.md`, `docs/05-motor-de-causa.md` e `docs/05b-metodologia-motor-de-causa.md` (fórmulas do motor), `dataset/dataset.md`.

| Hora | O que fazer | Pronto quando |
|---|---|---|
| 11h30–11h50 | Contratos com o Ichiro (acima) | Commit na `main` |
| 11h50–12h15 | FastAPI: `POST /eventos`, `POST /relatos`, `GET /estado`, WebSocket; simulador dos 7 trechos (seed 20260729) com o botão "derrubar trafo-lrj-07" | O mock do front pode ser trocado pelo back |
| 12h15–12h30 | (Deploy passou para o Luiz, dono da chave; ver `deploynoar.md`.) Avisar o Luiz onde está o `main.py` e quais rotas existem | O deploy não pisa nas rotas |
| 12h30–13h30 | Motor de causa com o caso de teste do `05` (árvore 97,6% no motor, 0,85 reportado); agrupador rede vs. local; ferramentas de contexto lendo os recortes de `/data` | Teste do `05` passa |
| 13h30–14h30 | Mock da concessionária só como destinatário (`POST /ocorrencias` → protocolo); rotas do pivô: `GET`/`PATCH /dossies/{id}`, `GET /acao-conjunta/{incidente}`, `POST .../adesao`, `GET /casos-semelhantes`; limite de disparos | Dossiê e ação conjunta respondem |
| 14h–16h30 | Recortes de `/data` a partir de `dataset/` (Alerta Rio de 29/07, 1746 do dia, manutenção da Light, lista de ruas), com commit; robustez do deploy (WebSocket, CORS, reinício) | Fluxo estável no link |
| 16h30–17h | Testar o deploy de uma rede de fora (4G) | |

## Luiz: front e deploy (dono da chave)

**Arquivos para o seu Claude:** `docs/13-pivo-prova-e-acao-conjunta.md` (telas novas) e `docs/07-front-prototipo.md` (a especificação das telas, com textos literais e tokens) e `docs/04-arquitetura-e-contratos.md` §6 (mensagens do WebSocket). **Não usar o HTML do protótipo nem os tiles recoloridos**: tiles do OpenStreetMap direto, com atribuição.

| Hora | O que fazer | Pronto quando |
|---|---|---|
| 11h30–12h15 | React com as abas mapa (`#mapa`), relatório (`#rel`), **seu caso** (`#dos`: dossiê e ação conjunta) e "Estou sem luz" (`#mob`) lendo um mock local dos contratos; mapa Leaflet com os 7 trechos | Queda no mock pinta os pontos de âmbar |
| 12h35–13h15 | **Dono do deploy (tem a chave):** seguir `deploynoar.md` com o seu Claude; Render, um serviço com Dockerfile, chave só no servidor, tag `v0.1` | Link público abre o mapa |
| 12h30–14h | Provas (causa "Provável", "Força da prova" com 4 provas, "Por quê"; sem anel, % ou barras, `07` nota 16); página "Estou sem luz" (GPS, endereço, nunca IP) | Relato aparece no mapa |
| 14h–15h30 | **Aba Seu caso (`#dos`, tela principal, `07` §5)**, que junta a tela Dossiê (medido, danos em branco do síndico, selo, escada de reclamação, casos semelhantes reais com o rótulo "Amostra de casos públicos, coletada à mão") e a tela Ação conjunta ("8 outros prédios tiveram a mesma queda. Quer agir junto?", no fim da tela, como reforço opcional; adesão com um toque, dossiê conjunto); celular simulado do síndico rotulado "SIMULAÇÃO". **Não construir o centro de operações** | Fluxo completo no deploy |
| 15h30–16h30 | Capturas das 4 telas e GIF para o README; vídeo opcional de até 60 s gravado do deploy | Imagens no repositório |

Corte, se atrasar: primeiro o notebook-sensor (fica o botão), depois o painel "Aprendizado do agente", depois os casos semelhantes (ficam como placeholder "exemplo"). Dossiê e ação conjunta não saem.

## Plácido: números, README e pitch

**Arquivos para o seu Claude:** `docs/13-pivo-prova-e-acao-conjunta.md`, `docs/01-problema.md`, `docs/10-mercado-e-estrategia.md`, `docs/11-pitch-e-banca.md`, `docs/12-readme-do-repo-e-video.md`, `dataset/dataset.md`.

| Hora | O que fazer | Pronto quando |
|---|---|---|
| 11h30–12h30 | Baixar no navegador o que falta da ANEEL (interrupções 2026 e limites de DEC/FEC da Light; links em `dataset/README.md`); os ZIPs passam de 100 MB e ficam fora do git (só o recorte da Light, feito hoje, vai para `/data`); o CSV de limites é pequeno e vai para `dataset/` | Status do README do dataset atualizado |
| 12h30–13h30 | **Casos semelhantes:** a amostra já existe (13 decisões em `dataset/jurisprudencia.csv`, PR #1). Revisar os limites em `jurisprudencia.md`, completar números mascarados pela consulta do TJRJ se der, e fazer o recorte em `/data` com commit. Sem scraping; nunca inventar | Recorte em `/data` |
| 13h30–14h | README: problema com números e fontes, "Real vs. simulado", "O que veio pronto", Trilha 2 e o time (estrutura em `12`) | Primeira versão para a entrega das 14h |
| 14h–15h30 | Usuário com nome: frase do síndico e quanto custa hoje, **com autorização** (nada estimado); decidir 30 ou 40 unidades por prédio e alinhar o KPI de DEC | Seção do usuário no README |
| 15h30–16h30 | Seguir o teste em 3 passos do README no deploy, sozinho, como jurado; corrigir o que travar | Teste feito |
| 16h30–18h30 | Ajustar o deck (correções em `11`) e ensaiar o pitch de 6 min com cronômetro | 6:00 cravados |

## Checklist dos checkpoints

- **12h30:** deploy público no ar com queda → relatório; tag `v0.1`.
- **14h:** relato no mapa, dossiê gerado e proposta de ação conjunta; corte de escopo; tag `v0.2`; **formulário enviado**.
- **16h30:** code freeze; alguém de fora testou sozinho; tag `v1.0`.
- **17h:** README completo (`12`); formulário reenviado com os links finais.
