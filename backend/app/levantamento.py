"""Levantamento de danos (contrato v1.4, aditivo): o síndico abre um link com prazo,
cada apartamento declara o que queimou, o síndico revisa e consolida no caso.

Regra jurídica do produto: o condomínio pede só os bens dele (áreas comuns). Os bens dos
moradores são pedidos de cada morador; no dossiê aparecem agrupados por apartamento, para o
pedido conjunto ou individual. O produto não estima dano nem dá parecer jurídico.
"""
import csv
import io
import json
import secrets
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, Response
from pathlib import Path

from .tempo_real import BRT, agora_iso

ESQUEMA = """
CREATE TABLE IF NOT EXISTS levantamentos (
  levantamento_id TEXT PRIMARY KEY, token TEXT UNIQUE NOT NULL, predio_id TEXT NOT NULL,
  ocorrencia_id TEXT, sindico_apartamento TEXT, prazo TEXT NOT NULL, criado_em TEXT NOT NULL,
  consolidado_em TEXT
);
CREATE TABLE IF NOT EXISTS levantamento_respostas (
  resposta_id TEXT PRIMARY KEY, levantamento_id TEXT NOT NULL, apartamento TEXT NOT NULL,
  origem TEXT NOT NULL, itens TEXT NOT NULL, foto TEXT, consentimento_lgpd INTEGER NOT NULL,
  status TEXT NOT NULL, edicao_token TEXT NOT NULL, exemplo INTEGER NOT NULL DEFAULT 0,
  enviado_em TEXT NOT NULL, atualizado_em TEXT NOT NULL,
  UNIQUE (levantamento_id, apartamento)
);
"""
CONDOMINIO = "condominio"  # apartamento reservado às áreas comuns (bens do condomínio)
STATUS = {"pendente", "aprovado", "duvidoso"}
FOTO_MAX = 1_500_000  # data URL; foto é opcional e ilustrativa no MVP
EXEMPLO = [  # dados de demonstração, sempre com exemplo=1
    ("101", [("Geladeira", 2800)]), ("203", [("TV e roteador", 3100)]),
    ("302", [("Ar-condicionado", 2400), ("Comida perdida", 450)]), ("404", [("Notebook", 4200)]),
]


def _agora() -> datetime:
    return datetime.now(BRT)


def _apto(a: str) -> str:
    a = (a or "").strip().lower().removeprefix("apto").removeprefix("ap").strip(" .")
    if not a or len(a) > 12:
        raise HTTPException(422, "apartamento inválido")
    return a


def _itens(itens: list) -> list[dict]:
    out = []
    for i in itens or []:
        desc = str(i.get("descricao") or "").strip()[:120]
        if not desc:
            continue
        v = i.get("valor_estimado")
        try:
            v = round(float(v), 2) if v not in (None, "") else None
        except (TypeError, ValueError):
            raise HTTPException(422, f"valor inválido em '{desc}'")
        if v is not None and not (0 <= v <= 1_000_000):
            raise HTTPException(422, f"valor fora do intervalo em '{desc}'")
        out.append({"descricao": desc, "valor_estimado": v})
    if not out:
        raise HTTPException(422, "informe pelo menos um item com descrição")
    return out


