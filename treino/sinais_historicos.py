"""Sinais históricos para o treino do motor de causa (escrito em 28/11/2026).

Para cada interrupção real da ANEEL, reconstrói os sinais que o agente teria
no momento da queda, a partir dos mesmos dados públicos que o agente usa ao vivo:

- vento_forte: vento máximo nas 2 h antes do início (Alerta Rio, Vidigal; JB se faltar)
- chuva_forte: maior acumulado de 1 h nas 2 h antes (Alerta Rio, estação Laranjeiras)
- calor_pico: temperatura máxima nas 2 h antes, com início entre 18h e 22h
- chamado_1746: chamado de "Retirada de árvore caída" no bairro do conjunto,
  de 6 h antes até X h depois do início
- simultaneidade: outra interrupção não programada em outro alimentador do mesmo
  conjunto (ou de conjunto vizinho) em até 2 min

Sinais de sensor (pico_tensao, instabilidade_previa, tensao_baixa) não existem no
histórico e ficam sem_dado, como manda a metodologia (05b §7).

Nada aqui inventa número: o que não existe no arquivo vira None (= sem_dado).
"""
from __future__ import annotations

import bisect
import csv
import json
import zipfile
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DATASET = RAIZ / "dataset"

# 2026 vem do repositório; 2024 e 2025 vêm do formulário de exportação do Alerta Rio
# (websempre.rio.rj.gov.br, baixados em 28/11 à tarde, fora do git em dataset/alertario_brutos/).
BRUTOS_AR = DATASET / "alertario_brutos"
ZIP_MET = (DATASET / "dados-hackathon_alertario_meteorologicos_2026_vidigal-jardimbotanico.zip",
           *sorted(BRUTOS_AR.glob("alertario_*_met_*.zip")))
ZIP_PLV = (DATASET / "dados-hackathon_alertario_pluviometricos_2026_laranjeiras.zip",
           *sorted(BRUTOS_AR.glob("alertario_*_plv_*.zip")))
CSV_1746 = DATASET / "datasetBuildersDay_1746_poda-arvore_zonasul_2024-2026.csv"

SUBTIPOS_ARVORE_CAIDA = {"Retirada de árvore caída"}

# Bairros do 1746 atendidos por cada conjunto da Light na Zona Sul.
# Aproximação pela geografia das subestações (os nomes do conjunto são de subestação,
# não de bairro; ver dataset/README.md). É uma premissa do treino, registrada no relatório.
BAIRROS_DO_CONJUNTO = {
    "BOTAFOGO": ["Botafogo", "Urca", "Flamengo"],
    "COPACABANA": ["Copacabana"],
    "LEME": ["Leme", "Copacabana"],
    "POSTO SEIS": ["Copacabana", "Ipanema"],
    "HUMAITA": ["Humaitá", "Botafogo", "Lagoa"],
    "JARDIM BOTANICO": ["Jardim Botânico", "Gávea", "Lagoa"],
    "LEBLON": ["Leblon", "Ipanema", "Gávea"],
    "SAMARITANO": ["Botafogo", "Laranjeiras", "Cosme Velho"],
    "SAO CONRADO": ["São Conrado", "Vidigal", "Rocinha"],
    "FREI CANECA": ["Catete", "Glória"],
    "SANTO ANTONIO": ["Glória", "Catete"],
}


def chave_conjunto(nome: str) -> str | None:
    n = (nome or "").upper()
    for k in BAIRROS_DO_CONJUNTO:
        if n.startswith(k):
            return k
    return None


def _num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def _serie(zips: tuple, prefixo: str, col: int) -> tuple[list[datetime], list[float]]:
    """Série (tempos, valores) de uma coluna de todos os meses de uma estação, em todos os ZIPs."""
    pares = []
    for zip_path in zips:
        if not Path(zip_path).exists():
            continue
        with zipfile.ZipFile(zip_path) as z:
            nomes = sorted(n for n in z.namelist() if n.startswith(prefixo))
            linhas = [l for n in nomes for l in z.read(n).decode("latin-1").splitlines()]
        for linha in linhas:
            p = linha.split()
            if len(p) <= col or not (p[0][:2].isdigit() and "/" in p[0][:6]):
                continue
            v = _num(p[col])
            if v is None:
                continue
            try:
                t = datetime.strptime(f"{p[0]} {p[1]}", "%d/%m/%Y %H:%M:%S")
            except ValueError:
                continue
            pares.append((t, v))
    pares = sorted(set(pares))
    return [t for t, _ in pares], [v for _, v in pares]


