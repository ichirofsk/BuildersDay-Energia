"""Pivô 28/11 (docs/13): dossiê do prejuízo, ação conjunta, casos semelhantes e escada.

Contrato v1.3 (proposta aditiva). O agente nunca estima dano nem dá conselho jurídico:
danos vêm do síndico; casos só reais e coletados à mão, senão placeholder "exemplo".
"""
import hashlib
import json
from pathlib import Path

from .tempo_real import agora_iso

ESQUEMA = """
CREATE TABLE IF NOT EXISTS danos (
  ocorrencia_id TEXT NOT NULL, predio_id TEXT NOT NULL, dados TEXT NOT NULL,
  atualizado_em TEXT NOT NULL, PRIMARY KEY (ocorrencia_id, predio_id)
);
CREATE TABLE IF NOT EXISTS adesoes (
  incidente_id TEXT NOT NULL, predio_id TEXT NOT NULL, aderiu_em TEXT NOT NULL,
  PRIMARY KEY (incidente_id, predio_id)
);
CREATE TABLE IF NOT EXISTS registros (
  registro_id TEXT PRIMARY KEY, incidente_id TEXT NOT NULL, tipo TEXT NOT NULL, conteudo TEXT NOT NULL,
  anterior TEXT, hash TEXT NOT NULL, registrado_em TEXT NOT NULL
);
"""

# Prazos da escada administrativa: resumo do IDEC e da AGR-GO sobre a REN ANEEL 1.000/2021
# (dataset/jurisprudencia.md). O texto oficial não foi conferido: a fonte vai junto, sempre.
FONTE_PRAZOS = "resumo do IDEC e da AGR-GO sobre a REN ANEEL 1.000/2021 (texto oficial não conferido)"
PRAZOS_RESSARCIMENTO = [
    {"etapa": "Pedir o ressarcimento", "prazo": "até 5 anos do dano; até 90 dias pelo rito simplificado"},
    {"etapa": "Vistoria do equipamento", "prazo": "10 dias corridos; 1 dia útil para alimento perecível ou medicamento"},
    {"etapa": "Resposta da distribuidora", "prazo": "15 dias (pedido feito em até 90 dias)"},
    {"etapa": "Pagamento", "prazo": "20 dias"},
]
DEGRAUS = ["ressarcimento", "ouvidoria", "aneel_procon", "advogado_parceiro"]
CASOS = Path(__file__).resolve().parents[2] / "data" / "casos-semelhantes.json"

ESCADA = [
    {"degrau": 1, "titulo": "Pedido de ressarcimento de danos elétricos à distribuidora",
     "quem_envia": "síndico", "prazo": "conforme norma da ANEEL (a conferir)"},
    {"degrau": 2, "titulo": "Ouvidoria da distribuidora", "quem_envia": "síndico", "prazo": "a conferir"},
    {"degrau": 3, "titulo": "ANEEL e Procon", "quem_envia": "síndico", "prazo": "a conferir"},
    {"degrau": 4, "titulo": "Encaminhar a advogado ou associação parceira, com o dossiê conjunto",
     "quem_envia": "síndico", "prazo": None},
]


def nome_simulado(predio_id: str) -> str:
    partes = predio_id.removeprefix("cond-").split("-")
    num = partes[-1] if partes[-1].isdigit() else ""
    rua = " ".join(p for p in partes[:-1] if p != "rua") if num else " ".join(partes)
    rua = " ".join(w if w in ("da", "das", "de", "do", "dos") else w.capitalize() for w in rua.split())
    return f"Cond. {rua} {num}".strip()


