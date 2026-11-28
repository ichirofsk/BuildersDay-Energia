# 04 · Arquitetura, stack e contratos (v1 + v1.1)

> **PIVÔ (28/11, 11h50), já incorporado:** a concessionária é destinatária (o `POST /ocorrencias` fica como trilha de prova); o fluxo termina em dossiê, casos semelhantes, ação conjunta e escada de reclamação, com as rotas da v1.3 (§6g). Resumo em `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** Samuel (back e motor), Luiz (front) e Ichiro (integração). É a referência para qualquer rota, evento ou mensagem. Os blocos JSON são **exemplos de contrato, não código**. O primeiro commit do repositório (10h) transforma esta seção no schema compartilhado em `/contracts`.

## 1. Stack do MVP (fechada, não trocar no evento)

| Camada | Escolha |
|---|---|
| Backend, simulador, motor de causa | Python + FastAPI |
| Agente | Claude Sonnet 5.5 (`claude-sonnet-5-5`) com tool use, chamado pelo backend. Chave e modelo em variáveis de ambiente |
| Tempo real | WebSocket do back para o front; SSE se o WebSocket der problema; `GET /estado` como plano B |
| Front | React + Leaflet 1.9.4, tiles do OpenStreetMap direto, com atribuição (regra do evento: os tiles recoloridos do protótipo não entram) |
| Armazenamento | SQLite |
| Notebook-sensor | Página no Chrome com `navigator.getBattery()` |
| Repositório | GitHub, monorepo |

Estrutura do monorepo:

```
/backend    ingestão, agrupador, motor de causa, agente, acionador, dossiê, ação conjunta, casos semelhantes, mocks da concessionária (destinatária) e da Comlurb
/front      mapa, relatório com escada de reclamação, Dossiê, Ação conjunta, página "Estou sem luz"
/sensor     simulador e página do notebook-sensor
/contracts  schema compartilhado e um exemplo de cada mensagem (commit 1, às 10h)
/data       recortes das fontes públicas feitos no dia, lista de ruas, amostra de casos semelhantes (coletada à mão)
/docs       a especificação (o CLAUDE.md fica na raiz)
/dataset    dados brutos de até 100 MB
```

## 2. Fluxo

```
sensores âncora / simulador / notebook ──POST /eventos──┐
página "Estou sem luz" ────────────────POST /relatos────┤
                                                         ▼
                                    ingestão (estado de cada ponto, SQLite)
                                                         │──WebSocket──▶ front (mapa)
                                                         ▼
                                    agrupador (500 m, 2 min) → incidente
                                                         ▼
                 agente (LLM) ⇄ ferramentas (trecho, relatos, prédio, agenda, clima, 1746, DEC/FEC)
                                                         ⇄ motor de causa (calcular_probabilidades)
                                                         ▼
                 acionador → POST /ocorrencias (mock da concessionária, devolve o protocolo) + pedido mock à Comlurb
                                                         ▼
                 montar_dossie → GET/PATCH /dossies (medido + danos do síndico + selo)
                                                         ▼
                 buscar_casos_semelhantes → GET /casos-semelhantes (amostra em /data, ou "exemplo")
                                                         ▼
                 propor_acao_conjunta → GET /acao-conjunta, POST .../adesao → dossiê conjunto
                                                         ▼
                 preparar_pedido_ressarcimento → degrau da escada (o síndico envia)
                                                         ▼
                         PATCH com a causa confirmada → contagens Dirichlet do trecho
