"""Modelo de negócio (28/11, fim da tarde): relatório avulso, carteira da administradora e visão da seguradora.

Tudo aqui é SIMULAÇÃO rotulada:
- Relatório avulso a preço FIXO por relatório (nunca porcentagem da indenização: regras da OAB). Checkout simulado,
  sem pagamento real e sem coletar dado de cartão.
- Carteira da administradora: prédios de demonstração + o prédio do caso ao vivo, quando existe.
- Seguradora: tela de exemplo, roadmap/hipótese.
"""
from __future__ import annotations

import hashlib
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


def _hash(*partes) -> str:
    return hashlib.sha256("|".join(partes).encode()).hexdigest()[:16]


def relatorio_exemplo() -> dict:
    """Relatório de EXEMPLO (dados de cenário), para o jurado ver o resultado sem derrubar a rede nem passar pelo checkout."""
    from .prova import ESCADA
    ini, fim = "2026-07-29T14:05:10-03:00", "2026-07-29T17:17:40-03:00"
    pontos = [("lrj-023", "trafo-lrj-07"), ("lrj-024", "trafo-lrj-07"), ("lrj-031", "trafo-lrj-08"), ("lrj-032", "trafo-lrj-08")]
    linha = [{"timestamp": f"2026-07-29T14:05:{10 + k * 7:02d}-03:00", "ponto_id": pt, "tipo": "last_gasp", "canal": "simulador",
              "hash": _hash(pt, "last_gasp", str(k))} for k, (pt, _) in enumerate(pontos)]
    linha += [{"timestamp": f"2026-07-29T17:17:{40 + k * 3:02d}-03:00", "ponto_id": pt, "tipo": "energia_voltou", "canal": "simulador",
               "hash": _hash(pt, "energia_voltou", str(k))} for k, (pt, _) in enumerate(pontos)]
    danos = [{"tipo": "outro", "descricao": d, "valor_estimado_pelo_sindico": v, "comprovante_url": None} for d, v in [
        ("Bomba d’água: motor queimado na volta da energia", 2800), ("Placa do portão eletrônico", 1200),
        ("Elevador: chamada técnica e reparo", 1900), ("Alimentos perdidos (4 apartamentos)", 950)]]
    protocolo = "LIGHT-20260729-0007"
    dossie = {
        "ocorrencia_id": "oc-exemplo", "predio_id": "cond-rua-pires-almeida-120", "nome_simulado": "Cond. Pires Almeida 120",
        "medido": {"inicio": ini, "fim": fim, "duracao_min": 192, "trecho_ids": ["trafo-lrj-07", "trafo-lrj-08"],
                   "pontos_afetados": 18, "predios_afetados": 9,
                   "causa_provavel": {"categoria": "arvore", "confianca": 0.85, "evidencias": [
                       "18 pontos em 9 prédios dos trechos trafo-lrj-07 e trafo-lrj-08 caíram em 40 s (sensores âncora, simulados)",
                       "Vento máximo de 60,4 km/h no Vidigal, Alerta Rio (snapshot de 29/07/2026)",
                       "Chamado 1746 de queda de árvore a 300 m do trecho, 20 min após o corte (cenário)",
                       "Sem chuva: 0,0 mm na estação Laranjeiras do Alerta Rio (snapshot de 29/07/2026)"]},
                   "motivos": [], "protocolo_concessionaria": protocolo, "protocolo_enviado_em": "2026-07-29T14:06:02-03:00"},
        "linha_do_tempo": linha, "danos": danos, "danos_moradores": None,
        "selo": "registro independente, medido por sensores do bairro",
        "hash_registro": hashlib.sha256("".join(e["hash"] for e in linha).encode()).hexdigest()[:24],
        "escada": {"degrau_atual": 1, "degraus": ESCADA,
                   "pedido_pronto": ("Pedido de ressarcimento de danos elétricos. Queda registrada por sensores independentes "
                                     f"em trafo-lrj-07, trafo-lrj-08, início {ini}, duração 192 min. Protocolo de aviso à "
                                     f"distribuidora: {protocolo}. Danos e comprovantes anexos, informados pelo síndico."),
                   "aviso": "O produto organiza a prova e prepara o pedido administrativo; não é aconselhamento jurídico."},
        "simulacao": True, "exemplo": True}
    return {"pedido_id": "exemplo", "ocorrencia_id": "oc-exemplo", "predio_id": dossie["predio_id"],
            "valor_brl": PRECO_RELATORIO_BRL, "metodo": "exemplo", "status": "pago", "criado_em": None,
            "pago_em": "2026-07-29T18:00:00-03:00", "simulacao": True, "exemplo": True, "aviso": AVISO, "dossie": dossie}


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
        if pid == "exemplo":
            return relatorio_exemplo()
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
