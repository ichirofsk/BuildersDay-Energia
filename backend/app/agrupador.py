"""Agrupador: junta quedas próximas e classifica rede × local (CLAUDE.md §7, regra 2).

Raio de 500 m e janela de 2 min (ponto de partida, ajustável por env).
Espera AGRUPADOR_ESPERA_S depois do último last_gasp para abrir o incidente
(a queda da demo leva ~2,7 s para os 18 pontos apagarem).
Regras duras do lado do sensor: R3 (um prédio só → local), R4 (ponto único → indeterminada).
"""
import asyncio
import json
import math
import os
from datetime import datetime
from typing import Awaitable, Callable

RAIO_M = float(os.getenv("AGRUPADOR_RAIO_M", "500"))
JANELA_S = float(os.getenv("AGRUPADOR_JANELA_S", "120"))
ESPERA_S = float(os.getenv("AGRUPADOR_ESPERA_S", "3"))

ESQUEMA = """
CREATE TABLE IF NOT EXISTS incidentes (
  incidente_id TEXT PRIMARY KEY, tipo_falha TEXT NOT NULL, regra_aplicada TEXT,
  status TEXT NOT NULL, trecho_ids TEXT NOT NULL, ponto_ids TEXT NOT NULL,
  predio_ids TEXT NOT NULL, poligono TEXT NOT NULL, inicio TEXT NOT NULL,
  fim TEXT, duracao_min REAL, ocorrencia_id TEXT
);
"""


def distancia_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(h))


def poligono(pontos: list[tuple[float, float]], folga_m: float = 35) -> list[list[float]]:
    """Fecho convexo (lat, lon) expandido ~35 m a partir do centroide (docs/07 §3.3)."""
    pts = sorted(set(pontos), key=lambda p: (p[1], p[0]))  # ordena por lon, lat
    if len(pts) <= 2:
        hull = pts
    else:
        def cruz(o, a, b):
            return (a[1] - o[1]) * (b[0] - o[0]) - (a[0] - o[0]) * (b[1] - o[1])
        baixo, cima = [], []
        for p in pts:
            while len(baixo) >= 2 and cruz(baixo[-2], baixo[-1], p) <= 0:
                baixo.pop()
            baixo.append(p)
        for p in reversed(pts):
            while len(cima) >= 2 and cruz(cima[-2], cima[-1], p) <= 0:
                cima.pop()
            cima.append(p)
        hull = baixo[:-1] + cima[:-1]
    clat = sum(p[0] for p in hull) / len(hull)
    clon = sum(p[1] for p in hull) / len(hull)
    m_lat, m_lon = 111_320, 111_320 * math.cos(math.radians(clat))
    saida = []
    for lat, lon in hull:
        dy, dx = (lat - clat) * m_lat, (lon - clon) * m_lon
        d = math.hypot(dx, dy)
        if d < 1:  # ponto no centro: empurra para um "círculo" mínimo
            saida.append([round(lat, 6), round(lon, 6)])
            continue
        f = (d + folga_m) / d
        saida.append([round(clat + dy * f / m_lat, 6), round(clon + dx * f / m_lon, 6)])
    if len(saida) < 3:  # 1 ou 2 pontos: quadrado de folga em volta
        lat, lon = clat, clon
        dl, dn = folga_m / m_lat, folga_m / m_lon
        saida = [[round(lat + dl, 6), round(lon, 6)], [round(lat, 6), round(lon + dn, 6)],
                 [round(lat - dl, 6), round(lon, 6)], [round(lat, 6), round(lon - dn, 6)]]
    return saida


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s)


def agrupar(quedas: list[dict]) -> list[list[dict]]:
    """Ligação simples: duas quedas no mesmo grupo se a ≤ RAIO_M e ≤ JANELA_S uma da outra."""
    grupos: list[list[dict]] = []
    for q in sorted(quedas, key=lambda q: q["sem_energia_desde"]):
        juntar = [g for g in grupos if any(
            distancia_m((q["lat"], q["lon"]), (o["lat"], o["lon"])) <= RAIO_M
            and abs((_ts(q["sem_energia_desde"]) - _ts(o["sem_energia_desde"])).total_seconds()) <= JANELA_S
            for o in g)]
        novo = [q] + [x for g in juntar for x in g]
        grupos = [g for g in grupos if g not in juntar] + [novo]
    return grupos


