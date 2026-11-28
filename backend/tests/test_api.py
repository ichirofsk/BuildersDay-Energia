"""Teste de fumaça da API: sobe o app com banco temporário, sem heartbeats e sem LLM."""
import os
import tempfile

os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "teste.db")
os.environ["SIMULADOR_AUTO"] = "0"
os.environ["ANTHROPIC_API_KEY"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def cliente():
    with TestClient(app) as c:
        assert c.post("/reiniciar").status_code == 200
        yield c


def test_saude(cliente):
    r = cliente.get("/saude")
    assert r.status_code == 200 and r.json()["status"] == "ok"


@pytest.mark.parametrize("rota", ["/app", "/m", "/semluz", "/trilha.js", "/relatorio/exemplo", "/estado"])
def test_paginas_respondem(cliente, rota):
    assert cliente.get(rota).status_code == 200


def test_evento_last_gasp_derruba_ponto(cliente):
    ev = {"ponto_id": "t-001", "predio_id": "p-teste", "trecho_id": "trafo-lrj-07", "tipo": "last_gasp",
          "lat": -22.938, "lon": -43.192, "tensao_v": 0, "bateria_sensor_pct": 90, "canal": "simulador",
          "timestamp": "2026-07-29T17:00:00-03:00"}
    r = cliente.post("/eventos", json=ev)
    assert r.status_code == 201 and r.json()["status_ponto"] == "sem_energia"


def test_evento_sem_fuso_e_rejeitado(cliente):
    ev = {"ponto_id": "t-002", "predio_id": "p", "trecho_id": "x", "tipo": "heartbeat", "lat": 0, "lon": 0,
          "tensao_v": 127, "bateria_sensor_pct": 100, "canal": "simulador", "timestamp": "2026-07-29T17:00:00"}
    assert cliente.post("/eventos", json=ev).status_code == 422


def test_cenario_desconhecido(cliente):
    assert cliente.post("/simulador/nao-existe").status_code == 404


def test_relato_endereco_fora_da_lista(cliente):
    r = cliente.post("/relatos", json={"dispositivo_id": "d1", "origem_local": "endereco", "endereco": "Av. Paulista"})
    assert r.status_code == 422
