# deploynoar.md · Colocar o esqueleto no ar agora (28/11, a partir de 12h35)

**Para quem é:** o Luiz e o Claude Code dele, que **executam** o deploy inteiro (código, Dockerfile e configuração), e os quatro do time. **Dono do deploy: Luiz**, porque é ele quem tem a chave da API do LLM. O Samuel segue no back-end; o trabalho dele entra no deploy sozinho, pelos pushes na `main`. O checkpoint das 12h30 já passou: a meta é **link público no ar até 13h15**, mesmo feio. Depois disso, o resto do dia segue a seção 4, até o checkpoint das 14h.

**Regras que valem aqui (`readmefirst.md` §2, `CLAUDE.md`):** o código é escrito agora, no repositório; a chave do LLM fica **só no servidor**; `.env` nunca vai para o git; só localhost desclassifica; nada de resultado fixo mostrado como ao vivo; tiles do OpenStreetMap direto, com atribuição. Este arquivo é instrução, não código pronto.

## 1. Decisão: Render, um serviço só

**Render, um Web Service a partir de um Dockerfile na raiz do repositório**, com o FastAPI servindo a API, o WebSocket e o front já compilado. É um só link, sem CORS entre domínios e com deploy automático a cada push na `main`, e o Render aceita WebSocket.

- **Plano:** Starter (pago) se alguém do time tiver cartão, porque o Free dorme depois de 15 min sem acesso e o primeiro jurado espera cerca de 1 min. No Free, abrir o link 5 min antes de cada teste e avisar no README que a primeira carga pode demorar.
- Railway serviria também; ficamos no Render pela troca de serviço mais simples e pelo deploy automático pelo GitHub sem configuração extra.

## 2. Passo a passo para o Claude que implementa

Trabalhe na branch `feat/deploy`, com commits pequenos em português, e faça merge na `main` assim que o passo 2.6 passar. **Não reescreva o que o Samuel já tiver em `/backend`:** antes de começar, faça `git fetch` e leia as branches dele; se já houver um `main.py` do FastAPI, só acrescente `GET /saude`, a porta por `PORT` e os estáticos do front, sem mexer nas rotas dele. Se não houver, crie o mínimo abaixo num arquivo que ele possa absorver depois.

**2.1 Backend mínimo (`/backend`)**
- FastAPI com `GET /saude` → `{"status": "ok", "versao": "<git sha ou tag>", "agente": "configurado" | "sem_chave"}`. O campo `agente` só diz se a variável `ANTHROPIC_API_KEY` existe; **nunca** devolve o valor.
- `GET /estado` devolvendo os 63 pontos do simulador (seed `20260729`, 7 trechos × 9 pontos, coordenadas de `07` §3.3), todos `energizado`.
- `WS /ws`: aceita conexão e envia `{"tipo": "ponto_atualizado", ...}` quando o estado mudar (pode começar só ecoando).
- `POST /demo/derrubar/{trecho_id}`: marca os pontos do trecho como `sem_energia` e publica no WebSocket. É o botão "Derrubar trafo-lrj-07" (plano B do notebook-sensor).
- `requirements.txt` com `fastapi`, `uvicorn[standard]` e `anthropic`, cada um com versão fixa.
- Monta o front compilado como arquivos estáticos na raiz (`/`), e as rotas da API ficam antes.
- Lê a porta de `PORT` (o Render injeta) e sobe com `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`.

**2.2 Front mínimo (`/front`)**
- React (Vite) + Leaflet. Uma tela com o mapa de Laranjeiras, tiles `https://tile.openstreetmap.org/{z}/{x}/{y}.png` e a atribuição "© OpenStreetMap" visível.
- Ao abrir, chama `GET /estado` e pinta os pontos. Conecta no `/ws` (mesma origem; `wss://` em produção) e repinta quando chegar mensagem.
- Botão "Derrubar trafo-lrj-07" → `POST /demo/derrubar/trafo-lrj-07`. Selo "SIMULAÇÃO" visível.
- A URL da API é **relativa** (mesma origem). `VITE_API_URL` só para desenvolvimento local.

**2.3 Dockerfile na raiz (duas etapas)**
- Etapa 1, imagem Node LTS: `npm ci` e `npm run build` em `/front`.
- Etapa 2, imagem Python 3.12 slim: instala `backend/requirements.txt`, copia `/backend`, `/data` e o `dist` do front, e roda o uvicorn com `$PORT`.
- Fixe as versões das imagens base.

**2.4 Configuração e segredos**
- `.gitignore` com `.env`, `node_modules/`, `dist/` e `__pycache__/` (o `.env` já está lá; confira).
- `.env.example` com os nomes, sem valores: `ANTHROPIC_API_KEY`, `LLM_MODELO=claude-sonnet-5-5`, `SEED=20260729`, `PASTA_DADOS=data`, `FRONT_URL`, `LIMITE_DISPAROS_MIN`.
- **CORS:** com um serviço só, não precisa. Deixe o `CORSMiddleware` com `allow_origins` vindo de `FRONT_URL` (lista vazia por padrão), para o caso de o front ir para outro domínio depois. Nunca `*` com credenciais.

