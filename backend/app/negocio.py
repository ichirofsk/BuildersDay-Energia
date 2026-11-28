"""Modelo de negócio (28/11, fim da tarde): relatório avulso, carteira da administradora e visão da seguradora.

Tudo aqui é SIMULAÇÃO rotulada:
- Relatório avulso a preço FIXO por relatório (nunca porcentagem da indenização: regras da OAB). Checkout simulado,
  sem pagamento real e sem coletar dado de cartão.
- Carteira da administradora: prédios de demonstração + o prédio do caso ao vivo, quando existe.
- Seguradora: tela de exemplo, roadmap/hipótese.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

PRECO_RELATORIO_BRL = 27.90  # preço fixo por relatório (R$27,90), decidido pelo Ichiro em 28/11
ASSINATURA = {"faixa_mensal_brl": [100, 160], "sensor": "comodato, um por prédio", "piloto_gratis_meses": 3}
AVISO = "O BREU organiza a prova e prepara documentos; não dá parecer jurídico nem cobra porcentagem da indenização."

ESQUEMA = """
CREATE TABLE IF NOT EXISTS pedidos_relatorio (
  pedido_id TEXT PRIMARY KEY, ocorrencia_id TEXT, predio_id TEXT, valor_brl REAL,
  metodo TEXT, status TEXT, criado_em TEXT, pago_em TEXT
);
"""

BRT = timezone(timedelta(hours=-3))
STATIC = Path(__file__).parent / "static"

# Carteira de demonstração da administradora (nomes e valores SIMULADOS).
CARTEIRA_DEMO = [
    {"predio_id": "demo-cond-rua-das-laranjeiras-310", "nome": "Cond. Rua das Laranjeiras 310", "trecho_id": "trafo-lrj-03",
     "plano": "assinatura", "quedas_90d": 4, "horas_sem_luz_90d": 11.5, "prejuizo_declarado_brl": 6400, "pedidos_abertos": 1, "status": "pedido enviado"},
    {"predio_id": "demo-cond-rua-gago-coutinho-52", "nome": "Cond. Rua Gago Coutinho 52", "trecho_id": "trafo-lrj-05",
     "plano": "piloto grátis", "quedas_90d": 2, "horas_sem_luz_90d": 3.0, "prejuizo_declarado_brl": 0, "pedidos_abertos": 0, "status": "sem prejuízo"},
    {"predio_id": "demo-cond-rua-alice-88", "nome": "Cond. Rua Alice 88", "trecho_id": "trafo-lrj-07",
     "plano": "assinatura", "quedas_90d": 5, "horas_sem_luz_90d": 14.0, "prejuizo_declarado_brl": 9150, "pedidos_abertos": 1, "status": "na ouvidoria"},
    {"predio_id": "demo-cond-rua-cardoso-junior-140", "nome": "Cond. Rua Cardoso Júnior 140", "trecho_id": "trafo-lrj-08",
     "plano": "assinatura", "quedas_90d": 3, "horas_sem_luz_90d": 6.5, "prejuizo_declarado_brl": 2300, "pedidos_abertos": 0, "status": "ressarcido"},
    {"predio_id": "demo-cond-rua-general-glicerio-21", "nome": "Cond. Rua General Glicério 21", "trecho_id": "trafo-lrj-02",
     "plano": "relatório avulso", "quedas_90d": 1, "horas_sem_luz_90d": 1.5, "prejuizo_declarado_brl": 780, "pedidos_abertos": 0, "status": "relatório emitido"},
    {"predio_id": "demo-cond-rua-pereira-da-silva-200", "nome": "Cond. Rua Pereira da Silva 200", "trecho_id": "trafo-lrj-04",
     "plano": "piloto grátis", "quedas_90d": 2, "horas_sem_luz_90d": 4.0, "prejuizo_declarado_brl": 1250, "pedidos_abertos": 1, "status": "pedido pronto"},
]


def _agora() -> str:
    return datetime.now(BRT).isoformat(timespec="seconds")


def _pagina(nome: str) -> FileResponse:
    return FileResponse(STATIC / nome, headers={"Cache-Control": "no-store"})


def criar_router(con, repo, prova) -> APIRouter:
    con.executescript(ESQUEMA)
    con.commit()
    r = APIRouter()

    def _pedido(pid: str) -> dict:
        row = con.execute("SELECT * FROM pedidos_relatorio WHERE pedido_id=?", (pid,)).fetchone()
        if not row:
            raise HTTPException(404, "pedido não encontrado")
        return dict(row)

    # ---------- relatório avulso ----------
    @r.get("/relatorios/preco")
    def preco():
        return {"valor_brl": PRECO_RELATORIO_BRL, "tipo": "fixo por relatório", "assinatura": ASSINATURA,
                "aviso": AVISO, "simulacao": True}

    @r.post("/relatorios/pedidos", status_code=201)
    def criar_pedido(corpo: dict):
        oc_id, predio_id = corpo.get("ocorrencia_id"), corpo.get("predio_id")
        if not oc_id or not predio_id:
            raise HTTPException(422, "ocorrencia_id e predio_id são obrigatórios")
        if not repo.obter_ocorrencia(oc_id):
            raise HTTPException(404, "ocorrência não encontrada")
        pid = "rel-" + uuid.uuid4().hex[:10]
        con.execute("INSERT INTO pedidos_relatorio VALUES (?,?,?,?,?,?,?,?)",
                    (pid, oc_id, predio_id, PRECO_RELATORIO_BRL, None, "aguardando_pagamento", _agora(), None))
        con.commit()
        return {**_pedido(pid), "simulacao": True, "aviso": AVISO}

    @r.post("/relatorios/pedidos/{pid}/pagar")
    def pagar(pid: str, corpo: dict | None = None):
        p = _pedido(pid)
        if p["status"] != "pago":
            metodo = (corpo or {}).get("metodo") or "pix"
            if metodo not in ("pix", "cartao", "boleto"):
                raise HTTPException(422, "método inválido")
            con.execute("UPDATE pedidos_relatorio SET status='pago', metodo=?, pago_em=? WHERE pedido_id=?",
                        (metodo, _agora(), pid))
            con.commit()
        return {**_pedido(pid), "simulacao": True, "relatorio_url": f"/relatorio/{pid}"}

    @r.get("/relatorios/pedidos/{pid}")
    def obter_pedido(pid: str):
        p = _pedido(pid)
        out = {**p, "simulacao": True, "aviso": AVISO}
        if p["status"] == "pago":
            out["dossie"] = prova.dossie(p["ocorrencia_id"], p["predio_id"])
        return out

    # ---------- administradora ----------
    @r.get("/administradora/carteira")
    def carteira():
        predios = [{**p, "origem": "demo"} for p in CARTEIRA_DEMO]
        ocs = repo.listar_ocorrencias() if hasattr(repo, "listar_ocorrencias") else []
        oc = ocs[0] if ocs else None
        if oc:  # o prédio do caso ao vivo entra na carteira
            inc = prova.agrupador.obter(oc["incidente_id"]) if oc.get("incidente_id") else None
            meu = "cond-rua-pires-almeida-120"  # o mesmo prédio que o "Seu caso" mostra
            d = prova.dossie(oc["ocorrencia_id"], meu if inc and meu in inc["predio_ids"] else None)
            if d:
                soma = sum(x.get("valor_estimado_pelo_sindico") or 0 for x in d.get("danos") or [])
                predios.insert(0, {"predio_id": d["predio_id"], "nome": d["nome_simulado"],
                                   "trecho_id": d["medido"]["trecho_ids"][0], "plano": "assinatura",
                                   "quedas_90d": 1, "horas_sem_luz_90d": round((d["medido"].get("duracao_min") or 0) / 60, 1),
                                   "prejuizo_declarado_brl": soma, "pedidos_abertos": 1 if soma else 0,
                                   "status": "queda agora" if not d["medido"].get("fim") else "dossiê pronto",
                                   "origem": "ao_vivo", "ocorrencia_id": oc["ocorrencia_id"]})
        tot = {"predios": len(predios), "quedas_90d": sum(p["quedas_90d"] for p in predios),
               "horas_sem_luz_90d": round(sum(p["horas_sem_luz_90d"] for p in predios), 1),
               "prejuizo_declarado_brl": sum(p["prejuizo_declarado_brl"] for p in predios),
               "pedidos_abertos": sum(p["pedidos_abertos"] for p in predios)}
        return {"administradora": "Administradora Exemplo (simulada)", "predios": predios, "totais": tot,
                "assinatura": ASSINATURA, "preco_relatorio_brl": PRECO_RELATORIO_BRL,
                "aviso": "Carteira de demonstração: nomes, quedas e valores simulados, exceto o prédio do caso ao vivo.",
                "simulacao": True}

    # ---------- páginas ----------
    @r.get("/relatorio", include_in_schema=False)
    @r.get("/relatorio/{pid}", include_in_schema=False)
    def pagina_relatorio(pid: str | None = None):
        return _pagina("relatorio.html")

    @r.get("/administradora", include_in_schema=False)
    def pagina_adm():
        return _pagina("administradora.html")

    @r.get("/seguradora", include_in_schema=False)
    def pagina_seg():
        return _pagina("seguradora.html")

    return r


__all__ = ["criar_router", "PRECO_RELATORIO_BRL"]