@lru_cache(maxsize=None)
def _serie_cache(zips: tuple, prefixo: str, col: int):
    return _serie(zips, prefixo, col)


def _max_janela(serie, ini: datetime, fim: datetime) -> float | None:
    ts, vs = serie
    a, b = bisect.bisect_left(ts, ini), bisect.bisect_right(ts, fim)
    return max(vs[a:b]) if b > a else None


# Colunas depois do split (a coluna HBV vem vazia): Met = dia hora chuva dir vel temp ...
#                                                   Plv = dia hora 05min 10min 15min 01h ...
def vento_max(t: datetime, depois_min: float = 0) -> float | None:
    """Vento máximo de 2 h antes até `depois_min` depois do início registrado.
    A folga existe porque o horário de início da ANEEL e o relógio da estação não
    batem ao minuto (no vendaval de 29/07 a Light registrou 16h40; a rajada foi 16h45)."""
    for est in ("vidigal_", "jardim_botanico_"):
        v = _max_janela(_serie_cache(ZIP_MET, est, 4), t - timedelta(hours=2), t + timedelta(minutes=depois_min))
        if v is not None:
            return v
    return None


def temp_max(t: datetime) -> float | None:
    for est in ("jardim_botanico_", "vidigal_"):
        v = _max_janela(_serie_cache(ZIP_MET, est, 5), t - timedelta(hours=2), t)
        if v is not None:
            return v
    return None


def chuva_1h_max(t: datetime, depois_min: float = 0) -> float | None:
    """Maior acumulado de 1 h (estação Laranjeiras) até `depois_min` depois do início."""
    return _max_janela(_serie_cache(ZIP_PLV, "laranjeiras_", 5), t - timedelta(hours=1), t + timedelta(minutes=depois_min))


@lru_cache(maxsize=None)
def _chamados_por_bairro() -> dict[str, list[datetime]]:
    out: dict[str, list[datetime]] = {}
    with open(CSV_1746, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["subtipo"] not in SUBTIPOS_ARVORE_CAIDA:
                continue
            try:
                t = datetime.fromisoformat(r["data_inicio"])
            except ValueError:
                continue
            out.setdefault(r["bairro"], []).append(t)
    for v in out.values():
        v.sort()
    return out


def chamados_arvore(conjunto: str, t: datetime, antes_h: float = 6, depois_h: float = 2) -> int | None:
    k = chave_conjunto(conjunto)
    if k is None:
        return None
    idx = _chamados_por_bairro()
    ini, fim = t - timedelta(hours=antes_h), t + timedelta(hours=depois_h)
    n = 0
    for b in BAIRROS_DO_CONJUNTO[k]:
        ts = idx.get(b, [])
        n += bisect.bisect_right(ts, fim) - bisect.bisect_left(ts, ini)
    return n


def cobertura_clima(t: datetime) -> bool:
    """Alerta Rio disponível: 2024 e 2025 (se baixados) e jan–nov/2026."""
    ini = datetime(2024, 1, 1) if len(ZIP_MET) > 1 else datetime(2026, 1, 1)
    return ini <= t <= datetime(2026, 11, 28)


# ---------------------------------------------------------------- BDGD (localização exata)
ARQ_BDGD = RAIZ / "data" / "treino" / "alimentador_chamados_1746.json"


@lru_cache(maxsize=None)
def _bdgd() -> dict:
    if not ARQ_BDGD.exists():
        return {"chave_para_cod": {}, "chamados_por_alimentador": {}}
    d = json.loads(ARQ_BDGD.read_text(encoding="utf-8"))
    d["_tempos"] = {c: sorted(datetime.fromisoformat(t) for t in ts)
                    for c, ts in d["chamados_por_alimentador"].items()}
    return d


def chamados_arvore_rede(alimentador: str, t: datetime, antes_h: float = 6, depois_h: float = 2) -> int | None:
    """Chamados de árvore caída a até 500 m da rede de média tensão do alimentador (BDGD).
    None quando o alimentador da interrupção não existe na BDGD (o treino cai no bairro)."""
    d = _bdgd()
    cod = d["chave_para_cod"].get(str(alimentador))
    if cod is None:
        return None
    ts = d["_tempos"].get(cod, [])
    ini, fim = t - timedelta(hours=antes_h), t + timedelta(hours=depois_h)
    return bisect.bisect_right(ts, fim) - bisect.bisect_left(ts, ini)
