"""Backend BREU — ingestão de eventos, estado ao vivo e tempo real."""
import asyncio
import os
from pathlib import Path

# .env local (nunca vai para o git); no deploy as variáveis vêm do serviço.
for _env in (Path(__file__).resolve().parents[1] / ".env", Path(__file__).resolve().parents[2] / ".env"):
    if _env.exists():
        for _l in _env.read_text().splitlines():
            if "=" in _l and not _l.lstrip().startswith("#"):
                _k, _v = _l.split("=", 1)
                if _v.strip():
                    os.environ.setdefault(_k.strip(), _v.strip())
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from . import db
from .agrupador import Agrupador
from .agente import Agente
from .contratos import STATUS_POR_TIPO, Evento, PatchOcorrencia, Relato
from .motor import CATEGORIAS, Motor
from .ocorrencias import Repositorio
from .prova import Prova, casos_semelhantes
from .agrupador import distancia_m
from .simulador import PONTOS, TRECHOS, Simulador
from .tempo_real import agora_iso, hub


async def _enviar_simulado(dado: dict) -> None:
    await ingerir(Evento(**dado))

sim = Simulador(_enviar_simulado)


@asynccontextmanager
async def ciclo_de_vida(_app):
    if os.getenv("SIMULADOR_AUTO", "1") != "0":
        sim.ligar_heartbeats(float(os.getenv("HEARTBEAT_S", "10")))
    yield

app = FastAPI(title="BREU backend", version=os.getenv("RENDER_GIT_COMMIT", "0.2")[:7], lifespan=ciclo_de_vida)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o for o in os.getenv("FRONT_URL", "*").split(",") if o],
    allow_methods=["*"],
    allow_headers=["*"],
)

con = db.conectar()
db.iniciar(con)
agrupador = Agrupador(con, hub.publicar)
motor = Motor(con)
repo = Repositorio(con)
agente = Agente(con, motor, agrupador, repo, hub.publicar)
agrupador.ao_abrir.append(agente.ao_abrir_incidente)
prova = Prova(con, agrupador, repo, hub.publicar)
agente.prova = prova


async def _fechar_ocorrencia(inc: dict) -> None:
    oc = repo.ocorrencia_do_incidente(inc["incidente_id"])
    if oc:
        repo.atualizar_ocorrencia(oc["ocorrencia_id"], {"fim": inc["fim"], "duracao_min": inc["duracao_min"]})

agrupador.ao_fechar.append(_fechar_ocorrencia)

# Levantamento de danos do síndico (contrato v1.4, aditivo; rotas em levantamento.py)
from .levantamento import criar_router as _lev_router  # noqa: E402
lev = _lev_router(con, repo, prova, agrupador)
app.include_router(lev)


async def _agente_energia_voltou(inc: dict) -> None:
    # Em segundo plano: a volta da energia não espera o LLM.
    asyncio.create_task(agente.ao_energia_voltou(inc))

agrupador.ao_fechar.append(_agente_energia_voltou)


@app.get("/saude")
def saude():
    """Health check do Render. Nunca devolve o valor da chave."""
    return {"status": "ok", "versao": app.version,
            "agente": "configurado" if os.getenv("ANTHROPIC_API_KEY") else "sem_chave"}


@app.get("/api")
def raiz():
    return {"ok": True, "servico": "BREU backend", "versao": app.version}


@app.post("/eventos", status_code=201)
async def receber_evento(ev: Evento):
    return await ingerir(ev)