AoAbrir = Callable[[dict], Awaitable[None]]
Publicar = Callable[..., Awaitable[None]]


class Agrupador:
    def __init__(self, con, publicar: Publicar):
        self.con = con
        self.publicar = publicar
        self.ao_abrir: list[AoAbrir] = []   # o agente se pendura aqui
        self.ao_fechar: list[AoAbrir] = []
        self._timer: asyncio.Task | None = None
        self._seq = 0
        con.executescript(ESQUEMA)
        con.commit()

    # ---------- leitura ----------
    def _linha(self, r) -> dict:
        d = dict(r)
        for k in ("trecho_ids", "ponto_ids", "predio_ids", "poligono"):
            d[k] = json.loads(d[k])
        d["pontos_afetados"] = len(d["ponto_ids"])
        d["predios_afetados"] = len(d["predio_ids"])
        return d

    def listar(self, so_abertos: bool = False) -> list[dict]:
        sql = "SELECT * FROM incidentes" + (" WHERE status='aberto'" if so_abertos else "") + " ORDER BY inicio DESC"
        return [self._linha(r) for r in self.con.execute(sql)]

    def obter(self, incidente_id: str) -> dict | None:
        r = self.con.execute("SELECT * FROM incidentes WHERE incidente_id=?", (incidente_id,)).fetchone()
        return self._linha(r) if r else None

    # ---------- eventos ----------
    def ao_last_gasp(self) -> None:
        """Debounce: reagrupa ESPERA_S depois do último last_gasp."""
        if self._timer and not self._timer.done():
            self._timer.cancel()
        self._timer = asyncio.create_task(self._esperar_e_agrupar())

    async def _esperar_e_agrupar(self) -> None:
        await asyncio.sleep(ESPERA_S)
        await self.agrupar_agora()

    def _ids_em_incidente_aberto(self) -> dict[str, str]:
        mapa = {}
        for inc in self.listar(so_abertos=True):
            for pid in inc["ponto_ids"]:
                mapa[pid] = inc["incidente_id"]
        return mapa

    async def agrupar_agora(self) -> list[dict]:
        sem = [dict(r) for r in self.con.execute("SELECT * FROM pontos WHERE status='sem_energia'")]
        ja = self._ids_em_incidente_aberto()
        abertos = {i["incidente_id"]: i for i in self.listar(so_abertos=True)}
        novos = [p for p in sem if p["ponto_id"] not in ja]
        if not novos:
            return []
        criados = []
        # Quedas novas perto de um incidente aberto entram nele (sem reabrir).
        for g in agrupar(novos + [p for p in sem if p["ponto_id"] in ja]):
            ids_inc = {ja[p["ponto_id"]] for p in g if p["ponto_id"] in ja}
            frescos = [p for p in g if p["ponto_id"] not in ja]
            if not frescos:
                continue
            if not ids_inc:
                # mesmo trecho de um incidente aberto: é a mesma queda, mesmo fora da janela
                trechos = {p["trecho_id"] for p in frescos}
                ids_inc = {i for i, inc in abertos.items() if trechos & set(inc["trecho_ids"])}
            if ids_inc:
                inc = abertos[sorted(ids_inc)[0]]
                self._atualizar(inc, frescos)
                continue
            criados.append(await self._abrir(g))
        return criados

    def _classificar(self, g: list[dict]) -> tuple[str, str | None]:
        predios = {p["predio_id"] for p in g}
        trechos = {p["trecho_id"] for p in g}
        if len(predios) >= 2:
            return "rede", None
        trecho = next(iter(trechos))
        outros = self.con.execute(
            "SELECT COUNT(*) FROM pontos WHERE trecho_id=? AND predio_id NOT IN (%s)" % ",".join("?" * len(predios)),
            (trecho, *predios)).fetchone()[0]
        if outros == 0:
            return "indeterminada", "R4"  # único prédio com sensor no trecho
        energizados = self.con.execute(
            "SELECT COUNT(*) FROM pontos WHERE trecho_id=? AND status='energizado' AND predio_id NOT IN (%s)"
            % ",".join("?" * len(predios)), (trecho, *predios)).fetchone()[0]
        if energizados > 0:
            return "local", "R3"
        return "rede", None

    async def _abrir(self, g: list[dict]) -> dict:
        self._seq += 1
        inicio = min(p["sem_energia_desde"] for p in g)
        dia = inicio[:10]
        n = self.con.execute("SELECT COUNT(*) FROM incidentes WHERE inicio LIKE ?", (dia + "%",)).fetchone()[0] + 1
        inc_id = f"inc-{dia}-{n:04d}"
        tipo, regra = self._classificar(g)
        trechos = sorted({p["trecho_id"] for p in g})
        pol = poligono([(p["lat"], p["lon"]) for p in g])
        self.con.execute(
            "INSERT INTO incidentes VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (inc_id, tipo, regra, "aberto", json.dumps(trechos),
             json.dumps(sorted(p["ponto_id"] for p in g)),
             json.dumps(sorted({p["predio_id"] for p in g})), json.dumps(pol), inicio, None, None, None))
        self.con.commit()
        inc = self.obter(inc_id)
        await self.publicar("incidente_aberto", incidente_id=inc_id, trecho_ids=trechos, poligono=pol,
                            pontos_afetados=inc["pontos_afetados"], predios_afetados=inc["predios_afetados"],
                            inicio=inicio, tipo_falha=tipo, regra_aplicada=regra)
        for cb in self.ao_abrir:
            asyncio.create_task(cb(inc))
        return inc

    def _atualizar(self, inc: dict, frescos: list[dict]) -> None:
        pontos = inc["ponto_ids"] + [p["ponto_id"] for p in frescos]
        linhas = [dict(r) for r in self.con.execute(
            "SELECT * FROM pontos WHERE ponto_id IN (%s)" % ",".join("?" * len(pontos)), pontos)]
        trechos = sorted({p["trecho_id"] for p in linhas})
        predios = sorted({p["predio_id"] for p in linhas})
        tipo = "rede" if len(predios) >= 2 else inc["tipo_falha"]
        regra = None if tipo == "rede" else inc["regra_aplicada"]
        self.con.execute(
            "UPDATE incidentes SET ponto_ids=?, predio_ids=?, trecho_ids=?, poligono=?, tipo_falha=?, regra_aplicada=? WHERE incidente_id=?",
            (json.dumps(sorted(pontos)), json.dumps(predios), json.dumps(trechos),
             json.dumps(poligono([(p["lat"], p["lon"]) for p in linhas])), tipo, regra, inc["incidente_id"]))
        self.con.commit()

    async def ao_energia_voltou(self, ev_ponto_id: str, trecho_id: str, fim: str) -> None:
        """Fecha o incidente quando todos os pontos dele voltaram."""
        for inc in self.listar(so_abertos=True):
            if ev_ponto_id not in inc["ponto_ids"]:
                continue
            ainda = self.con.execute(
                "SELECT COUNT(*) FROM pontos WHERE status='sem_energia' AND ponto_id IN (%s)"
                % ",".join("?" * len(inc["ponto_ids"])), inc["ponto_ids"]).fetchone()[0]
            if ainda:
                continue
            dur = round((_ts(fim) - _ts(inc["inicio"])).total_seconds() / 60, 1)
            self.con.execute("UPDATE incidentes SET status='fechado', fim=?, duracao_min=? WHERE incidente_id=?",
                             (fim, dur, inc["incidente_id"]))
            self.con.commit()
            await self.publicar("energia_voltou", trecho_id=trecho_id, ponto_id=ev_ponto_id, fim=fim,
                                duracao_min=dur, incidente_id=inc["incidente_id"],
                                trecho_ids=inc["trecho_ids"])
            fechado = self.obter(inc["incidente_id"])
            for cb in self.ao_fechar:
                asyncio.create_task(cb(fechado))

    def zerar(self) -> None:
        self.con.execute("DELETE FROM incidentes")
        self.con.commit()


def _vincular(self, incidente_id: str, ocorrencia_id: str) -> None:
    self.con.execute("UPDATE incidentes SET ocorrencia_id=? WHERE incidente_id=?", (ocorrencia_id, incidente_id))
    self.con.commit()


Agrupador.vincular_ocorrencia = _vincular
