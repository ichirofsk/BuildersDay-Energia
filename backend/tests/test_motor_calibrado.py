"""Testes da versão calibrada com dados reais (treino/treinar_motor.py, 28/11/2026)."""
import importlib
import json
import os
import sqlite3
from pathlib import Path

import app.motor as motor_mod

ARQ = Path(motor_mod.__file__).with_name("motor_calibrado.json")


def _modulo():
    os.environ.pop("MOTOR_VERSAO", None)
    return importlib.reload(motor_mod)


def _motor():
    m = _modulo()
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    return m.Motor(con)


def _s(**v):
    return {k: {"valor": x, "medida": None, "fonte": "teste"} for k, x in v.items()}


DEMO = dict(vento_forte=1, chuva_forte=0, pico_tensao=0, simultaneidade=1,
            calor_pico=0, chamado_1746=1, instabilidade_previa=0, tensao_baixa=0)
CTX = {"trechos_afetados": 2, "predios_afetados": 9}


def test_carrega_versao_calibrada():
    m = _modulo()
    cal = json.loads(ARQ.read_text(encoding="utf-8"))
    assert m.VERSAO_TABELA == cal["versao"] != "v0-estimativa-inicial"
    assert m.PARAMETROS["tau"] == cal["parametros"]["tau"]
    for tipo, pi in m.PI_BASE.items():
        assert abs(sum(pi.values()) - 1) < 1e-3, tipo
    for n, th in m.THETA.items():
        assert len(th) == len(m.CAUSAS) and all(0 < x < 1 for x in th), n


def test_motor_calibrado_bate_a_v0_no_historico():
    met = json.loads(ARQ.read_text(encoding="utf-8"))["metricas_teste"]
    cal, v0 = met["motor_calibrado"], met["motor_v0_estimativa_inicial"]
    assert cal["log_loss"] < v0["log_loss"] and cal["brier"] < v0["brier"] and cal["ece"] < v0["ece"]
    assert cal["log_loss"] <= met["linha_base_so_prior"]["log_loss"]


def test_demo_vendaval_aciona_arvore():
    r = _motor().calcular_probabilidades("trafo-lrj-07", _s(**DEMO), CTX)
    assert r["causa_mais_provavel"] == "arvore" and r["decisao"] == "acionar"
    assert r["confianca_reportada"] <= r["parametros"]["tau"]
    sinais = [m["sinal"] for m in r["motivos"]]
    assert sinais[0] == "vento_forte" and "chamado_1746" in sinais


def test_sem_vento_nem_1746_investiga():
    r = _motor().calcular_probabilidades("trafo-lrj-07", _s(**{**DEMO, "vento_forte": 0, "chamado_1746": 0}), CTX)
    assert r["decisao"] == "investigar"


def test_sensor_com_instabilidade_aponta_desgaste():
    sinais = {**DEMO, "vento_forte": 0, "chamado_1746": 0, "simultaneidade": 0,
              "instabilidade_previa": 1, "tensao_baixa": 1}
    r = _motor().calcular_probabilidades("trafo-lrj-07", _s(**sinais), CTX)
    assert r["causa_mais_provavel"] == "desgaste"


def test_regras_continuam_valendo():
    m = _motor()
    assert m.calcular_probabilidades("trafo-lrj-07", {}, {**CTX, "manutencao_programada": "sim"})["regra_aplicada"] == "R2"
    assert m.calcular_probabilidades("trafo-lrj-05", {}, {"predios_afetados": 1, "trechos_afetados": 1})["regra_aplicada"] == "R3"