class Prova:
    def __init__(self, con, agrupador, repo, publicar):
        self.con, self.agrupador, self.repo, self.publicar = con, agrupador, repo, publicar
        con.executescript(ESQUEMA)
        con.commit()

    def _linha_do_tempo(self, inc: dict, predio_id: str | None) -> list[dict]:
        sql = "SELECT * FROM eventos WHERE tipo != 'heartbeat' AND trecho_id IN (%s)" % ",".join("?" * len(inc["trecho_ids"]))
        args = list(inc["trecho_ids"])
        if predio_id:
            sql += " AND predio_id=?"
            args.append(predio_id)
        sql += " AND timestamp >= ? ORDER BY id"
        args.append(inc["inicio"])
        out = []
        for r in self.con.execute(sql, args):
            bruto = json.dumps({k: r[k] for k in ("ponto_id", "tipo", "timestamp", "tensao_v", "canal")}, sort_keys=True)
            out.append({"timestamp": r["timestamp"], "ponto_id": r["ponto_id"], "tipo": r["tipo"],
                        "canal": r["canal"], "hash": hashlib.sha256(bruto.encode()).hexdigest()[:16]})
        return out

    def danos(self, oc_id: str, predio_id: str) -> list[dict]:
        r = self.con.execute("SELECT dados FROM danos WHERE ocorrencia_id=? AND predio_id=?", (oc_id, predio_id)).fetchone()
        return json.loads(r["dados"]) if r else []

    def dossie(self, oc_id: str, predio_id: str | None) -> dict | None:
        oc = self.repo.obter_ocorrencia(oc_id)
        if not oc:
            return None
        inc = self.agrupador.obter(oc["incidente_id"]) if oc.get("incidente_id") else None
        if not inc:
            return None
        predio_id = predio_id or inc["predio_ids"][0]
        linha = self._linha_do_tempo(inc, predio_id)
        return {
            "ocorrencia_id": oc_id, "predio_id": predio_id, "nome_simulado": nome_simulado(predio_id),
            "medido": {"inicio": inc["inicio"], "fim": inc.get("fim"), "duracao_min": inc.get("duracao_min"),
                       "trecho_ids": inc["trecho_ids"], "pontos_afetados": inc["pontos_afetados"],
                       "predios_afetados": inc["predios_afetados"],
                       "causa_provavel": oc["causa_provavel"], "motivos": oc.get("motivos", []),
                       "protocolo_concessionaria": oc["protocolo"], "protocolo_enviado_em": oc["recebido_em"]},
            "linha_do_tempo": linha,
            "danos": self.danos(oc_id, predio_id),
            "danos_preenchidos_pelo_sindico": True,
            "selo": "registro independente, medido por sensores do bairro",
            "hash_registro": hashlib.sha256("".join(e["hash"] for e in linha).encode()).hexdigest()[:24],
            "escada": self.escada(oc),
            "simulacao": True,
        }

    def salvar_danos(self, oc_id: str, predio_id: str, danos: list[dict]) -> list[dict]:
        limpos = [{"tipo": d.get("tipo"), "descricao": d.get("descricao"),
                   "valor_estimado_pelo_sindico": d.get("valor_estimado_pelo_sindico"),
                   "comprovante_url": d.get("comprovante_url")} for d in danos]
        self.con.execute("INSERT OR REPLACE INTO danos VALUES (?,?,?,?)",
                         (oc_id, predio_id, json.dumps(limpos, ensure_ascii=False), agora_iso()))
        self.con.commit()
        return limpos

    def escada(self, oc: dict) -> dict:
        return {"degrau_atual": 1, "degraus": ESCADA,
                "pedido_pronto": (
                    f"Pedido de ressarcimento de danos elétricos. Queda registrada por sensores independentes "
                    f"em {', '.join(oc.get('trecho_ids', []))}, início {oc['inicio']}"
                    + (f", duração {oc['duracao_min']} min" if oc.get("duracao_min") else "")
                    + f". Protocolo de aviso à distribuidora: {oc['protocolo']}. Danos e comprovantes anexos, "
                      "informados pelo síndico."),
                "aviso": "O produto organiza a prova e prepara o pedido administrativo; não é aconselhamento jurídico."}

    # ---------- ação conjunta ----------
    def acao_conjunta(self, inc_id: str) -> dict | None:
        inc = self.agrupador.obter(inc_id)
        if not inc:
            return None
        oc = self.repo.ocorrencia_do_incidente(inc_id)
        aderiu = {r["predio_id"]: r["aderiu_em"] for r in
                  self.con.execute("SELECT * FROM adesoes WHERE incidente_id=?", (inc_id,))}
        predios = []
        for p in inc["predio_ids"]:
            danos = self.danos(oc["ocorrencia_id"], p) if oc else []
            soma = sum(d.get("valor_estimado_pelo_sindico") or 0 for d in danos)
            predios.append({"predio_id": p, "nome_simulado": nome_simulado(p), "aderiu": p in aderiu,
                            "aderiu_em": aderiu.get(p), "danos_informados": len(danos),
                            "valor_informado_pelo_sindico": soma or None})
        n = len(inc["predio_ids"])
        trechos = " e ".join(t.replace("trafo-lrj-", "") for t in inc["trecho_ids"])
        return {"incidente_id": inc_id, "ocorrencia_id": oc["ocorrencia_id"] if oc else None,
                "proposta": f"{n} prédios dos trechos {trechos} ficaram sem luz na mesma queda. Agir juntos?",
                "predios": predios, "aderiram": sum(p["aderiu"] for p in predios),
                "dossie_conjunto_url": f"/acao-conjunta/{inc_id}/dossie", "simulacao": True}

    async def aderir(self, inc_id: str, predio_id: str) -> dict | None:
        inc = self.agrupador.obter(inc_id)
        if not inc or predio_id not in inc["predio_ids"]:
            return None
        self.con.execute("INSERT OR IGNORE INTO adesoes VALUES (?,?,?)", (inc_id, predio_id, agora_iso()))
        self.con.commit()
        ac = self.acao_conjunta(inc_id)
        await self.publicar("acao_conjunta_atualizada", **ac)
        return ac

    def dossie_conjunto(self, inc_id: str) -> dict | None:
        ac = self.acao_conjunta(inc_id)
        if not ac or not ac["ocorrencia_id"]:
            return None
        membros = [p for p in ac["predios"] if p["aderiu"]]
        return {**ac, "dossies": [self.dossie(ac["ocorrencia_id"], p["predio_id"]) for p in membros],
                "valor_total_informado_pelos_sindicos": sum(p["valor_informado_pelo_sindico"] or 0 for p in membros) or None}

    # ---------- registro independente (só de acréscimo) ----------
    def registrar(self, incidente_id: str, tipo: str, conteudo: dict, anterior: str | None = None) -> dict:
        """Cada registro guarda o hash do anterior do mesmo incidente: corrigir é acrescentar, nunca editar."""
        ult = self.con.execute("SELECT registro_id, hash FROM registros WHERE incidente_id=? ORDER BY rowid DESC LIMIT 1",
                               (incidente_id,)).fetchone()
        n = self.con.execute("SELECT COUNT(*) FROM registros WHERE incidente_id=?", (incidente_id,)).fetchone()[0] + 1
        reg_id = f"reg-{incidente_id}-{n:03d}"
        em = agora_iso()
        corpo = json.dumps({"tipo": tipo, "conteudo": conteudo, "anterior": anterior,
                            "hash_anterior": ult["hash"] if ult else None, "em": em}, sort_keys=True, ensure_ascii=False)
        h = hashlib.sha256(corpo.encode()).hexdigest()[:24]
        self.con.execute("INSERT INTO registros VALUES (?,?,?,?,?,?,?)",
                         (reg_id, incidente_id, tipo, json.dumps(conteudo, ensure_ascii=False), anterior, h, em))
        self.con.commit()
        return {"registro_id": reg_id, "registrado_em": em, "hash": h, "hash_anterior": ult["hash"] if ult else None}

    def registros(self, incidente_id: str) -> list[dict]:
        return [{**dict(r), "conteudo": json.loads(r["conteudo"])} for r in
                self.con.execute("SELECT * FROM registros WHERE incidente_id=? ORDER BY rowid", (incidente_id,))]

    # ---------- pedido do degrau (o agente prepara; o síndico envia) ----------
    def preparar_pedido(self, oc_id: str, degrau: str, predio_ids: list[str]) -> dict:
        oc = self.repo.obter_ocorrencia(oc_id)
        if not oc:
            return {"erro": "ocorrência não encontrada"}
        if degrau not in DEGRAUS:
            return {"erro": f"degrau precisa ser um de {DEGRAUS}"}
        com_danos = {p: self.danos(oc_id, p) for p in predio_ids}
        falta = []
        sem = [p for p, d in com_danos.items() if not d]
        if sem:
            falta.append(f"Prejuízos de {len(sem)} prédio(s) ainda não informados pelo síndico (com notas e fotos)")
        if not oc.get("fim"):
            falta.append("Volta da energia ainda não medida (duração em aberto)")
        if not oc.get("causa_confirmada"):
            falta.append("Causa ainda provável: foto do síndico ou fechamento da distribuidora confirmam")
        base = self.escada(oc)["pedido_pronto"]
        textos = {
            "ressarcimento": base,
            "ouvidoria": f"Reclamação à ouvidoria da distribuidora sobre o pedido de ressarcimento do protocolo {oc['protocolo']}, "
                         "negado ou sem resposta no prazo. Segue o dossiê medido.",
            "aneel_procon": f"Reclamação à ANEEL e ao Procon: queda registrada por sensores independentes, protocolo {oc['protocolo']}, "
                            "sem solução pela distribuidora e pela ouvidoria. Segue a linha do tempo medida.",
            "advogado_parceiro": "Encaminhamento do dossiê (individual ou conjunto) a advogado ou associação parceira, "
                                 "a pedido do síndico. O produto não escolhe a ação nem dá parecer.",
        }
        danos_informados = {p: [{"descricao": x.get("descricao"), "valor_informado_pelo_sindico": x.get("valor_estimado_pelo_sindico")}
                                for x in d] for p, d in com_danos.items() if d}
        total = sum(x.get("valor_estimado_pelo_sindico") or 0 for d in com_danos.values() for x in d)
        return {"ocorrencia_id": oc_id, "degrau": degrau, "texto": textos[degrau],
                "danos_informados_pelo_sindico": danos_informados, "total_informado_pelo_sindico": total or None,
                "prazos": PRAZOS_RESSARCIMENTO if degrau == "ressarcimento" else [], "fonte_prazos": FONTE_PRAZOS,
                "falta_de_prova": falta, "predios": list(com_danos),
                "cuidado": "Não conserte o equipamento antes da vistoria da distribuidora: pode derrubar o pedido.",
                "quem_envia": "síndico", "aviso": "Não é aconselhamento jurídico."}

    def zerar(self) -> None:
        self.con.executescript("DELETE FROM danos; DELETE FROM adesoes; DELETE FROM registros;")
        self.con.commit()


