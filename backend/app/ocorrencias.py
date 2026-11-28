"""API mock da concessionária, pedido mock à Comlurb e relatos. Tudo rotulado SIMULAÇÃO."""
import json
import random
from datetime import datetime

from .tempo_real import agora_iso

ESQUEMA = """
CREATE TABLE IF NOT EXISTS ocorrencias (
  ocorrencia_id TEXT PRIMARY KEY, incidente_id TEXT, protocolo TEXT NOT NULL,
  recebido_em TEXT NOT NULL, dados TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pedidos_comlurb (
  pedido_id TEXT PRIMARY KEY, ocorrencia_id TEXT NOT NULL, recebido_em TEXT NOT NULL, dados TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS relatos (
  relato_id TEXT PRIMARY KEY, dispositivo_id TEXT NOT NULL, canal TEXT NOT NULL,
  origem_local TEXT NOT NULL, lat REAL NOT NULL, lon REAL NOT NULL, timestamp TEXT NOT NULL,
  predio_id TEXT, ocorrencia_id TEXT, incidente_id TEXT, recebido_em TEXT NOT NULL
);
"""


class Repositorio:
    def __init__(self, con):
        self.con = con
        con.executescript(ESQUEMA)
        con.commit()

    # ---------- ocorrências ----------
    def nova_ocorrencia_id(self, dia: str) -> str:
        n = self.con.execute("SELECT COUNT(*) FROM ocorrencias WHERE ocorrencia_id LIKE ?",
                             (f"oc-{dia}-%",)).fetchone()[0] + 1
        return f"oc-{dia}-{n:04d}"

    def criar_ocorrencia(self, oc: dict, incidente_id: str | None = None) -> dict:
        recebido = agora_iso()
        protocolo = f"LIGHT-{datetime.now():%Y%m%d}-{random.randint(4400, 9999)}"
        oc = {"simulacao": True, "causa_confirmada": None, "confirmado_por": None, "evidencia_url": None,
              "confirmado_em": None, "fim": None, "duracao_min": None, **oc, "protocolo": protocolo,
              "recebido_em": recebido}
        self.con.execute("INSERT OR REPLACE INTO ocorrencias VALUES (?,?,?,?,?)",
                         (oc["ocorrencia_id"], incidente_id, protocolo, recebido, json.dumps(oc, ensure_ascii=False)))
        self.con.commit()
        return oc

    def listar_ocorrencias(self) -> list[dict]:
        return [json.loads(r["dados"]) for r in self.con.execute("SELECT dados FROM ocorrencias ORDER BY recebido_em DESC")]

    def obter_ocorrencia(self, oc_id: str) -> dict | None:
        r = self.con.execute("SELECT dados FROM ocorrencias WHERE ocorrencia_id=?", (oc_id,)).fetchone()
        return json.loads(r["dados"]) if r else None

    def ocorrencia_do_incidente(self, inc_id: str) -> dict | None:
        r = self.con.execute("SELECT dados FROM ocorrencias WHERE incidente_id=?", (inc_id,)).fetchone()
        return json.loads(r["dados"]) if r else None

    def atualizar_ocorrencia(self, oc_id: str, campos: dict) -> dict | None:
        oc = self.obter_ocorrencia(oc_id)
        if not oc:
            return None
        oc.update({k: v for k, v in campos.items() if v is not None})
        self.con.execute("UPDATE ocorrencias SET dados=? WHERE ocorrencia_id=?",
                         (json.dumps(oc, ensure_ascii=False), oc_id))
        self.con.commit()
        return oc

    # ---------- Comlurb ----------
    def criar_pedido_comlurb(self, pedido: dict) -> dict:
        n = self.con.execute("SELECT COUNT(*) FROM pedidos_comlurb").fetchone()[0] + 1
        pedido = {"simulacao": True, **pedido, "pedido_id": f"COMLURB-{datetime.now():%Y%m%d}-{n:04d}",
                  "recebido_em": agora_iso()}
        self.con.execute("INSERT INTO pedidos_comlurb VALUES (?,?,?,?)",
                         (pedido["pedido_id"], pedido["ocorrencia_id"], pedido["recebido_em"],
                          json.dumps(pedido, ensure_ascii=False)))
        self.con.commit()
        return pedido

    def listar_pedidos_comlurb(self) -> list[dict]:
        return [json.loads(r["dados"]) for r in self.con.execute("SELECT dados FROM pedidos_comlurb ORDER BY recebido_em DESC")]

    # ---------- relatos ----------
    def relatos(self, sem_dispositivo: bool = True) -> list[dict]:
        rs = [dict(r) for r in self.con.execute("SELECT * FROM relatos ORDER BY timestamp DESC")]
        if sem_dispositivo:
            for r in rs:
                r.pop("dispositivo_id", None)  # nunca expor o aparelho
        return rs

    def zerar(self) -> None:
        self.con.executescript("DELETE FROM ocorrencias; DELETE FROM pedidos_comlurb; DELETE FROM relatos;")
        self.con.commit()
