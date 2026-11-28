"""SQLite simples: log de eventos + estado atual de cada ponto."""
import os
import sqlite3
from pathlib import Path

CAMINHO = Path(os.getenv("DB_PATH", Path(__file__).resolve().parent.parent / "estado.db"))

ESQUEMA = """
CREATE TABLE IF NOT EXISTS eventos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ponto_id TEXT NOT NULL, predio_id TEXT NOT NULL, trecho_id TEXT NOT NULL,
  tipo TEXT NOT NULL, lat REAL NOT NULL, lon REAL NOT NULL,
  tensao_v REAL NOT NULL, bateria_sensor_pct REAL NOT NULL,
  canal TEXT NOT NULL, timestamp TEXT NOT NULL,
  recebido_em TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_eventos_trecho ON eventos(trecho_id, timestamp);
CREATE TABLE IF NOT EXISTS pontos (
  ponto_id TEXT PRIMARY KEY, predio_id TEXT NOT NULL, trecho_id TEXT NOT NULL,
  lat REAL NOT NULL, lon REAL NOT NULL, status TEXT NOT NULL,
  tensao_v REAL, bateria_sensor_pct REAL, canal TEXT,
  ultimo_evento TEXT, ultimo_contato TEXT, sem_energia_desde TEXT
);
"""


def conectar() -> sqlite3.Connection:
    con = sqlite3.connect(CAMINHO, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    return con


def iniciar(con: sqlite3.Connection) -> None:
    con.executescript(ESQUEMA)
    con.commit()


def zerar(con: sqlite3.Connection) -> None:
    con.executescript("DELETE FROM eventos; DELETE FROM pontos;")
    con.commit()