```

Tudo à direita do agente, exceto o mapa, é mock no hackathon e aparece rotulado como mock.

## 3. Componentes e donos

| Componente | Responsabilidade | Entrada → saída | Dono |
|---|---|---|---|
| Simulador | 63 pontos (7 trechos × 9), heartbeat a cada 10 s, quedas por cenário, botão "derrubar trecho X" | Cenário → eventos | Samuel |
| Notebook-sensor | Mesmo evento do simulador, disparado pelo carregador | Carregador → `last_gasp` / `energia_voltou` | Samuel (endpoint) + Luiz (página) |
| Ingestão | Guarda o estado de cada ponto e publica no tempo real | Eventos → estado ao vivo | Samuel |
| Agrupador | Junta quedas próximas, classifica rede vs. local | Quedas → incidente | Samuel |
| Motor de causa | Regras R1–R5, Naive Bayes, contagens Dirichlet | Sinais → probabilidades | Samuel |
| Agente | Orquestra ferramentas e escreve o relatório | Incidente → JSON de saída | Ichiro (prompt e orquestração) + Samuel (ferramentas) |
| Acionador | `POST /ocorrencias`, pedido à Comlurb; plano B: texto para os canais atuais | Relatório → ocorrência e protocolo | Samuel |
| API mock da concessionária | Destinatária: recebe e devolve o protocolo; `GET` e `PATCH` ficam para o fim da queda e a confirmação | POST/GET/PATCH | Samuel |
| Dossiê, ação conjunta, casos | Rotas v1.3 (§6g); dossiê conjunto | Relatório → dossiês | Samuel (rotas) + Ichiro (ferramentas) |
| Front | Mapa, relatório com escada, Dossiê, Ação conjunta, "Estou sem luz", celular simulado do síndico | Tempo real e rotas → tela | Luiz |
| Dados | Recortes em `/data`, amostra de casos semelhantes | Arquivos brutos e consulta manual → `/data` | Plácido |
| Integração, contratos, README | Schema, merges dos checkpoints | Peças → demo | Ichiro |

## 4. Contratos v1 (congelam às 11h)

### 4.1 `POST /eventos` (sensor, simulador ou notebook → backend)

```json
{
  "ponto_id": "lrj-023",
  "predio_id": "cond-rua-pires-almeida-120",
  "trecho_id": "trafo-lrj-07",
  "tipo": "last_gasp",
  "lat": -22.9351,
  "lon": -43.1880,
  "tensao_v": 0,
  "bateria_sensor_pct": 97,
  "canal": "simulador",
  "timestamp": "2026-11-28T14:05:12-03:00"
}
```

- `tipo`: `heartbeat` | `last_gasp` | `energia_voltou`. `trecho_id` obrigatório. `tensao_v` em todo heartbeat. Horário ISO 8601 com `-03:00`.
- `canal`: `simulador` | `notebook` | `lora` | `4g` (decidido em 28/11).

### 4.2 `POST /ocorrencias` (agente → concessionária como destinatária, mockada; trilha de prova)

Campos v1: `ocorrencia_id`, `status`, `tipo_falha`, `inicio`, `abrangencia {bairro, pontos_afetados, predios_afetados, poligono}`, `causa_provavel {categoria, confianca, evidencias[]}`, `gravidade {nivel, moradores_com_equipamento_medico, cargas_essenciais_em_bateria[]}`, `autonomia_restante_min`, `acao_recomendada`, `acionamentos[]`, `relatorio_url`. Exemplo completo (v1 + v1.1) no Exemplo 1 de `06-prompt-do-agente.md`; **os números são do cenário simulado**.

- Resposta: `201 Created` com `{"protocolo": "LIGHT-...", "recebido_em": "..."}`.
- Rotas do mock: `GET /ocorrencias` (lista; no máximo uma lista simples na tela, se já existir) e `PATCH /ocorrencias/{id}` (status, confirmação e fim). O protocolo devolvido entra no dossiê.
- `causa_provavel.categoria`: uma das 8 categorias. `acao_recomendada` segue a regra de árvores (nunca "remoção de árvore").
- Nenhum dado pessoal; equipamento médico é só uma contagem.

### 4.3 Pedido à Comlurb (mock, só `arvore`, ou `poste_caido` com árvore no raio)

Mesmo `ocorrencia_id`, `tipo_pedido` (`desobstrucao_rede` | `poda_afastamento` (padrão) | `poda_limpeza` | `avaliacao_remocao`, só com evidência), endereço, coordenada, evidências e prioridade.

### 4.4 `POST /relatos` (página "Estou sem luz" → backend)

```json
{
  "relato_id": "rel-0042",
  "canal": "web",
  "dispositivo_id": "cookie-8f2c",
  "origem_local": "gps",
  "lat": -22.9322,
  "lon": -43.1915,
  "timestamp": "2026-11-28T14:06:30-03:00"
}
```

- `origem_local`: `gps` | `endereco` (com `endereco` em texto; o back converte). Nunca IP.
- Um relato por `dispositivo_id` por ocorrência. Não existe "voltou" do morador.
- Conta para o incidente com 3 relatos em 500 m e 10 min, ou 1 relato que bata com sensor ou clima (decidido em 28/11).

## 5. Contrato v1.1 (aditivo; aceito pelo Ichiro em 28/11, Samuel valida os detalhes às 11h)

**Como corrigir:** versão, changelog e o que pode mudar durante o build estão em `boaspraticas.md` §4.1.

Detalhe completo na seção 9 de `05b-metodologia-motor-de-causa.md`.

- `tipo_falha`: + `indeterminada`. `status`: + `escalada`. Valores completos: `tipo_falha` = rede, local, indeterminada, tensao_irregular; `status` = aberta, preventivo, em_atendimento, resolvida, escalada.
- `causa_provavel.confianca`: `null` quando uma regra dura decide e, por decisão do Ichiro, também abaixo de 50% (categoria `desconhecida`, decidido em 28/11).
- `motivos[]` `{sinal, medida, fonte, fator}`: os 3 do "Por quê".
- `hipoteses_alternativas[]` `{causa, prob}`: as duas seguintes.
- `motor` `{regra_aplicada, probabilidades, priors_usados, parametros}`: cópia da resposta do motor.
- Confirmação: `causa_confirmada`, `confirmado_por` (`sindico` | `foto_sindico` | `foto_morador` | `concessionaria`), `evidencia_url`, `confirmado_em`. Chega por `PATCH /ocorrencias/{id}`, que soma w nas contagens do trecho (w = 1 com foto do síndico ou concessionária, 0,5 síndico sem foto; foto do morador 0,5 por foto aprovada na auditoria de 300 m e 1 h; "confirmada no local" com 2 fotos convergentes ou 1 que bate com os sensores, conforme `05b` §9).

## 6. Lacunas e propostas v1.2 e v1.3 (Samuel valida)

**a) Fim da queda.** A ocorrência ganha `fim` (ISO) e `duracao_min`, preenchidos via `PATCH` quando chega `energia_voltou` do sensor âncora do trecho.

**b) Mensagens do WebSocket.** Todas com `tipo` e `timestamp`:

| `tipo` | Carga |
|---|---|
| `ponto_atualizado` | `ponto_id`, `trecho_id`, `status` (energizado, sem_energia, sem_sinal), `tensao_v` |
| `incidente_aberto` | `incidente_id`, `trecho_ids`, `poligono`, `pontos_afetados`, `predios_afetados`, `inicio` |
| `agente_passo` | `passo`, `ferramenta`, `titulo`, `resultado`, `fonte`, `conclusao` |
| `ocorrencia_enviada` | a ocorrência inteira + `protocolo` |
| `relato_recebido` | `relato_id`, `lat`, `lon`, `origem_local` (nunca `dispositivo_id`) |
| `causa_confirmada` | `ocorrencia_id`, `causa_confirmada`, `confirmado_por`, `confirmado_em` |
| `energia_voltou` | `trecho_id`, `ponto_id`, `fim`, `duracao_min` |
| `acao_conjunta_atualizada` (v1.3) | `incidente_id`, `predios[]` `{predio_id, nome_simulado, aderiu}`, `aderiram`, `dossie_conjunto_url` |

**c) `GET /estado`.** Pontos com status, incidentes abertos, ocorrências e relatos. Carrega o mapa ao abrir e é o plano B do WebSocket.

**d) Resposta do `POST /relatos`.** `relato_id`, `recebido_em`, `ja_relatado` (true/false), `vizinhos_na_area`, `ocorrencia_id` (ou null), `causa` `{categoria, confianca, nivel_confirmacao}`, `protocolo` (ou null), `poligono`, `previsao_volta` (null, salvo fonte oficial) e `mensagem` (o `mensagem_relato` do agente).

**e) Endereço → coordenada.** O back converte por uma lista fixa de ruas de Laranjeiras em `/data`, sem serviço externo.

**f) Confirmação da queda pelo síndico (decidido em 28/11; aditivo, entra como v1.2 conforme `boaspraticas.md` §4.1).** A confirmação chega pelo mesmo `POST /relatos`, com `canal: "sindico"` (novo valor) e `predio_id` (campo novo, opcional). O agrupador trata esse relato com peso alto, igual ao de um sensor do prédio, e ele conta sozinho para o incidente. A mensagem ao síndico sai pela ferramenta `notificar_condominio` (uma por prédio afetado, com o link "Estou sem luz"); no MVP ela é simulada e rotulada, sem integração com o WhatsApp. Sem resposta em alguns minutos (padrão 5 min, ajustável), nada espera: o fluxo segue com sensores e relatos.

**g) Pivô: dossiê, ação conjunta e casos semelhantes (v1.3, aditiva; registrar no changelog de `boaspraticas.md` §4.1 quando o Samuel validar).**

| Rota | Corpo ou resposta |
|---|---|
| `GET /dossies/{ocorrencia_id}?predio_id=...` | Dossiê medido de um prédio: `inicio`, `fim`, `duracao_min`, `trecho_ids`, `predios_afetados`, `causa_provavel` (com fontes e confiança), `protocolo`, `linha_do_tempo[]` `{evento, horario, hash}`, `danos[]`, `selo` |
| `PATCH /dossies/{ocorrencia_id}` | O síndico preenche `danos[]` `{tipo, descricao, valor_estimado_pelo_sindico, comprovante_url}`. O agente nunca preenche nem estima valor |
| `GET /acao-conjunta/{incidente_id}` | `predios[]` `{predio_id, nome_simulado, aderiu}`, `dossie_conjunto_url` |
| `POST /acao-conjunta/{incidente_id}/adesao` | `{predio_id}`; publica `acao_conjunta_atualizada` |
| `GET /casos-semelhantes?categoria=...&dano=...` | `casos[]` `{processo, tribunal, data, resumo, tipo_dano, resultado, link, exemplo}`; lê só a amostra coletada à mão em `/data`; sem amostra, devolve um item com `exemplo: true`, sem processo nem resultado |

No cenário da demo, a ação conjunta junta os 9 prédios de trafo-lrj-07 e trafo-lrj-08, com nomes simulados. A escada de reclamação (degrau atual, pedido pronto, "encaminhar a advogado parceiro") é montada pelo agente e não tem rota própria: vem no relatório e no dossiê.

**h) Levantamento de danos do síndico (v1.4, aditiva; 28/11, aprovado pelo Ichiro).** O síndico abre um link com prazo para o grupo do prédio; cada apartamento declara o que perdeu; o síndico revisa e consolida no caso. Código em `backend/app/levantamento.py` (tabelas `levantamentos` e `levantamento_respostas`, no mesmo SQLite). Regra: o condomínio pede só os bens dele (áreas comuns); os bens dos moradores são pedidos de cada morador e aparecem no dossiê agrupados por apartamento. O produto não estima dano nem dá parecer jurídico.

| Rota | Corpo ou resposta |
|---|---|
| `POST /levantamentos` | `{predio_id, prazo_horas?=72 \| prazo? (ISO com fuso), sindico_apartamento?, ocorrencia_id?}` → visão do levantamento (abaixo). Sem `ocorrencia_id`, liga à ocorrência mais recente que atingiu o prédio (ou na consolidação) |
| `GET /levantamentos?predio_id=` · `GET /levantamentos/{id}` | Visão: `levantamento_id`, `token`, `link_morador` (`/morador/{token}`), `predio_id`, `ocorrencia_id`, `prazo`, `aberto`, `consolidado_em`, `respostas[]` `{resposta_id, apartamento, origem (morador\|sindico), itens[] {descricao, valor_estimado}, total, tem_foto, consentimento_lgpd, status, exemplo, atualizado_em}`, `contagem {pendente, aprovado, duvidoso}`, `total_aprovado_condominio`, `total_aprovado_moradores`, `simulacao` |
| `PATCH /levantamentos/{id}` | `{prazo?, sindico_apartamento?, ocorrencia_id?}` (estender ou encerrar: `prazo` = agora) |
| `PUT /levantamentos/{id}/sindico` | `{apartamento: "condominio" \| "<apto do síndico>", itens[]}`; entra já `aprovado`; `itens` vazio apaga |
| `PATCH /levantamentos/{id}/respostas/{resposta_id}` | `{status: aprovado \| duvidoso \| pendente}` |
| `GET /levantamentos/{id}/respostas/{resposta_id}/foto` | `{foto}` (data URL; opcional e ilustrativa) |
| `POST /levantamentos/{id}/consolidar` | `{ocorrencia_id?}`. Só `aprovado` entra. Itens de `condominio` vão para `danos[]` do dossiê do prédio (`tipo: "levantamento"`); os dos moradores vão para `danos_moradores`. Prazo vencido consolida sozinho na próxima leitura |
| `POST /levantamentos/{id}/exemplo` | Demo: 4 apartamentos com `exemplo: true`, pendentes |
| `GET /levantamentos/{id}/csv` | Exportação (extra), uma linha por item, com o status |
| `GET /levantamentos-publico/{token}?edicao_token=` | Para o morador: `nome_simulado`, `prazo`, `aberto`, `minha_resposta` |
| `PUT /levantamentos-publico/{token}` | `{apartamento, itens[], foto?, consentimento_lgpd: true, edicao_token?}` → `{resposta_id, edicao_token, ...}`. Um por apartamento, editável até o prazo só com o mesmo `edicao_token` (guardado no aparelho); outro aparelho no mesmo apto → 409; prazo vencido → 410; sem LGPD → 422 |

`GET /dossies/{ocorrencia_id}` ganha `danos_moradores` (null até consolidar): `{levantamento_id, consolidado_em, por_apartamento[] {apartamento, itens, total, origem, exemplo}, total, apartamentos, aviso}`. Páginas: `/sindico/levantamento?predio=&oc=` (área do síndico) e `/morador/{token}` (formulário), em `backend/app/static/levantamento.html`. `POST /reiniciar` também zera os levantamentos.

## 7. Variáveis de ambiente e deploy

- Nomes sugeridos: `ANTHROPIC_API_KEY`, `LLM_MODELO` (= `claude-sonnet-5-5`), `BACKEND_URL`, `FRONT_URL` (para o CORS), `SEED` (= 20260729), `PASTA_DADOS`.
- `.env` nunca vai para o git; `.env.example` vai, sem segredo.
- **Deploy público obrigatório** (regra oficial): back FastAPI e front React em Render, Railway ou similar, com `ANTHROPIC_API_KEY` só no servidor. WebSocket no mesmo serviço do back; se o serviço não aceitar WebSocket, SSE e depois `GET /estado` a cada 2 s. Primeiro deploy no checkpoint das 12h30, para descobrir cedo o que quebra.
- O agente roda ao vivo a cada queda; as ferramentas de contexto leem o snapshot de `/data` (29/07/2026, recortado no dia) e marcam a origem. **Nenhuma resposta do LLM é gravada e mostrada como ao vivo.**
- Um disparo de queda por vez no deploy ("Reiniciar" antes do próximo) e limite de disparos por minuto, para proteger os créditos quando vários jurados testarem juntos.
- O mapa usa os tiles do OpenStreetMap direto, com atribuição (os tiles recoloridos ficam fora do repositório).

## 8. Por que o MVP já é compatível com o sensor real

O sensor do modelo de negócio entra pelo mesmo contrato `POST /eventos` (`trecho_id`, `heartbeat`, `last_gasp`, `energia_voltou`, `tensao_v`). O simulador e o notebook-sensor falam **exatamente** esse contrato. Trocar o simulador por um sensor físico não muda o back, o agente nem o front: muda só quem envia o evento (e o `canal`).

## 9. Stack de produção (roadmap, proposta; não construir no evento)

| Camada | Proposta | Por quê |
|---|---|---|
| Hardware | ESP32 + ZMPT101B (tensão) ou PZEM-004T (tensão, corrente, potência), com bateria ou supercapacitor para o `last_gasp` | Peças de prateleira; o capacitor segura o envio depois que a luz cai |
| Custo estimado | R$100 a R$150 por sensor só com Wi-Fi; ~R$200 a R$300 com módulo celular, bateria e caixa (estimativas a conferir com cotação). Prédio sem internet no nobreak paga +R$20/mês pelo 4G (`10` §Premissas); em comodato na assinatura | Coerente com `10-mercado-e-estrategia.md` |
| Conectividade | Wi-Fi do prédio + LoRaWAN ou NB-IoT/4G como canal do `last_gasp` | O Wi-Fi cai junto com a luz |
| Ingestão | Broker MQTT, com uma ponte que publica no mesmo `POST /eventos` (ou no mesmo schema) | Escala para milhares de sensores sem mudar o contrato |
| Armazenamento | Banco de séries temporais (TimescaleDB ou similar) para a tensão; o relacional fica para ocorrências | Tensão a cada heartbeat vira série longa |
| Gestão de dispositivos | Cadastro por `ponto_id` e `trecho_id`, atualização remota de firmware (OTA), alerta de sensor mudo (regra R1) | Frota em propriedade de terceiros |
| Segurança | Um token por dispositivo, revogável; TLS onde o canal permitir | Sensor falso não pode abrir ocorrência |
| Sensor de nível d'água em câmara subterrânea | Boia ou ultrassônico com LoRa, evento `nivel_agua` no mesmo formato | Só com parceria da distribuidora |

## v1.4 · Agente v1 (28/11, branch `feat/agente-v1`, aditivo)

Nada da v1.3 muda. Entram:
- `ocorrencia.caso`: a entrega do agente (`entregar_caso`): `caso {tem_caso, motivo, degrau_atual, proximo_passo}`, `fortalece_o_caso[]` (as 4 provas), `forca_da_prova {nivel, provas_com_evidencia, de}` (calculada pelo backend), `casos_semelhantes[]` (com `em_comum`), `falta_de_prova[]`, `relatorio_texto`, `pendencias[]`, `pedidos {degrau: {texto, prazos, fonte_prazos, preparado_em}}`, `pergunta_ao_sindico`, `historico[]`.
- `POST /caso/{ocorrencia_id}/degrau` `{degrau: ressarcimento | ouvidoria | aneel_procon | advogado_parceiro}` → 202: o agente prepara o degrau numa execução curta e publica `caso_atualizado`. 409 se o agente ainda estiver trabalhando.
- `GET /registros/{incidente_id}`: registro independente só de acréscimo; cada item tem o hash do anterior.
- WebSocket: `caso_pronto` (missão completa) e `caso_atualizado` (degrau pedido ou energia voltou). `agente_passo` e `agente_erro` ganham `gatilho` nas atualizações.
- Gatilhos sem LLM: adesão à ação conjunta e causa confirmada entram só no registro.
- `GET /agente/uso`: tokens de cada execução do agente (missão e atualizações) desde o último deploy, com estimativa em US$; o valor exato fica no console da Anthropic. A missão usa `LLM_MODELO` (Sonnet 5.5) e as atualizações curtas usam `LLM_MODELO_ATUALIZACAO` (Haiku 5.5).