async def ingerir(ev: Evento) -> dict:
    ts = ev.timestamp.isoformat()
    recebido = agora_iso()
    cur = con.execute(
        """INSERT INTO eventos (ponto_id, predio_id, trecho_id, tipo, lat, lon,
           tensao_v, bateria_sensor_pct, canal, timestamp, recebido_em)
           VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
        (ev.ponto_id, ev.predio_id, ev.trecho_id, ev.tipo, ev.lat, ev.lon,
         ev.tensao_v, ev.bateria_sensor_pct, ev.canal, ts, recebido),
    )
    anterior = con.execute(
        "SELECT status, sem_energia_desde FROM pontos WHERE ponto_id=?", (ev.ponto_id,)
    ).fetchone()
    status = STATUS_POR_TIPO[ev.tipo]
    # Heartbeat de um ponto sem energia não o religa: só energia_voltou religa.
    if ev.tipo == "heartbeat" and anterior and anterior["status"] == "sem_energia":
        status = "sem_energia"
    if ev.tipo == "last_gasp":
        desde = ts if not (anterior and anterior["sem_energia_desde"]) else anterior["sem_energia_desde"]
    elif status == "sem_energia":
        desde = anterior["sem_energia_desde"]
    else:
        desde = None
    con.execute(
        """INSERT INTO pontos (ponto_id, predio_id, trecho_id, lat, lon, status, tensao_v,
             bateria_sensor_pct, canal, ultimo_evento, ultimo_contato, sem_energia_desde)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
           ON CONFLICT(ponto_id) DO UPDATE SET predio_id=excluded.predio_id,
             trecho_id=excluded.trecho_id, lat=excluded.lat, lon=excluded.lon,
             status=excluded.status, tensao_v=excluded.tensao_v,
             bateria_sensor_pct=excluded.bateria_sensor_pct, canal=excluded.canal,
             ultimo_evento=excluded.ultimo_evento, ultimo_contato=excluded.ultimo_contato,
             sem_energia_desde=excluded.sem_energia_desde""",
        (ev.ponto_id, ev.predio_id, ev.trecho_id, ev.lat, ev.lon, status, ev.tensao_v,
         ev.bateria_sensor_pct, ev.canal, ev.tipo, ts, desde),
    )
    con.commit()
    mudou = not anterior or anterior["status"] != status or ev.tipo != "heartbeat"
    if mudou:
        await hub.publicar("ponto_atualizado", ponto_id=ev.ponto_id, trecho_id=ev.trecho_id,
                           status=status, tensao_v=ev.tensao_v)
    if ev.tipo == "last_gasp":
        agrupador.ao_last_gasp()
    elif ev.tipo == "energia_voltou" and anterior and anterior["status"] == "sem_energia":
        await agrupador.ao_energia_voltou(ev.ponto_id, ev.trecho_id, ts)
    return {"id": cur.lastrowid, "recebido_em": recebido, "status_ponto": status}


@app.get("/eventos")
def listar_eventos(
    trecho_id: str | None = None,
    ponto_id: str | None = None,
    tipo: str | None = None,
    limite: int = Query(100, le=2000),
):
    sql, args = "SELECT * FROM eventos WHERE 1=1", []
    for campo, valor in (("trecho_id", trecho_id), ("ponto_id", ponto_id), ("tipo", tipo)):
        if valor:
            sql += f" AND {campo}=?"
            args.append(valor)
    sql += " ORDER BY id DESC LIMIT ?"
    args.append(limite)
    return [dict(r) for r in con.execute(sql, args)]


@app.get("/incidentes")
def listar_incidentes(abertos: bool = False):
    return agrupador.listar(so_abertos=abertos)


@app.get("/estado")
def estado():
    """Estado inicial do mapa e plano B do WebSocket (§5.6)."""
    pontos = [dict(r) for r in con.execute("SELECT * FROM pontos ORDER BY ponto_id")]
    return {"pontos": pontos, "incidentes": agrupador.listar(so_abertos=True),
            "ocorrencias": repo.listar_ocorrencias(), "relatos": repo.relatos(),
            "timestamp": agora_iso()}


# ---------- simulador (tudo rotulado como simulado) ----------
_disparo = asyncio.Lock()
_ultimos_disparos: list[float] = []
LIMITE_POR_MIN = int(os.getenv("LIMITE_DISPAROS_MIN", "6"))


@app.get("/simulador/pontos")
def simulador_pontos():
    return {"simulado": True, "trechos": {k: {"lat": v[0], "lon": v[1]} for k, v in TRECHOS.items()},
            "pontos": PONTOS}


@app.post("/simulador/{cenario}", status_code=202)
async def simulador_disparar(cenario: str, alvo: str | None = None):
    """cenario: vendaval | predio | oscilacao | derrubar | religar. `alvo` = trecho_id ou predio_id."""

    if cenario not in {"vendaval", "predio", "oscilacao", "derrubar", "religar"}:
        raise HTTPException(404, "cenário desconhecido")
    if alvo and cenario in {"derrubar", "oscilacao"} and alvo not in TRECHOS:
        raise HTTPException(422, "trecho desconhecido")
    agora = time.time()
    _ultimos_disparos[:] = [t for t in _ultimos_disparos if agora - t < 60]
    if cenario != "religar":
        if sim.sem_luz:
            raise HTTPException(409, "já existe uma queda em andamento; use Religar ou Reiniciar antes")
        if _disparo.locked():
            raise HTTPException(409, "um disparo já está rodando")
        if len(_ultimos_disparos) >= LIMITE_POR_MIN:
            raise HTTPException(429, "limite de disparos por minuto atingido")
        _ultimos_disparos.append(agora)

    async def rodar():
        async with _disparo:
            await sim.rodar(cenario, alvo)

    asyncio.create_task(rodar())
    return {"simulado": True, "cenario": cenario, "alvo": alvo, "aceito_em": agora_iso()}


@app.post("/reiniciar")
def reiniciar():
    """Zera o estado da demo ("Reiniciar" antes do próximo disparo)."""
    sim.sem_luz.clear()
    db.zerar(con)
    agrupador.zerar()
    repo.zerar()
    prova.zerar()
    lev.zerar()
    motor.semear()
    return {"ok": True}


@app.websocket("/ws")
async def ws(websocket: WebSocket):
    await hub.entrar(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        hub.sair(websocket)


# ---------- API mock da concessionária (SIMULAÇÃO) ----------
@app.post("/ocorrencias", status_code=201)
async def criar_ocorrencia(oc: dict):
    if not oc.get("ocorrencia_id"):
        oc["ocorrencia_id"] = repo.nova_ocorrencia_id(agora_iso()[:10])
    salvo = repo.criar_ocorrencia(oc, oc.get("incidente_id"))
    await hub.publicar("ocorrencia_enviada", **salvo)
    return {"protocolo": salvo["protocolo"], "recebido_em": salvo["recebido_em"], "simulacao": True}


@app.get("/ocorrencias")
def listar_ocorrencias():
    return repo.listar_ocorrencias()


@app.get("/ocorrencias/{oc_id}")
def obter_ocorrencia(oc_id: str):
    oc = repo.obter_ocorrencia(oc_id)
    if not oc:
        raise HTTPException(404, "ocorrência não encontrada")
    return oc


@app.patch("/ocorrencias/{oc_id}")
async def patch_ocorrencia(oc_id: str, p: PatchOcorrencia):
    oc = repo.obter_ocorrencia(oc_id)
    if not oc:
        raise HTTPException(404, "ocorrência não encontrada")
    campos = p.model_dump(exclude_none=True)
    w = 0.0
    if p.causa_confirmada:
        if p.causa_confirmada not in CATEGORIAS:
            raise HTTPException(422, f"causa_confirmada precisa ser uma de {CATEGORIAS}")
        if not p.confirmado_por:
            raise HTTPException(422, "confirmado_por é obrigatório com causa_confirmada")
        campos.setdefault("confirmado_em", agora_iso())
        nivel = "confirmada_concessionaria" if p.confirmado_por == "concessionaria" else "confirmada_sindico"
        campos["causa_provavel"] = {**oc["causa_provavel"], "nivel_confirmacao": nivel}
        trecho = (oc.get("trecho_ids") or [None])[0]
        if trecho:
            w = motor.registrar_confirmacao(trecho, p.causa_confirmada, p.confirmado_por)
    oc = repo.atualizar_ocorrencia(oc_id, campos)
    if p.causa_confirmada and oc.get("incidente_id"):
        prova.registrar(oc["incidente_id"], "confirmacao",
                        {"causa_confirmada": p.causa_confirmada, "confirmado_por": p.confirmado_por, "peso_aprendizado": w})
    if p.causa_confirmada:
        await hub.publicar("causa_confirmada", ocorrencia_id=oc_id, causa_confirmada=p.causa_confirmada,
                           confirmado_por=p.confirmado_por, confirmado_em=oc["confirmado_em"], peso_aprendizado=w)
    return oc


@app.get("/comlurb/pedidos")
def pedidos_comlurb():
    return repo.listar_pedidos_comlurb()


@app.get("/motor/prior/{trecho_id}")
def prior_trecho(trecho_id: str):
    return motor.prior(trecho_id)


# ---------- relato "Estou sem luz" ----------
# Endereço → coordenada por lista fixa de ruas (sem serviço externo). Plácido pode trocar por /data.
RUAS = {"rua das laranjeiras": (-22.93800, -43.19110), "rua pires de almeida": (-22.93845, -43.19225),
        "rua general glicerio": (-22.93845, -43.19225), "rua cardoso junior": (-22.93664, -43.18984),
        "rua alice": (-22.93525, -43.19377), "rua gago coutinho": (-22.93122, -43.18108),
        "rua ipiranga": (-22.93330, -43.18500), "rua soares cabral": (-22.93567, -43.18591),
        "rua pereira da silva": (-22.93094, -43.19014)}


def _geocodificar(endereco: str):
    import unicodedata
    e = unicodedata.normalize("NFKD", endereco.lower()).encode("ascii", "ignore").decode().replace("r.", "rua")
    for rua, coord in RUAS.items():
        if rua.replace("rua ", "") in e:
            return coord
    return None


@app.post("/relatos", status_code=201)
async def receber_relato(r: Relato):
    from datetime import datetime as _dt
    if r.origem_local == "endereco" and (r.lat is None or r.lon is None):
        coord = _geocodificar(r.endereco or "")
        if not coord:
            raise HTTPException(422, "endereço fora da lista de ruas de Laranjeiras")
        r.lat, r.lon = coord
    if r.lat is None or r.lon is None:
        raise HTTPException(422, "lat/lon obrigatórios com origem_local=gps")
    ts = (r.timestamp.isoformat() if r.timestamp else agora_iso())
    # incidente aberto mais perto (até 500 m do polígono)
    inc = None
    for i in agrupador.listar(so_abertos=True):
        if min(distancia_m((r.lat, r.lon), tuple(p)) for p in i["poligono"]) <= 500:
            inc = i
            break
    oc = repo.ocorrencia_do_incidente(inc["incidente_id"]) if inc else None
    oc_id = oc["ocorrencia_id"] if oc else None
    ja = con.execute("SELECT relato_id FROM relatos WHERE dispositivo_id=? AND COALESCE(incidente_id,'')=?",
                     (r.dispositivo_id, inc["incidente_id"] if inc else "")).fetchone()
    if ja:
        relato_id, ja_relatado = ja["relato_id"], True
    else:
        n = con.execute("SELECT COUNT(*) FROM relatos").fetchone()[0] + 1
        relato_id, ja_relatado = r.relato_id or f"rel-{n:04d}", False
        con.execute("INSERT INTO relatos VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (relato_id, r.dispositivo_id, r.canal, r.origem_local, r.lat, r.lon, ts, r.predio_id,
                     oc_id, inc["incidente_id"] if inc else None, agora_iso()))
        con.commit()
        await hub.publicar("relato_recebido", relato_id=relato_id, lat=r.lat, lon=r.lon,
                           origem_local=r.origem_local, canal=r.canal, incidente_id=inc["incidente_id"] if inc else None)
    t = _dt.fromisoformat(ts).timestamp()
    vizinhos = sum(1 for x in repo.relatos() if x["relato_id"] != relato_id
                   and distancia_m((r.lat, r.lon), (x["lat"], x["lon"])) <= 500
                   and abs(_dt.fromisoformat(x["timestamp"]).timestamp() - t) <= 600)
    causa = None
    if oc:
        cp = oc["causa_provavel"]
        causa = {"categoria": cp["categoria"], "confianca": cp["confianca"],
                 "nivel_confirmacao": cp.get("nivel_confirmacao", "estimada")}
    return {"relato_id": relato_id, "recebido_em": agora_iso(), "ja_relatado": ja_relatado,
            "vizinhos_na_area": vizinhos, "ocorrencia_id": oc_id, "incidente_id": inc["incidente_id"] if inc else None,
            "causa": causa, "protocolo": oc["protocolo"] if oc else None,
            "poligono": inc["poligono"] if inc else None, "previsao_volta": None,
            "mensagem": (oc or {}).get("mensagem_relato") or
                        ("Recebemos seu relato. Os sensores já registraram a queda na sua área e o diagnóstico está em andamento."
                         if inc else "Recebemos seu relato. Ainda não há queda registrada pelos sensores na sua área.")}


@app.post("/agente/{incidente_id}/rodar", status_code=202)
async def rodar_agente(incidente_id: str):
    """'Tente de novo' depois de 'agente indisponível'."""
    inc = agrupador.obter(incidente_id)
    if not inc:
        raise HTTPException(404, "incidente não encontrado")
    if repo.ocorrencia_do_incidente(incidente_id):
        raise HTTPException(409, "ocorrência já enviada para este incidente")
    asyncio.create_task(agente.ao_abrir_incidente(inc))
    return {"ok": True, "incidente_id": incidente_id}


from fastapi.responses import FileResponse  # noqa: E402


@app.get("/debug", include_in_schema=False)
def debug():
    """Front de DEBUG do Samuel (não é o front oficial)."""
    return FileResponse(Path(__file__).parent / "static" / "debug.html", headers={"Cache-Control": "no-store"})


# ---------- pivô: prova e ação conjunta (contrato v1.3, proposta) ----------
@app.get("/dossies/{oc_id}")
def obter_dossie(oc_id: str, predio_id: str | None = None):
    d = prova.dossie(oc_id, predio_id)
    if not d:
        raise HTTPException(404, "ocorrência ou incidente não encontrado")
    d["danos_moradores"] = lev.anexo(oc_id, d["predio_id"])  # v1.4: levantamento consolidado ou null
    return d


@app.patch("/dossies/{oc_id}")
def patch_dossie(oc_id: str, corpo: dict):
    if not corpo.get("predio_id"):
        raise HTTPException(422, "predio_id é obrigatório")
    if not repo.obter_ocorrencia(oc_id):
        raise HTTPException(404, "ocorrência não encontrada")
    danos = prova.salvar_danos(oc_id, corpo["predio_id"], corpo.get("danos") or [])
    return {"ocorrencia_id": oc_id, "predio_id": corpo["predio_id"], "danos": danos}


@app.get("/acao-conjunta/{inc_id}")
def obter_acao(inc_id: str):
    a = prova.acao_conjunta(inc_id)
    if not a:
        raise HTTPException(404, "incidente não encontrado")
    return a


@app.post("/acao-conjunta/{inc_id}/adesao")
async def aderir(inc_id: str, corpo: dict):
    a = await prova.aderir(inc_id, corpo.get("predio_id", ""))
    if not a:
        raise HTTPException(404, "incidente ou prédio não encontrado")
    # Adesão não gasta LLM: o dossiê conjunto é recalculado pelas rotas e a adesão vai para o registro.
    prova.registrar(inc_id, "adesao", {"predio_id": corpo.get("predio_id"), "aderiram": a["aderiram"]})
    return a


DEGRAU_FATO = {
    "ressarcimento": "o síndico pediu o pedido de ressarcimento de danos elétricos à distribuidora, com os danos que informou",
    "ouvidoria": "o síndico informou que o pedido de ressarcimento foi negado ou ficou sem resposta; preparar a reclamação à ouvidoria",
    "aneel_procon": "o síndico quer reclamar à ANEEL e ao Procon depois da ouvidoria",
    "advogado_parceiro": "o síndico quer encaminhar o dossiê a advogado ou associação parceira",
}


@app.post("/caso/{oc_id}/degrau", status_code=202)
async def preparar_degrau(oc_id: str, corpo: dict):
    """Botões da escada em "Seu caso": o agente prepara o degrau (execução curta, ao vivo)."""
    degrau = corpo.get("degrau")
    if degrau not in DEGRAU_FATO:
        raise HTTPException(422, f"degrau precisa ser um de {list(DEGRAU_FATO)}")
    oc = repo.obter_ocorrencia(oc_id)
    if not oc or not oc.get("caso"):
        raise HTTPException(404, "ocorrência sem caso entregue")
    inc = agrupador.obter(oc["incidente_id"])
    if not inc:
        raise HTTPException(404, "incidente não encontrado")
    if inc["incidente_id"] in agente.em_execucao:
        raise HTTPException(409, "o agente ainda está trabalhando neste caso")
    danos = {p: len(prova.danos(oc_id, p)) for p in inc["predio_ids"]}
    asyncio.create_task(agente.atualizar(inc, "degrau", DEGRAU_FATO[degrau],
                                         {"degrau_pedido": degrau, "itens_de_dano_por_predio": danos}))
    return {"ok": True, "degrau": degrau}


@app.get("/acao-conjunta/{inc_id}/dossie")
def dossie_conjunto(inc_id: str):
    d = prova.dossie_conjunto(inc_id)
    if not d:
        raise HTTPException(404, "sem ocorrência para este incidente")
    return d


@app.get("/agente/uso")
def uso_agente():
    """Tokens de cada execução do agente desde o último deploy (estimativa em US$; o valor exato está no console)."""
    execs = agente.uso
    tot = {k: sum(e[k] for e in execs) for k in ("chamadas", "entrada", "saida", "cache_leitura", "cache_escrita")}
    est = [e["estimativa_usd"] for e in execs if e.get("estimativa_usd") is not None]
    return {"execucoes": execs, "total": {**tot, "estimativa_usd": round(sum(est), 4)}}


@app.get("/registros/{inc_id}")
def listar_registros(inc_id: str):
    """Registro independente do incidente: só de acréscimo, cada item com o hash do anterior."""
    return prova.registros(inc_id)


@app.get("/casos-semelhantes")
def listar_casos(categoria: str | None = None, dano: str | None = None):
    return casos_semelhantes(categoria, dano)


@app.get("/app", include_in_schema=False)
@app.get("/semluz", include_in_schema=False)
def front():
    return FileResponse(Path(__file__).parent / "static" / "app.html", headers={"Cache-Control": "no-store"})


@app.get("/m", include_in_schema=False)
def front_mobile():
    """Front mobile (390 px): mesmas rotas e o mesmo WebSocket do /app."""
    return FileResponse(Path(__file__).parent / "static" / "mobile.html", headers={"Cache-Control": "no-store"})


@app.get("/", include_in_schema=False)
def inicio():
    from fastapi.responses import RedirectResponse
    return RedirectResponse("/app")