def criar_router(con, repo, prova, agrupador) -> APIRouter:
    con.executescript(ESQUEMA)
    con.commit()
    r = APIRouter()

    def _lev(lid: str) -> dict:
        row = con.execute("SELECT * FROM levantamentos WHERE levantamento_id=?", (lid,)).fetchone()
        if not row:
            raise HTTPException(404, "levantamento não encontrado")
        return dict(row)

    def _por_token(token: str) -> dict:
        row = con.execute("SELECT * FROM levantamentos WHERE token=?", (token,)).fetchone()
        if not row:
            raise HTTPException(404, "link inválido ou encerrado")
        return dict(row)

    def _aberto(lev: dict) -> bool:
        return not lev["consolidado_em"] and datetime.fromisoformat(lev["prazo"]) > _agora()

    def _respostas(lid: str, com_foto=False) -> list[dict]:
        out = []
        for x in con.execute("SELECT * FROM levantamento_respostas WHERE levantamento_id=? ORDER BY apartamento", (lid,)):
            d = dict(x)
            d["itens"] = json.loads(d["itens"])
            d["total"] = round(sum(i["valor_estimado"] or 0 for i in d["itens"]), 2)
            d["consentimento_lgpd"] = bool(d["consentimento_lgpd"])
            d["exemplo"] = bool(d["exemplo"])
            d["tem_foto"] = bool(d["foto"])
            d.pop("edicao_token")
            if not com_foto:
                d.pop("foto")
            out.append(d)
        return out

    def _oc_padrao(predio_id: str) -> str | None:
        """Ocorrência mais recente que atingiu o prédio (para ligar o levantamento ao caso)."""
        ocs = repo.listar_ocorrencias()  # mais recente primeiro
        for oc in ocs:
            inc = agrupador.obter(oc["incidente_id"]) if oc.get("incidente_id") else None
            if inc and predio_id in inc["predio_ids"]:
                return oc["ocorrencia_id"]
        return None

    def _consolidar(lev: dict, quando: str | None = None) -> dict:
        oc = lev["ocorrencia_id"] or _oc_padrao(lev["predio_id"])
        if not oc:
            raise HTTPException(409, "ainda não há ocorrência para este prédio; derrube um trecho no mapa primeiro")
        resp = [x for x in _respostas(lev["levantamento_id"]) if x["status"] == "aprovado"]
        # Bens do condomínio entram nos danos do próprio pedido (tabela danos, via Prova).
        cond = [x for x in resp if x["apartamento"] == CONDOMINIO]
        if cond:
            atuais = [d for d in prova.danos(oc, lev["predio_id"]) if d.get("tipo") != "levantamento"]
            novos = [{"tipo": "levantamento", "descricao": i["descricao"],
                      "valor_estimado_pelo_sindico": i["valor_estimado"], "comprovante_url": None}
                     for x in cond for i in x["itens"]]
            prova.salvar_danos(oc, lev["predio_id"], atuais + novos)
        con.execute("UPDATE levantamentos SET consolidado_em=?, ocorrencia_id=? WHERE levantamento_id=?",
                    (quando or agora_iso(), oc, lev["levantamento_id"]))
        con.commit()
        return _lev(lev["levantamento_id"])

    def _auto(lev: dict) -> dict:
        """Prazo vencido sem consolidar: consolida sozinho com os aprovados."""
        if not lev["consolidado_em"] and datetime.fromisoformat(lev["prazo"]) <= _agora():
            try:
                return _consolidar(lev, lev["prazo"])
            except HTTPException:
                return lev
        return lev

    def _visao(lev: dict) -> dict:
        resp = _respostas(lev["levantamento_id"])
        apr = [x for x in resp if x["status"] == "aprovado"]
        return {**lev, "aberto": _aberto(lev), "link_morador": f"/morador/{lev['token']}",
                "respostas": resp,
                "contagem": {s: sum(x["status"] == s for x in resp) for s in STATUS},
                "total_aprovado_condominio": round(sum(x["total"] for x in apr if x["apartamento"] == CONDOMINIO), 2),
                "total_aprovado_moradores": round(sum(x["total"] for x in apr if x["apartamento"] != CONDOMINIO), 2),
                "simulacao": True}

    def _gravar(lev, apartamento, origem, itens, foto, consentimento, status, edicao_token, exemplo=False):
        if foto and (not str(foto).startswith("data:image/") or len(foto) > FOTO_MAX):
            raise HTTPException(422, "foto precisa ser imagem de até ~1 MB")
        ja = con.execute("SELECT resposta_id, edicao_token FROM levantamento_respostas WHERE levantamento_id=? AND apartamento=?",
                         (lev["levantamento_id"], apartamento)).fetchone()
        agora = agora_iso()
        if ja:
            if origem == "morador" and ja["edicao_token"] != edicao_token:
                raise HTTPException(409, "este apartamento já respondeu de outro aparelho; fale com o síndico")
            con.execute("""UPDATE levantamento_respostas SET itens=?, foto=COALESCE(?, foto), consentimento_lgpd=?,
                           status=?, atualizado_em=? WHERE resposta_id=?""",
                        (json.dumps(itens, ensure_ascii=False), foto, int(consentimento), status, agora, ja["resposta_id"]))
            rid, tok = ja["resposta_id"], ja["edicao_token"]
        else:
            rid, tok = "resp-" + secrets.token_hex(4), edicao_token or secrets.token_urlsafe(12)
            con.execute("INSERT INTO levantamento_respostas VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                        (rid, lev["levantamento_id"], apartamento, origem, json.dumps(itens, ensure_ascii=False),
                         foto, int(consentimento), status, tok, int(exemplo), agora, agora))
        con.commit()
        return rid, tok

    # ---------- síndico ----------
    @r.post("/levantamentos", status_code=201)
    def criar(corpo: dict):
        predio = corpo.get("predio_id")
        if not predio:
            raise HTTPException(422, "predio_id é obrigatório")
        horas = corpo.get("prazo_horas", 72)
        try:
            prazo = datetime.fromisoformat(corpo["prazo"]) if corpo.get("prazo") else _agora() + timedelta(hours=float(horas))
        except (TypeError, ValueError):
            raise HTTPException(422, "prazo inválido (ISO 8601 com fuso, ou prazo_horas)")
        if prazo.tzinfo is None:
            raise HTTPException(422, "prazo precisa de fuso (ex.: -03:00)")
        lid = "lev-" + secrets.token_hex(4)
        con.execute("INSERT INTO levantamentos VALUES (?,?,?,?,?,?,?,NULL)",
                    (lid, secrets.token_urlsafe(9), predio, corpo.get("ocorrencia_id") or _oc_padrao(predio),
                     corpo.get("sindico_apartamento"), prazo.astimezone(BRT).isoformat(timespec="seconds"), agora_iso()))
        con.commit()
        return _visao(_lev(lid))

    @r.get("/levantamentos")
    def listar(predio_id: str | None = None):
        sql, a = "SELECT * FROM levantamentos", []
        if predio_id:
            sql, a = sql + " WHERE predio_id=?", [predio_id]
        return [_visao(_auto(dict(x))) for x in con.execute(sql + " ORDER BY criado_em DESC", a)]

    @r.get("/levantamentos/{lid}")
    def obter(lid: str):
        return _visao(_auto(_lev(lid)))

    @r.patch("/levantamentos/{lid}")
    def alterar(lid: str, corpo: dict):
        lev = _lev(lid)
        if lev["consolidado_em"]:
            raise HTTPException(409, "levantamento já consolidado")
        campos = {}
        if corpo.get("prazo"):
            p = datetime.fromisoformat(corpo["prazo"])
            if p.tzinfo is None:
                raise HTTPException(422, "prazo precisa de fuso")
            campos["prazo"] = p.astimezone(BRT).isoformat(timespec="seconds")
        if "ocorrencia_id" in corpo:
            campos["ocorrencia_id"] = corpo["ocorrencia_id"]
        if "sindico_apartamento" in corpo:
            campos["sindico_apartamento"] = corpo["sindico_apartamento"]
        for k, v in campos.items():
            con.execute(f"UPDATE levantamentos SET {k}=? WHERE levantamento_id=?", (v, lid))
        con.commit()
        return _visao(_lev(lid))

    @r.put("/levantamentos/{lid}/sindico")
    def danos_do_sindico(lid: str, corpo: dict):
        """Síndico declara os bens do condomínio (apartamento='condominio') ou da própria unidade. Já entram aprovados."""
        lev = _lev(lid)
        if lev["consolidado_em"]:
            raise HTTPException(409, "levantamento já consolidado")
        apto = CONDOMINIO if corpo.get("apartamento") == CONDOMINIO else _apto(corpo.get("apartamento"))
        if not corpo.get("itens"):
            con.execute("DELETE FROM levantamento_respostas WHERE levantamento_id=? AND apartamento=?", (lid, apto))
            con.commit()
            return _visao(lev)
        _gravar(lev, apto, "sindico", _itens(corpo["itens"]), corpo.get("foto"), True, "aprovado", None)
        return _visao(lev)

    @r.patch("/levantamentos/{lid}/respostas/{rid}")
    def revisar(lid: str, rid: str, corpo: dict):
        lev = _lev(lid)
        if lev["consolidado_em"]:
            raise HTTPException(409, "levantamento já consolidado")
        st = corpo.get("status")
        if st not in STATUS:
            raise HTTPException(422, f"status precisa ser um de {sorted(STATUS)}")
        cur = con.execute("UPDATE levantamento_respostas SET status=? WHERE resposta_id=? AND levantamento_id=?", (st, rid, lid))
        con.commit()
        if not cur.rowcount:
            raise HTTPException(404, "resposta não encontrada")
        return _visao(lev)

    @r.get("/levantamentos/{lid}/respostas/{rid}/foto")
    def foto(lid: str, rid: str):
        x = next((x for x in _respostas(lid, com_foto=True) if x["resposta_id"] == rid and x["foto"]), None)
        if not x:
            raise HTTPException(404, "sem foto")
        return {"foto": x["foto"]}

    @r.post("/levantamentos/{lid}/consolidar")
    def consolidar(lid: str, corpo: dict | None = None):
        lev = _lev(lid)
        if lev["consolidado_em"]:
            raise HTTPException(409, "levantamento já consolidado")
        if corpo and corpo.get("ocorrencia_id"):
            lev["ocorrencia_id"] = corpo["ocorrencia_id"]
        return _visao(_consolidar(lev))

    @r.post("/levantamentos/{lid}/exemplo")
    def exemplo(lid: str):
        """Demo: 4 apartamentos de exemplo (rotulados exemplo=true), pendentes de revisão."""
        lev = _lev(lid)
        for apto, itens in EXEMPLO:
            if not con.execute("SELECT 1 FROM levantamento_respostas WHERE levantamento_id=? AND apartamento=?", (lid, apto)).fetchone():
                _gravar(lev, apto, "morador", [{"descricao": d, "valor_estimado": v} for d, v in itens],
                        None, True, "pendente", None, exemplo=True)
        return _visao(lev)

    @r.get("/levantamentos/{lid}/csv")
    def exportar(lid: str):
        lev = _lev(lid)
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["levantamento_id", "predio_id", "apartamento", "origem", "status", "item", "valor_estimado",
                    "tem_foto", "consentimento_lgpd", "exemplo", "atualizado_em"])
        for x in _respostas(lid):
            for i in x["itens"]:
                w.writerow([lid, lev["predio_id"], x["apartamento"], x["origem"], x["status"], i["descricao"],
                            i["valor_estimado"], x["tem_foto"], x["consentimento_lgpd"], x["exemplo"], x["atualizado_em"]])
        return Response(buf.getvalue(), media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": f'attachment; filename="{lid}.csv"'})

    # ---------- morador (link público) ----------
    @r.get("/levantamentos-publico/{token}")
    def publico(token: str, edicao_token: str | None = None):
        from .prova import nome_simulado
        lev = _auto(_por_token(token))
        minha = None
        if edicao_token:
            row = con.execute("SELECT apartamento FROM levantamento_respostas WHERE levantamento_id=? AND edicao_token=?",
                              (lev["levantamento_id"], edicao_token)).fetchone()
            if row:
                minha = next(x for x in _respostas(lev["levantamento_id"]) if x["apartamento"] == row["apartamento"])
        return {"predio_id": lev["predio_id"], "nome_simulado": nome_simulado(lev["predio_id"]),
                "prazo": lev["prazo"], "aberto": _aberto(lev), "minha_resposta": minha, "simulacao": True}

    @r.put("/levantamentos-publico/{token}")
    def responder(token: str, corpo: dict):
        lev = _auto(_por_token(token))
        if not _aberto(lev):
            raise HTTPException(410, "o prazo deste levantamento terminou")
        if not corpo.get("consentimento_lgpd"):
            raise HTTPException(422, "é preciso aceitar o uso dos dados (LGPD)")
        apto = _apto(corpo.get("apartamento"))
        if apto == CONDOMINIO:
            raise HTTPException(422, "apartamento inválido")
        rid, tok = _gravar(lev, apto, "morador", _itens(corpo.get("itens")), corpo.get("foto"), True,
                           "pendente", corpo.get("edicao_token"))
        return {"resposta_id": rid, "edicao_token": tok, "apartamento": apto, "prazo": lev["prazo"],
                "mensagem": "Recebido. Você pode editar até o fim do prazo, neste mesmo aparelho."}

    # ---------- páginas ----------
    pagina = Path(__file__).parent / "static" / "levantamento.html"

    @r.get("/sindico/levantamento", include_in_schema=False)
    @r.get("/morador/{token}", include_in_schema=False)
    def pagina_lev(token: str | None = None):
        return FileResponse(pagina, headers={"Cache-Control": "no-store"})

    def anexo(oc_id: str, predio_id: str) -> dict | None:
        """Bloco 'danos_moradores' do dossiê: só levantamentos consolidados, só aprovados, por apartamento."""
        for x in con.execute("SELECT * FROM levantamentos WHERE predio_id=? ORDER BY criado_em DESC", (predio_id,)):
            lev = _auto(dict(x))
            if lev["consolidado_em"] and lev["ocorrencia_id"] == oc_id:
                apr = [y for y in _respostas(lev["levantamento_id"]) if y["status"] == "aprovado" and y["apartamento"] != CONDOMINIO]
                return {"levantamento_id": lev["levantamento_id"], "consolidado_em": lev["consolidado_em"],
                        "por_apartamento": [{"apartamento": y["apartamento"], "itens": y["itens"], "total": y["total"],
                                             "origem": y["origem"], "exemplo": y["exemplo"]} for y in apr],
                        "total": round(sum(y["total"] for y in apr), 2), "apartamentos": len(apr),
                        "aviso": "Bens dos moradores são pedidos de cada morador; o condomínio pede só os bens comuns. "
                                 "Valores estimados por quem declarou; não é aconselhamento jurídico."}
        return None

    def zerar() -> None:
        con.executescript("DELETE FROM levantamento_respostas; DELETE FROM levantamentos;")
        con.commit()

    r.anexo, r.zerar = anexo, zerar
    return r