**2.5 Render (o Luiz cria o serviço e cola a chave; o Claude dele guia e confere)**
1. New → Web Service → conectar o repositório `ichirofsk/BuildersDay-Energia`, branch `main`, runtime **Docker**.
2. Environment: `ANTHROPIC_API_KEY` (só aqui, nunca no repositório), `LLM_MODELO`, `SEED`, `PASTA_DADOS`.
3. Health check path: `/saude`. Auto-Deploy: **On Commit** (cada push na `main` publica).
4. Copiar a URL pública (`https://<nome>.onrender.com`) para o grupo e para o README.

O Claude do Luiz não vê o painel do Render nem a chave: ele prepara o repositório, diz ao Luiz o que clicar e confere o resultado pelo link público (2.6). A chave nunca é colada no chat nem em arquivo.

**2.6 Conferir o link público (antes de dizer "no ar")**
- `curl https://<url>/saude` devolve `status: ok` e `agente: configurado`.
- Abrir a URL **de outra rede** (4G do celular): o mapa aparece com os 63 pontos e a atribuição do OSM.
- Clicar em "Derrubar trafo-lrj-07": os 9 pontos ficam âmbar em segundos, sem recarregar (WebSocket). Se o WebSocket falhar no Render, o front cai para `GET /estado` a cada 2 s.
- Nos logs do Render, nada imprime a chave.
- Tag `v0.1` na `main` quando isto passar.

## 3. Teste rápido para o jurado (vai no README, e o Plácido roda)

1. Abra `https://<url>`. Você vê o mapa de Laranjeiras com os sensores (simulados) e o selo "SIMULAÇÃO".
2. Clique em **"Derrubar trafo-lrj-07"**. Em poucos segundos, os prédios do trecho ficam âmbar; o agente começa a trabalhar ao vivo (quando o agente estiver ligado, aparecem os passos e a aba **Seu caso**).
3. Abra `https://<url>/saude`: deve mostrar `status: ok`. Para repetir, clique em **"Reiniciar"**.

Se a primeira carga demorar cerca de 1 min, o serviço estava dormindo (plano Free).

## 4. Quem faz o quê até as 14h

| Pessoa | Agora → 13h15 (deploy) | 13h15 → 14h | Pronto quando |
|---|---|---|---|
| **Luiz** (dono do deploy e do front; tem a chave) | Roda o Claude dele com a seção 2: Dockerfile, `/saude`, front mínimo; cria o serviço no Render e cola a chave (2.5); confere o 2.6 do celular; merge de `feat/deploy` e tag `v0.1` | Esqueleto das 4 abas (`#mapa`, `#dos` Seu caso, `#rel` Provas, `#mob` Estou sem luz) lendo `/estado` e o WebSocket; Provas com a "Força da prova"; Seu caso com danos em branco e casos reais; "Estou sem luz" com `POST /relatos`. Cada push na `main` publica sozinho | Link no ar com o mapa; relato aparece no mapa e Seu caso abre depois da queda |
| **Ichiro** (integração e agente) | Confere o link do celular e de outra rede; manda ao Luiz o nome das variáveis que o agente usa | Agente ao vivo no back: system prompt escrito no repo (ideias do `06` e do `prompt-do-agente-wpp.md`), tool use com `calcular_probabilidades`, passos 1 e 2 da missão (caso existe? prova da causa) publicando `agente_passo` no WebSocket | Uma queda no link gera os passos do agente e o relatório, mesmo feio |
| **Samuel** (back) | Segue no que está fazendo. Avisa o Luiz em uma linha onde está o `main.py` e quais rotas já existem, para o deploy não pisar nelas | `POST /eventos`, `POST /relatos`, simulador completo e `POST /ocorrencias` (mock que devolve protocolo); depois as rotas v1.3 (`/dossies`, `/acao-conjunta`, `/casos-semelhantes`) lendo `/data`. Cada push na `main` publica sozinho | Uma queda no link vira ocorrência com protocolo |
| **Plácido** (README, dados, pitch, teste do jurado) | Recorte de `dataset/jurisprudencia.csv` e do Alerta Rio de 29/07 em `/data`, com commit; README com o link e o teste da seção 3 | Roda o teste da seção 3 sozinho, do celular, e anota o que travou; README com problema e números com fonte, "Real vs. simulado" e "O que veio pronto" | Teste feito por ele sem ajuda; README com o link |

**14h, todos:** merge na `main`, teste da seção 3 no link, corte de escopo (ordem no `CLAUDE.md` §2), tag `v0.2` e **primeira entrega no formulário** (repo + link). Se o agente ainda não estiver ligado às 14h, entregue assim mesmo: a entrega vale a última.

**Se travar mais de 20 min**, avisa o Ichiro, que decide entre ajudar, simplificar ou cortar. Plano B do Render: Railway com o mesmo Dockerfile (New Project → Deploy from GitHub → mesmas variáveis).
