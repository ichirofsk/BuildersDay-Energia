"""Simulador de pontos em Laranjeiras (CLAUDE.md §2 P0.1, docs/07 §3.3).

7 trechos × 9 pontos = 63 pontos, seed fixa 20260729. O 1º ponto de cada trecho
é o sensor âncora, no centro. Cenários: vendaval (derruba 07 e 08), oscilacao,
predio (queda de um prédio só), derrubar trecho X e religar.
Tudo aqui é SIMULADO e sai com canal "simulador".
"""
import asyncio
import math
import os
import random
from datetime import datetime, timedelta, timezone
from typing import Awaitable, Callable

BRT = timezone(timedelta(hours=-3))
SEED = int(os.getenv("SEED", "20260729"))
TENSAO_NOMINAL = 127.0
PONTOS_POR_TRECHO = 9

# docs/07-front-prototipo.md §3.3 — centro de cada trecho e rua de referência.
TRECHOS = {
    "trafo-lrj-03": (-22.93122, -43.18108, "rua-gago-coutinho"),
    "trafo-lrj-04": (-22.93330, -43.18500, "rua-ipiranga"),
    "trafo-lrj-05": (-22.93567, -43.18591, "rua-soares-cabral"),
    "trafo-lrj-06": (-22.93094, -43.19014, "rua-pereira-da-silva"),
    "trafo-lrj-07": (-22.93845, -43.19225, "rua-pires-almeida"),
    "trafo-lrj-08": (-22.93664, -43.18984, "rua-cardoso-junior"),
    "trafo-lrj-09": (-22.93525, -43.19377, "rua-alice"),
}
# 07 + 08 = 18 pontos em 9 prédios (docs/07 §3.3): 07 tem 4 prédios, os outros 5.
PREDIOS_POR_TRECHO = {"trafo-lrj-07": 4}
TRECHOS_VENDAVAL = ["trafo-lrj-07", "trafo-lrj-08"]


def _gerar_pontos() -> list[dict]:
    rng = random.Random(SEED)
    pontos, n = [], 0
    for trecho_id, (lat0, lon0, rua) in TRECHOS.items():
        n_predios = PREDIOS_POR_TRECHO.get(trecho_id, 5)
        numeros = sorted(rng.sample(range(20, 400, 2), n_predios))
        if trecho_id == "trafo-lrj-07":
            numeros[0] = 120  # "Cond. Pires de Almeida 120", usado nas telas
        for i in range(PONTOS_POR_TRECHO):
            n += 1
            if i == 0:
                lat, lon = lat0, lon0
            else:
                dist = rng.uniform(40, 150)
                ang = rng.uniform(0, 2 * math.pi)
                lat = lat0 + (dist * math.cos(ang)) / 111_320
                lon = lon0 + (dist * math.sin(ang)) / (111_320 * math.cos(math.radians(lat0)))
            predio = numeros[min(i * n_predios // PONTOS_POR_TRECHO, n_predios - 1)]
            pontos.append({
                "ponto_id": f"lrj-{n:03d}",
                "predio_id": f"cond-{rua}-{predio}",
                "trecho_id": trecho_id,
                "ancora": i == 0,
                "lat": round(lat, 6),
                "lon": round(lon, 6),
            })
    return pontos


PONTOS = _gerar_pontos()


def agora() -> str:
    return datetime.now(BRT).isoformat(timespec="seconds")


def evento(p: dict, tipo: str, tensao: float | None = None, rng: random.Random | None = None) -> dict:
    if tensao is None:
        tensao = 0.0 if tipo == "last_gasp" else round(TENSAO_NOMINAL + (rng or random).uniform(-2.5, 2.5), 1)
    return {
        "ponto_id": p["ponto_id"], "predio_id": p["predio_id"], "trecho_id": p["trecho_id"],
        "tipo": tipo, "lat": p["lat"], "lon": p["lon"], "tensao_v": tensao,
        "bateria_sensor_pct": 97 if p["ancora"] else 100,
        "canal": "simulador", "timestamp": agora(),
    }


def pontos_do_trecho(*trechos: str) -> list[dict]:
    return [p for p in PONTOS if p["trecho_id"] in trechos]


Enviar = Callable[[dict], Awaitable[None]]


class Simulador:
    """Guarda quem está sem luz para os heartbeats não religarem ninguém."""

    def __init__(self, enviar: Enviar):
        self.enviar = enviar
        self.sem_luz: set[str] = set()
        self.rng = random.Random(SEED)
        self._hb_task: asyncio.Task | None = None

    async def heartbeats(self, intervalo: float = 10.0) -> None:
        while True:
            for p in PONTOS:
                if p["ponto_id"] not in self.sem_luz:
                    await self.enviar(evento(p, "heartbeat", rng=self.rng))
            await asyncio.sleep(intervalo)

    def ligar_heartbeats(self, intervalo: float = 10.0) -> None:
        if not self._hb_task or self._hb_task.done():
            self._hb_task = asyncio.create_task(self.heartbeats(intervalo))

    async def derrubar(self, pontos: list[dict], passo_s: float = 0.15) -> int:
        n = 0
        for p in pontos:
            if p["ponto_id"] in self.sem_luz:
                continue
            self.sem_luz.add(p["ponto_id"])
            await self.enviar(evento(p, "last_gasp"))
            n += 1
            await asyncio.sleep(passo_s)
        return n

    async def religar(self, pontos: list[dict] | None = None, passo_s: float = 0.08) -> int:
        alvo = [p for p in (pontos or PONTOS) if p["ponto_id"] in self.sem_luz]
        for p in alvo:
            self.sem_luz.discard(p["ponto_id"])
            await self.enviar(evento(p, "energia_voltou", rng=self.rng))
            await asyncio.sleep(passo_s)
        return len(alvo)

    # ---- cenários ----
    async def vendaval(self) -> int:
        return await self.derrubar(pontos_do_trecho(*TRECHOS_VENDAVAL))

    async def predio(self, predio_id: str | None = None) -> int:
        if predio_id is None:
            predio_id = pontos_do_trecho("trafo-lrj-05")[0]["predio_id"]
        return await self.derrubar([p for p in PONTOS if p["predio_id"] == predio_id])

    async def oscilacao(self, trecho_id: str = "trafo-lrj-06", ciclos: int = 6) -> int:
        """Desgaste: tensão fora da faixa e microinterrupções antes do corte."""
        pts = pontos_do_trecho(trecho_id)
        for c in range(ciclos):
            for p in pts:
                v = round(self.rng.choice([104, 108, 112, 138, 141]) + self.rng.uniform(-2, 2), 1)
                await self.enviar(evento(p, "heartbeat", tensao=v))
            await asyncio.sleep(0.5)
        return await self.derrubar(pts)

    async def rodar(self, cenario: str, alvo: str | None = None) -> int:
        if cenario == "vendaval":
            return await self.vendaval()
        if cenario == "predio":
            return await self.predio(alvo)
        if cenario == "oscilacao":
            return await self.oscilacao(alvo or "trafo-lrj-06")
        if cenario == "derrubar":
            return await self.derrubar(pontos_do_trecho(alvo or "trafo-lrj-07"))
        if cenario == "religar":
            return await self.religar(pontos_do_trecho(alvo) if alvo else None)
        raise ValueError(f"cenário desconhecido: {cenario}")
