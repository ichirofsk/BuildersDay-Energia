"""Ferramentas de contexto do agente: leem o snapshot dos dados públicos.

Modo replay: a queda da demo é "encaixada" no instante de referência do vendaval
de 29/07/2026 (SNAPSHOT_INSTANTE, padrão 17:00, logo depois do pico de 60,4 km/h
no Vidigal às 16:45). Toda resposta diz a origem. Nada aqui inventa número:
o que não existe no arquivo vira `sem_dado`.
"""
import csv
import io
import math
import os
import random
import zipfile
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PASTA = Path(os.getenv("PASTA_DADOS_BRUTOS", RAIZ / "dataset"))
INSTANTE = datetime.fromisoformat(os.getenv("SNAPSHOT_INSTANTE", "2026-07-29T17:00:00-03:00"))
ORIGEM = f"snapshot de {INSTANTE:%d/%m/%Y}"
from .motor import LIMIARES  # noqa: E402  (limiares da versão do motor em uso: v0 ou calibrada)

LIMIAR_VENTO, LIMIAR_CHUVA, LIMIAR_CALOR = LIMIARES["vento_kmh"], LIMIARES["chuva_mm_h"], LIMIARES["calor_c"]
JANELA_1746_DEPOIS_H = LIMIARES["janela_1746_depois_h"]
SUBTIPOS_1746 = set(LIMIARES["subtipos_1746"]) if LIMIARES.get("subtipos_1746") else None
RAIO_1746_M = float(LIMIARES.get("raio_1746_m") or 500)

# Chamado 1746 do cenário (docs/07 §3.3): SIMULADO, a ~300 m do trafo-lrj-07.
CHAMADO_SIMULADO = {"id_chamado": "sim-1746-0001", "subtipo": "Queda de árvore sobre a rede (simulado)",
                    "lat": -22.93995, "lon": -43.19445, "minutos_apos_corte": 20, "simulado": True}
TRECHOS_DEMO = {"trafo-lrj-07", "trafo-lrj-08"}


