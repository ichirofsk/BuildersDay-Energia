"""CLI do simulador: manda os eventos por HTTP para POST /eventos (contrato v1).

Mesmos 63 pontos e seed do backend (backend/app/simulador.py). SIMULADO.

Uso:
  python sensor/simulador.py vendaval                  # derruba trafo-lrj-07 e 08
  python sensor/simulador.py derrubar trafo-lrj-05
  python sensor/simulador.py predio cond-rua-soares-cabral-62
  python sensor/simulador.py oscilacao trafo-lrj-06
  python sensor/simulador.py religar
  python sensor/simulador.py heartbeats                # loop a cada 10 s
Opção: --url http://localhost:8000
"""
import argparse
import asyncio
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
from app.simulador import PONTOS, Simulador  # noqa: E402


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cenario", choices=["vendaval", "derrubar", "predio", "oscilacao", "religar", "heartbeats"])
    ap.add_argument("alvo", nargs="?")
    ap.add_argument("--url", default="http://localhost:8000")
    a = ap.parse_args()
    async with httpx.AsyncClient(base_url=a.url, timeout=5) as cli:
        async def enviar(ev: dict) -> None:
            r = await cli.post("/eventos", json=ev)
            print(ev["tipo"], ev["ponto_id"], ev["trecho_id"], "->", r.status_code)
        sim = Simulador(enviar)
        if a.cenario == "religar":
            sim.sem_luz = {p["ponto_id"] for p in PONTOS}  # religa quem estiver apagado
        if a.cenario == "heartbeats":
            await sim.heartbeats()
        else:
            n = await sim.rodar(a.cenario, a.alvo)
            print(f"{n} eventos de {a.cenario} enviados (simulado)")


if __name__ == "__main__":
    asyncio.run(main())
