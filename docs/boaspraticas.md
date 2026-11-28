# Boas práticas de versionamento e integração

> **PIVÔ (28/11, 11h50), já incorporado:** o fluxo que a `main` sempre precisa rodar é queda → relatório → dossiê → ação conjunta; a v1.3 do contrato (dossiê, ação conjunta, casos semelhantes) está no changelog como proposta. Resumo em `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** os quatro e o Claude Code de cada um. São 4 pessoas, build das 10h ao code freeze das 16h30, entrega até 17h30 e um único repositório que precisa estar **demonstrável o tempo todo**. Parte das regras já estava no CLAUDE.md (seção 8); o resto são padrões consolidados (trunk-based development, Conventional Commits, SemVer para tags), ajustados ao evento.

## 1. Modelo: trunk-based com branches curtas

- A `main` é o tronco e está **sempre demonstrável**: nada entra sem rodar o fluxo queda → relatório → dossiê → ação conjunta.
- Uma branch por peça, no formato `<tipo>/<peça>`: `feat/contratos`, `feat/simulador`, `feat/motor`, `feat/agente`, `feat/agrupador`, `feat/mapa`, `feat/relatorio`, `feat/ressarcimento`, `feat/jurisprudencia`, `feat/semluz`, `feat/sensor-notebook`, `feat/dados`, `docs/readme`, `fix/<assunto>`.
- Vida curta: **horas, não o dia**. Toda branch é integrada pelo menos a cada checkpoint.
- Cada pessoa mexe na sua pasta: Samuel em `/backend` e `/sensor` (simulador), Luiz em `/front` e na página do notebook-sensor, Ichiro no agente (`/backend`, parte do agente), em `/contracts` e no README, Plácido em `/data`. **Não editar a pasta do outro sem combinar** no grupo.

## 2. Commits: Conventional Commits, em português

Formato: `<tipo>(<escopo>): <descrição curta no imperativo>`.

- Tipos: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `data`.
- Escopos: `contratos`, `simulador`, `motor`, `agente`, `agrupador`, `api`, `mapa`, `relatorio`, `dossie`, `acao-conjunta`, `casos`, `semluz`, `sensor`, `dados`, `readme`.
- Exemplos: `feat(motor): aplica as regras R1 a R5`, `fix(mapa): não recria os marcadores a cada evento`, `data(dados): snapshot do Alerta Rio de 29/07`.
- Commits pequenos e frequentes (a cada 20–40 min de trabalho que funciona). Um commit por mudança lógica.
- Mudança de contrato tem tipo próprio e aviso: `feat(contratos)!: …` quando quebra (só em último caso; ver seção 4).

## 3. Integração: PR pequeno ou merge nos checkpoints

- **Fora dos checkpoints:** PR pequeno para a `main`, com revisão rápida de quem é dono da outra ponta (ex.: o Luiz olha um PR que muda mensagem do WebSocket). Se ninguém puder revisar em 10 min, o Ichiro decide.
- **Nos checkpoints (12h30, 14h, 16h):** todos integram. O Ichiro faz os merges na ordem contratos → back → agente → front → dados e roda o fluxo depois de cada um.
- Antes de qualquer merge: atualizar a branch com a `main` (`rebase` ou `merge` da `main` na branch) e rodar a demo localmente.
- Preferir *squash merge* em PR de branch com muitos commits miúdos; mensagem final no padrão da seção 2.

## 4. Contratos primeiro, congelados e versionados

- **O primeiro commit (10h, Ichiro com o Samuel) é o schema compartilhado** em `/contracts`, com um exemplo de cada mensagem de `04-arquitetura-e-contratos.md`: `POST /eventos`, `POST /relatos`, `POST /ocorrencias` v1.1, pedido à Comlurb, mensagens do WebSocket, `GET /estado`, resposta do `POST /relatos`.
- Back e front **leem de `/contracts`**. Ninguém redefine campo no próprio código.
- Congelam às 11h, depois da validação do Samuel. A versão em vigor é a **v1.1**.
- Depois das 11h: só **campo novo opcional**, nunca renomear nem remover. Avisar o Ichiro e o grupo, registrar no CLAUDE.md com a hora e mexer no exemplo de `/contracts` no mesmo commit.
- Quebra inevitável vira **v2**, e a v1.1 continua aceita até o próximo checkpoint.

### 4.1 Como corrigir o contrato (versão e changelog)

O contrato v1.1 está aceito, mas pode ser corrigido no evento, desde que a mudança fique rastreável.

- **Onde mora a versão:** `/contracts` tem um arquivo de versão (hoje `v1.1`) e um `CHANGELOG` curto. Todo exemplo de mensagem em `/contracts` corresponde à versão em vigor.
- **Como mudar:** um PR pequeno, `feat(contratos): …` (ou `feat(contratos)!: …` se quebrar), que faz quatro coisas juntas: (1) altera o exemplo em `/contracts`; (2) sobe a versão (campo novo opcional ou valor novo de enum = v1.2, v1.3…; renomear ou remover = v2); (3) acrescenta uma linha na tabela abaixo e no `CHANGELOG` de `/contracts`; (4) atualiza `docs/04-arquitetura-e-contratos.md`. Quem aprova é o Ichiro, com o dono da outra ponta.
- **Aviso:** mensagem no grupo com o campo e a versão nova. O dono da outra ponta confirma que leu.

**O que pode mudar durante o build:**

| Pode mudar | Quando | Como |
|---|---|---|
| Detalhes das lacunas de `04` §6 (fim da queda, mensagens do WebSocket, `GET /estado`, resposta do `POST /relatos`, endereço) | Até 11h, na validação do Samuel | Livre, no commit de contratos |
| Campo novo **opcional** em qualquer mensagem | A qualquer hora | PR com versão menor (v1.2…) e linha no changelog |
| Valor novo de enum (`categoria`, `canal`, `status`, `tipo_falha`, `confirmado_por`) | A qualquer hora | Idem; o front trata valor desconhecido sem quebrar |
| Parâmetros do motor (k, γ, β, τ, limiares) e textos | A qualquer hora | Não são contrato: mudam no código e em `05`/`05b` |
| Renomear ou remover campo, mudar tipo | Só em último caso | v2, com a v1.x aceita até o próximo checkpoint |

**Fica travado depois das 11h:** os nomes e tipos dos campos de `POST /eventos`, `POST /relatos`, `POST /ocorrencias` e do pedido à Comlurb, e os `tipo` das mensagens do WebSocket.

**Changelog do contrato:**

| Versão | Hora | Mudança | Quem |
|---|---|---|---|
| v1.0 | antes do evento | `POST /eventos`, `POST /ocorrencias`, pedido à Comlurb, `POST /relatos` | Ichiro, Samuel |
| v1.1 | antes do evento | `tipo_falha` + `indeterminada`; `status` + `escalada`; `motivos`, `hipoteses_alternativas`, `motor`; confirmação via `PATCH`; `confirmado_por` + `foto_morador` (pendente); lacunas de `04` §6 | Revisão final, aceita pelo Ichiro em 28/11 |
| v1.2 (proposta) | 28/11 | `POST /relatos`: `canal` + `sindico`, campo opcional `predio_id` (confirmação da queda pelo síndico, `04` §6f) | Ichiro, 28/11 |
| v1.3 (proposta, pivô) | 28/11, 11h50 | `GET`/`PATCH /dossies/{ocorrencia_id}`, `GET /acao-conjunta/{incidente_id}`, `POST .../adesao`, `GET /casos-semelhantes`, WebSocket `acao_conjunta_atualizada` (`04` §6g, `13` §5). Aditiva | Ichiro, 28/11; Samuel valida |

## 5. Mocks primeiro

- Cada peça nasce falando com um mock do vizinho, montado a partir dos exemplos de `/contracts`. O front não espera o back; o agente não espera o simulador; o motor tem o caso de teste do `05` antes de existir o LLM.
- O mock da concessionária (só destinatária, devolve o protocolo) e o da Comlurb aparecem rotulados "simulação" na tela. Não se constrói o centro de operações.

## 6. Segredos e configuração

- `.env` entra no `.gitignore` **no commit 1**. Nunca vai para o git.
- `.env.example` vai, com os nomes e sem valores: `ANTHROPIC_API_KEY`, `LLM_MODELO`, `BACKEND_URL`, `FRONT_URL`, `SEED`, `PASTA_DADOS`.
- Chave do LLM no gerenciador de senhas, nunca no grupo.
- Se um segredo for commitado por engano: avisar o Ichiro, **revogar a chave na hora** e gerar outra. Reescrever o histórico não basta, porque a chave já vazou.

## 7. Demo determinística

- Seed fixa (`20260729`, decidido em 28/11) no simulador e nos cenários.
- Clima e 1746 vêm do snapshot em `/data`, nunca da internet ao vivo.
- **Deploy público obrigatório** (Render, Railway ou similar), com a chave só no servidor. O agente roda ao vivo; **nenhuma resposta gravada aparece como ao vivo** (regra oficial: desclassifica). A banca testa pelo link do deploy.
- Arquivos grandes (ZIPs da ANEEL) **não** vão para o git; só os recortes usados.

## 8. Como resolver conflitos

1. **Previna:** pastas separadas por dono, commits pequenos, atualizar a branch com a `main` a cada hora.
2. **Arquivo de contrato:** quem resolve é o Ichiro, com os donos das duas pontas. A versão de `/contracts` ganha de qualquer definição local.
3. **Código do outro:** não resolva sozinho. Chame o dono, resolvam juntos em 5 min.
4. **Arquivo gerado** (lockfile, build, cache): regenere em vez de editar o conflito à mão.
5. **README:** o Ichiro é o dono; os outros mandam texto por PR em seções próprias.
6. Depois de resolver: rodar a demo antes do push.
7. Em dúvida perto de um checkpoint, volte para a última tag que funcionou e reaplique a mudança.

## 9. Tags de release

| Tag | Quando | Critério |
|---|---|---|
| `v0.1` | Checkpoint 1, 12h30 | Ponta a ponta "feio": queda simulada → relatório na tela, com mocks; **primeiro deploy público no ar** |
| `v0.2` | Checkpoint 2, 14h | Relato no mapa, dossiê gerado e proposta de ação conjunta; corte de escopo feito; **primeira entrega no formulário** |
| `v0.3` (opcional) | 15h30 | Deploy estável, testado por alguém de fora do time |
| `v1.0` | Code freeze, 16h30 | Deploy final testado de fora seguindo o passo a passo do README; entrega final no formulário até 17h30 |

Tags anotadas, criadas pelo Ichiro na `main`, com uma linha do que entrou. Só se marca o que rodou de verdade. Se um checkpoint falhar, não há tag; corrige e marca quando passar.

## 10. Regras para o Claude Code de cada um

1. Ler `docs/readmefirst.md` e o `CLAUDE.md` da raiz **antes** de escrever qualquer coisa. Depois, só o `.md` da sua parte (a tabela do readmefirst diz qual).
2. Não mudar contrato. Precisou de campo? Pergunte ao humano, que avisa o Ichiro.
3. Não adicionar funcionalidade fora do escopo de `03-prd-escopo.md`. Na dúvida, perguntar.
4. Não editar a pasta de outra pessoa sem o humano confirmar que combinou.
5. Não copiar o HTML do protótipo visual nem o texto do `06` como prompt; reproduzir a partir das especificações, escrevendo no dia.
6. Rodar a demo (queda → relatório → dossiê → ação conjunta) antes de propor merge ou push na `main`, e conferir o deploy depois do merge.
7. Commits no padrão da seção 2; nunca commitar `.env`, chave, ZIP grande ou dado pessoal.
8. Rotular tudo o que é mock ou simulado. Nunca usar IP para localização. Nunca citar o INMET.
9. Preferir a solução mais simples que funcione até o code freeze das 16h30. Infraestrutura nova só o deploy público (obrigatório).
10. Responder e comentar em português.

## 11. Checklist pré-merge (toda vez)

- [ ] Branch atualizada com a `main`.
- [ ] Demo roda: derrubar trafo-lrj-07 → relatório → dossiê → ação conjunta (9 prédios).
- [ ] Nenhum texto dá conselho jurídico; todo caso semelhante tem link para a fonte pública.
- [ ] Nenhum campo de contrato renomeado ou removido; exemplos de `/contracts` batem.
- [ ] Nada de segredo, `.env` ou arquivo grande no diff.
- [ ] Mensagens de commit no padrão.
- [ ] Mock e simulação continuam rotulados na tela.
- [ ] O dono da outra ponta sabe da mudança, se ela toca a interface dele.

## 12. Checklist de entrega (formulário até 17h30; entregar cedo)

- [ ] Tag `v1.0` no commit do freeze.
- [ ] README com link do deploy e GIF no topo; vídeo opcional de até 60 s (estrutura em `12-readme-do-repo-e-video.md`).
- [ ] Deploy público no ar; alguém de fora do time seguiu o passo a passo do README sozinho.
- [ ] Nenhum resultado fixo no código aparece como ao vivo.
- [ ] README com Trilha 2, nome do time, usuário com nome (com autorização), arquitetura com "como a IA foi usada para construir" e "O que veio pronto".
- [ ] Formulário enviado com o link do repositório público e o do deploy.
- [ ] `.env.example` presente; nenhum segredo no histórico.
- [ ] `/docs` com a pasta Legacy/docs e `CLAUDE.md` na raiz, os dois listados em "O que veio pronto". Sem HTML do protótipo e sem tiles recoloridos.
- [ ] `/data` com os snapshots usados e as fontes citadas.
- [ ] Seção "Real vs. simulado" e time com os papéis.
- [ ] Links do README funcionando, sem link privado do claude.ai.
- [ ] Repositório acessível à banca, conforme a regra da abertura.
