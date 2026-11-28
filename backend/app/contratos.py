"""Contratos v1 (CLAUDE.md §5). Não renomear campos sem o time."""
from datetime import datetime, timedelta
from typing import Literal

from pydantic import BaseModel, field_validator


class Evento(BaseModel):
    """POST /eventos — sensor, simulador ou notebook → backend (§5.1)."""
    ponto_id: str
    predio_id: str
    trecho_id: str
    tipo: Literal["heartbeat", "last_gasp", "energia_voltou"]
    lat: float
    lon: float
    tensao_v: float
    bateria_sensor_pct: float
    canal: Literal["simulador", "notebook", "lora", "4g"]
    timestamp: datetime

    @field_validator("timestamp")
    @classmethod
    def exige_fuso(cls, v: datetime) -> datetime:
        if v.tzinfo is None or v.utcoffset() is None:
            raise ValueError("timestamp precisa de fuso (ex.: -03:00)")
        return v


STATUS_POR_TIPO = {
    "heartbeat": "energizado",
    "last_gasp": "sem_energia",
    "energia_voltou": "energizado",
}


class Relato(BaseModel):
    """POST /relatos — página "Estou sem luz" → backend (§5.4; síndico = v1.2). Nunca IP."""
    relato_id: str | None = None
    canal: Literal["web", "sindico"] = "web"
    dispositivo_id: str
    origem_local: Literal["gps", "endereco"]
    lat: float | None = None
    lon: float | None = None
    endereco: str | None = None
    predio_id: str | None = None
    timestamp: datetime | None = None


class PatchOcorrencia(BaseModel):
    status: Literal["aberta", "preventivo", "em_atendimento", "resolvida", "escalada"] | None = None
    causa_confirmada: str | None = None
    confirmado_por: Literal["sindico", "foto_sindico", "foto_morador", "concessionaria"] | None = None
    evidencia_url: str | None = None
    confirmado_em: str | None = None
    fim: str | None = None
    duracao_min: float | None = None