def _dist(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6_371_000 * math.asin(math.sqrt(h))


def _num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


@lru_cache
def _serie_alertario(arquivo_zip: str, nome: str) -> list[list[str]]:
    with zipfile.ZipFile(PASTA / arquivo_zip) as z:
        texto = z.read(nome).decode("latin-1")
    return [l.split() for l in texto.splitlines() if l[:2].isdigit() and "/" in l[:6]]


def _janela(linhas, ini: datetime, fim: datetime):
    for l in linhas:
        try:
            t = datetime.strptime(f"{l[0]} {l[1]}", "%d/%m/%Y %H:%M:%S").replace(tzinfo=INSTANTE.tzinfo)
        except ValueError:
            continue
        if ini <= t <= fim:
            yield t, l


def _met(estacao: str):
    return _serie_alertario("dados-hackathon_alertario_meteorologicos_2026_vidigal-jardimbotanico.zip",
                            f"{estacao}_{INSTANTE:%Y%m}_Met.txt")


def buscar_vento() -> dict:
    """Vento máximo nas 2 h antes do corte. Vidigal = estação de referência da Zona Sul."""
    estacoes = []
    for est, nome in (("jardim_botanico", "Jardim Botânico"), ("vidigal", "Vidigal")):
        try:
            leit = [(t, _num(l[4])) for t, l in _janela(_met(est), INSTANTE - timedelta(hours=2), INSTANTE)]
        except (KeyError, FileNotFoundError, IndexError):
            leit = []
        leit = [(t, v) for t, v in leit if v is not None]
        if leit:
            t, v = max(leit, key=lambda x: x[1])
            estacoes.append({"estacao": nome, "max_kmh": v, "horario": t.isoformat()})
        else:
            estacoes.append({"estacao": nome, "max_kmh": None, "horario": None})
    ref = next((e for e in estacoes if e["max_kmh"] is not None), None)
    valor = "sem_dado" if not ref else int(ref["max_kmh"] >= LIMIAR_VENTO)
    return {"sinal": "vento_forte", "valor": valor,
            "medida": f"{ref['max_kmh']:.1f} km/h".replace(".", ",") if ref else "sem dado",
            "fonte": f"Alerta Rio, estação {ref['estacao']}" if ref else "Alerta Rio (sem anemômetro com dado)",
            "horario": ref["horario"] if ref else None, "limiar": f">= {LIMIAR_VENTO:.0f} km/h nas 2 h antes",
            "estacoes": estacoes, "origem": ORIGEM}


def buscar_chuva() -> dict:
    """Chuva acumulada na hora anterior, pluviômetro Laranjeiras (estação 31)."""
    try:
        linhas = _serie_alertario("dados-hackathon_alertario_pluviometricos_2026_laranjeiras.zip",
                                  f"laranjeiras_{INSTANTE:%Y%m}_Plv.txt")
        leit = [(t, _num(l[5])) for t, l in _janela(linhas, INSTANTE - timedelta(hours=1), INSTANTE)]
        leit = [(t, v) for t, v in leit if v is not None]
    except (KeyError, FileNotFoundError, IndexError):
        leit = []
    if not leit:
        return {"sinal": "chuva_forte", "valor": "sem_dado", "medida": "sem dado",
                "fonte": "Alerta Rio, estação Laranjeiras", "horario": None, "origem": ORIGEM}
    t, mm = max(leit, key=lambda x: x[1])
    return {"sinal": "chuva_forte", "valor": int(mm >= LIMIAR_CHUVA), "medida": f"{mm:.1f} mm/h".replace(".", ","),
            "fonte": "Alerta Rio, estação Laranjeiras", "horario": t.isoformat(),
            "limiar": f">= {LIMIAR_CHUVA:.0f} mm na hora anterior", "origem": ORIGEM}


def buscar_calor() -> dict:
    """Temperatura >= 32 °C e corte entre 18h e 22h."""
    temps = []
    for est in ("vidigal", "jardim_botanico"):
        try:
            temps += [_num(l[5]) for _, l in _janela(_met(est), INSTANTE - timedelta(hours=1), INSTANTE)]
        except (KeyError, FileNotFoundError, IndexError):
            pass
    temps = [x for x in temps if x is not None]
    if not temps:
        return {"sinal": "calor_pico", "valor": "sem_dado", "medida": "temperatura sem dado",
                "fonte": "Alerta Rio (Vidigal, Jardim Botânico)", "horario": INSTANTE.isoformat(), "origem": ORIGEM}
    tmax = max(temps)
    pico = 18 <= INSTANTE.hour < 22
    return {"sinal": "calor_pico", "valor": int(tmax >= LIMIAR_CALOR and pico),
            "medida": f"{tmax:.1f} °C às {INSTANTE:%H:%M}".replace(".", ","),
            "fonte": "Alerta Rio", "horario": INSTANTE.isoformat(), "origem": ORIGEM}


@lru_cache
def _chamados_1746() -> list[dict]:
    with open(PASTA / "datasetBuildersDay_1746_poda-arvore_zonasul_2024-2026.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def buscar_chamados_1746(lat: float, lon: float, trecho_ids: list[str], raio_m: float = RAIO_1746_M) -> dict:
    """Chamados de árvore a até 500 m, de 6 h antes a JANELA_1746_DEPOIS_H depois do corte.
    Na versão calibrada, só os subtipos que o treino usou (ex.: "Retirada de árvore caída")."""
    ini, fim = INSTANTE - timedelta(hours=6), INSTANTE + timedelta(hours=JANELA_1746_DEPOIS_H)
    reais = []
    for c in _chamados_1746():
        la, lo = _num(c["latitude"]), _num(c["longitude"])
        if la is None or lo is None:
            continue
        if SUBTIPOS_1746 and c.get("subtipo") not in SUBTIPOS_1746:
            continue
        try:
            t = datetime.fromisoformat(c["data_inicio"]).replace(tzinfo=INSTANTE.tzinfo)
        except ValueError:
            continue
        if not (ini <= t <= fim):
            continue
        d = _dist((lat, lon), (la, lo))
        if d <= raio_m:
            reais.append({"id_chamado": c["id_chamado"], "subtipo": c["subtipo"], "abertura": t.isoformat(),
                          "distancia_m": round(d), "bairro": c["bairro"], "simulado": False})
    simulados = []
    if TRECHOS_DEMO & set(trecho_ids):
        d = _dist((lat, lon), (CHAMADO_SIMULADO["lat"], CHAMADO_SIMULADO["lon"]))
        if d <= raio_m:
            simulados.append({**CHAMADO_SIMULADO, "distancia_m": round(d)})
    todos = reais + simulados
    perto = min(todos, key=lambda c: c["distancia_m"]) if todos else None
    medida = (f"{len(todos)} chamado(s); o mais perto a {perto['distancia_m']} m"
              + (" (simulado)" if perto and perto["simulado"] else "")) if todos else "nenhum chamado no raio"
    return {"sinal": "chamado_1746", "valor": int(bool(todos)), "medida": medida,
            "fonte": "1746 (data.rio)" + (" + chamado do cenário simulado" if simulados else ""),
            "horario": INSTANTE.isoformat(), "limiar": f"a até {raio_m:.0f} m, de 6 h antes a {JANELA_1746_DEPOIS_H:g} h depois",
            "chamados_reais": reais[:10], "chamados_simulados": simulados,
            "origem": ORIGEM}


@lru_cache
def _manutencao() -> list[dict]:
    with open(PASTA / "dados-hackathon_light_manutencao-programada.csv", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


RUAS_TRECHO = {"trafo-lrj-03": "GAGO COUTINHO", "trafo-lrj-04": "IPIRANGA", "trafo-lrj-05": "SOARES CABRAL",
               "trafo-lrj-06": "PEREIRA DA SILVA", "trafo-lrj-07": "LARANJEIRAS",
               "trafo-lrj-08": "LARANJEIRAS", "trafo-lrj-09": "ALICE"}


def consultar_manutencao_programada(trecho_ids: list[str]) -> dict:
    """Agenda pública da concessionária para Laranjeiras no dia de referência."""
    dia = INSTANTE.date().isoformat()
    ruas = {RUAS_TRECHO.get(t, "") for t in trecho_ids}
    avisos = []
    for r in _manutencao():
        if r.get("city", "").upper() != "RIO DE JANEIRO" or r.get("surbub", "").upper() != "LARANJEIRAS":
            continue
        if not r.get("data", "").startswith(dia):
            continue
        avisos.append({"id": r["Id"], "data": r["data"][:10], "janela": r["timerange"], "endereco": r["address"],
                       "bate_com_trecho": any(rua and rua in r["address"].upper() for rua in ruas)})
    bate = any(a["bate_com_trecho"] for a in avisos)
    return {"manutencao_programada": bate, "avisos_no_bairro": avisos, "dia_consultado": dia,
            "fonte": "Agenda pública de desligamentos programados da Light (CSV recortado)", "origem": ORIGEM}


def consultar_tipo_rede(trecho_id: str) -> dict:
    return {"trecho_id": trecho_id, "tipo_rede": "aerea", "conjunto_aneel": "15078 SAMARITANO AEREO URBANO (a confirmar)",
            "fonte": "Nome do conjunto ANEEL (sufixo AEREO); ligação trecho→conjunto a confirmar"}


def consultar_predios(predio_ids: list[str]) -> dict:
    """Cadastro dos condomínios clientes. SIMULADO (seed fixa); equipamento médico é só contagem (LGPD)."""
    seed = int(os.getenv("SEED", "20260729"))
    out = []
    for p in sorted(predio_ids):
        rng = random.Random(f"{seed}-{p}")
        out.append({"predio_id": p,
                    "moradores_com_equipamento_medico": 1 if p.endswith("-120") else rng.choice([0, 0, 0, 1]),
                    "cargas_essenciais_em_bateria": ["bomba_agua", "elevador", "portao"][: rng.choice([2, 3])],
                    "autonomia_bateria_min": rng.choice([150, 190, 210, 240, 300])})
    return {"predios": out, "total_equipamento_medico": sum(x["moradores_com_equipamento_medico"] for x in out),
            "autonomia_minima_min": min((x["autonomia_bateria_min"] for x in out), default=None),
            "simulado": True, "fonte": "Cadastro dos condomínios (simulado)"}
