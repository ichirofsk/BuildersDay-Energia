"""Testes da estimativa inicial (v0), o caso trabalhado de docs/05 e 05b.

A versão calibrada tem os testes dela em test_motor_calibrado.py.
"""
import importlib
import os
import sqlite3

import app.motor as motor_mod


def _motor():
    os.environ["MOTOR_VERSAO"] = "v0"
    m = importlib.reload(motor_mod)
    os.environ.pop("MOTOR_VERSAO")
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    return m.Motor(con)


def _s(**v):
    return {k: {"valor": x, "medida": None, "fonte": "teste"} for k, x in v.items()}


BASE = dict(vento_forte=1, chuva_forte=0, pico_tensao=0, simultaneidade=1,
            calor_pico=0, chamado_1746=1, instabilidade_previa=0, tensao_baixa=0)
CTX = {"trechos_afetados": 2, "predios_afetados": 9}


def test_caso_vendaval():
    r = _motor().calcular_probabilidades("trafo-lrj-07", _s(**BASE), CTX)
    p = {x["causa"]: x["prob"] for x in r["probabilidades"]}
    assert r["regra_aplicada"] is None
    assert round(p["arvore"], 3) == 0.976
    assert round(p["poste_caido"], 3) == 0.018
    assert r["confianca_reportada"] == 0.85 and r["decisao"] == "acionar"
    assert [m["sinal"] for m in r["motivos"]] == ["chamado_1746", "vento_forte", "simultaneidade"]
    assert [m["fator"] for m in r["motivos"]] == [3.0, 2.33, 1.67]
    pf = r["priors_usados"]["prior_final"]
    assert round(pf["arvore"], 3) == 0.444 and round(pf["desgaste"], 3) == 0.248


def test_sensibilidade_investigar():
    r = _motor().calcular_probabilidades("trafo-lrj-07", _s(**{**BASE, "vento_forte": 0, "chamado_1746": 0}), CTX)
    p = {x["causa"]: x["prob"] for x in r["probabilidades"]}
    assert round(p["arvore"], 3) == 0.394 and r["decisao"] == "investigar"


def test_sem_dado_sai_do_produto():
    r = _motor().calcular_probabilidades("trafo-lrj-07", _s(**{**BASE, "vento_forte": "sem_dado"}), CTX)
    assert round(r["probabilidades"][0]["prob"], 3) == 0.936


def test_regras():
    m = _motor()
    assert m.calcular_probabilidades("trafo-lrj-07", {}, {**CTX, "manutencao_programada": "sim"})["regra_aplicada"] == "R2"
    assert m.calcular_probabilidades("trafo-lrj-05", {}, {"predios_afetados": 1, "trechos_afetados": 1})["regra_aplicada"] == "R3"


def test_aprendizado():
    m = _motor()
    antes = m.prior("trafo-lrj-07")["prior_final"]["arvore"]
    m.registrar_confirmacao("trafo-lrj-07", "arvore", "concessionaria")
    assert m.prior("trafo-lrj-07")["prior_final"]["arvore"] > antes