JURIS = Path(__file__).resolve().parents[2] / "dataset" / "jurisprudencia.csv"
# categoria do motor → categorias de jurisprudência mais parecidas primeiro
AFINIDADE = {"arvore": ["arvore_vegetacao_rede", "interrupcao_prolongada_rede_aerea"],
             "desgaste": ["surto_eletrico_elevador"], "raio": ["surto_eletrico_elevador"],
             "sobrecarga": ["surto_eletrico_elevador"]}


def _juris() -> list[dict]:
    import csv
    if not JURIS.exists():
        return []
    with open(JURIS, encoding="utf-8") as f:
        out = []
        for r in csv.DictReader(f):
            out.append({"id": r["id"], "processo": r["processo"], "tribunal": r["tribunal"],
                        "data": r["data_julgamento"] or None, "resumo": r["tese"] or r["causa_relatada"],
                        "causa_relatada": r["causa_relatada"], "tipo_dano": r["categoria"],
                        "resultado": r["resultado"], "favoravel_consumidor": r["favoravel_consumidor"],
                        "valor": r["valor_detalhe"] or None, "link": r["fonte_url"] or None,
                        "condominio": r["condominio"], "exemplo": False})
        return out


def casos_semelhantes(categoria: str | None = None, dano: str | None = None) -> dict:
    casos = _juris()
    if not casos and CASOS.exists():
        casos = [c for c in json.loads(CASOS.read_text(encoding="utf-8")) if not c.get("exemplo")]
    if casos and categoria in AFINIDADE:
        pref = AFINIDADE[categoria]
        casos.sort(key=lambda c: pref.index(c["tipo_dano"]) if c["tipo_dano"] in pref else len(pref))
    if not casos:
        return {"rotulo": "exemplo", "aviso": "Amostra ainda não coletada. Placeholder; não é aconselhamento jurídico.",
                "casos": [{"processo": None, "tribunal": "TJRJ", "data": None,
                           "resumo": "Exemplo: condomínio pede ressarcimento por bomba d'água queimada após queda longa.",
                           "tipo_dano": "equipamento_queimado", "resultado": None, "link": None, "exemplo": True}]}
    if dano:
        casos = [c for c in casos if c.get("tipo_dano") == dano] or casos
    return {"rotulo": "amostra", "aviso": "Amostra de casos públicos, coletada à mão; não é aconselhamento jurídico.",
            "casos": casos}
