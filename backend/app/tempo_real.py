"""Hub do WebSocket: toda mensagem tem `tipo` e `timestamp` (CLAUDE.md §5.6)."""
from datetime import datetime, timedelta, timezone

from fastapi import WebSocket

BRT = timezone(timedelta(hours=-3))


def agora_iso() -> str:
    return datetime.now(BRT).isoformat(timespec="seconds")


class Hub:
    def __init__(self) -> None:
        self.clientes: set[WebSocket] = set()

    async def entrar(self, ws: WebSocket) -> None:
        await ws.accept()
        self.clientes.add(ws)

    def sair(self, ws: WebSocket) -> None:
        self.clientes.discard(ws)

    async def publicar(self, tipo: str, **carga) -> None:
        msg = {"tipo": tipo, "timestamp": agora_iso(), **carga}
        mortos = []
        for ws in list(self.clientes):
            try:
                await ws.send_json(msg)
            except Exception:
                mortos.append(ws)
        for ws in mortos:
            self.sair(ws)


hub = Hub()
