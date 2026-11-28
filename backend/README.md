# Backend BREU

FastAPI + SQLite + WebSocket. Ingestão → agrupador → agente (LLM orquestra, motor calcula) → API mock da concessionária/Comlurb.

## Rodar local
```bash
cd backend
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt   # requirements.txt + pytest
cp ../.env.example ../.env   # coloque a ANTHROPIC_API_KEY
.venv/bin/uvicorn app.main:app --reload --port 8000
```
Docs interativos: http://localhost:8000/docs

## Testar o fluxo da demo
```bash
curl -X POST localhost:8000/simulador/vendaval      # derruba trafo-lrj-07 e 08 (18 pontos, 9 prédios)
curl localhost:8000/estado                           # pontos, incidentes, ocorrências, relatos
curl localhost:8000/ocorrencias                      # o que o agente mandou à "Light" (simulação)
curl -X POST localhost:8000/simulador/religar        # energia volta, ocorrência ganha fim e duração
curl -X POST localhost:8000/reiniciar                # zera tudo antes do próximo disparo
.venv/bin/python -m pytest -q tests                  # motor (caso 97,6% / 0,85) + fumaça da API
```
Outros cenários: `POST /simulador/predio` (falha local, R3), `POST /simulador/oscilacao?alvo=trafo-lrj-06`, `POST /simulador/derrubar?alvo=trafo-lrj-05`.
CLI que manda por HTTP: `python ../sensor/simulador.py vendaval --url http://localhost:8000`.

## Rotas
| Rota | O quê |
|---|---|
| `POST /eventos` · `GET /eventos` | contrato v1 §5.1 |
| `POST /relatos` | §5.4 + resposta §5.6d; `canal: sindico` com `predio_id` (v1.2) |
| `POST/GET /ocorrencias`, `GET/PATCH /ocorrencias/{id}` | mock da concessionária; PATCH com `causa_confirmada` soma w nas contagens do trecho |
| `GET /comlurb/pedidos` | mock da Comlurb |
| `GET /estado`, `GET /incidentes` | estado inicial / plano B do WebSocket |
| `WS /ws` | `ponto_atualizado`, `incidente_aberto`, `agente_passo`, `ocorrencia_enviada`, `relato_recebido`, `causa_confirmada`, `energia_voltou`, `agente_erro` |
| `POST /agente/{incidente_id}/rodar` | "tente de novo" se o agente falhou |
| `GET /motor/prior/{trecho_id}` | prior do trecho (auditoria) |
| `GET /app` · `GET /m` | front completo · front mobile (390 px; o `/app` manda celulares para o `/m`, `?completa=1` força o completo; `/m?morador` é só a página "Estou sem luz") |

## Variáveis
`ANTHROPIC_API_KEY`, `LLM_MODELO` (claude-sonnet-5-5), `LLM_ESFORCO` (low), `SEED` (20260729), `FRONT_URL` (CORS), `BACKEND_URL`, `SNAPSHOT_INSTANTE` (2026-07-29T17:00:00-03:00), `SIMULADOR_AUTO` (1 = heartbeats), `HEARTBEAT_S` (10), `LIMITE_DISPAROS_MIN` (6), `AGRUPADOR_RAIO_M` (500), `AGRUPADOR_JANELA_S` (120), `AGRUPADOR_ESPERA_S` (3), `PASTA_DADOS_BRUTOS` (dataset/), `DB_PATH` (backend/estado.db). Lista comentada em [`.env.example`](../.env.example).

## Arduino
`python ../hardware/arduino/ponte.py --url http://localhost:8000/eventos` funciona sem mudança (canal `lora`, trecho `trafo-lrj-07`).
