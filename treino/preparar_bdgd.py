"""Chamados de árvore do 1746 perto da rede de cada alimentador (escrito em 28/11/2026).

Entrada: BDGD da Light (ANEEL, base 31/12/2025, ~1,1 GB, fora do git em dataset/bdgd_brutos/)
e o 1746 de poda e árvore da Zona Sul. Saída: data/treino/alimentador_chamados_1746.json com,
para cada alimentador da Zona Sul ligado às interrupções, os horários dos chamados de
"Retirada de árvore caída" a até RAIO_M metros de algum trecho de média tensão (SSDMT) dele.

Ligação interrupção → alimentador: em 2026 a ANEEL traz o código (CTMT.COD_ID); em 2024–2025
traz o nome (CTMT.NOME). Código que não existe na BDGD fica sem ligação (o treino usa o bairro).

Uso: .venv-treino/bin/python treino/preparar_bdgd.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyogrio

RAIZ = Path(__file__).resolve().parents[1]
ZIP = RAIZ / "dataset" / "bdgd_brutos" / "Light_382_2025-12-31.gdb.zip"
GDB = f"/vsizip/{ZIP}/Light_382_2025-12-31_V11_20260824-0926.gdb"
EVENTOS = RAIZ / "data" / "treino" / "eventos_light_zonasul.csv"
CSV_1746 = RAIZ / "dataset" / "datasetBuildersDay_1746_poda-arvore_zonasul_2024-2026.csv"
SAIDA = RAIZ / "data" / "treino" / "alimentador_chamados_1746.json"
RAIO_M = int(__import__("os").getenv("RAIO_M", "500"))
CRS_METROS = "EPSG:31983"  # SIRGAS 2000 / UTM 23S (Rio de Janeiro)
SUBTIPOS = {"Retirada de árvore caída"}


def main() -> None:
    ct = pyogrio.read_dataframe(GDB, layer="CTMT", read_geometry=False, columns=["COD_ID", "NOME"])
    ct = ct.astype(str)
    ev = pd.read_csv(EVENTOS, dtype=str)
    ev = ev[ev.rotulo.notna()]
    por_cod = set(ct.COD_ID)
    nome_para_cod = dict(zip(ct.NOME, ct.COD_ID))
    chave_para_cod = {}
    for a in ev.alimentador.dropna().unique():
        if a in por_cod:
            chave_para_cod[a] = a
        elif a in nome_para_cod:
            chave_para_cod[a] = nome_para_cod[a]
    cods = sorted(set(chave_para_cod.values()))
    lista = ",".join(f"'{c}'" for c in cods)
    seg = pyogrio.read_dataframe(GDB, layer="SSDMT", columns=["CTMT"], where=f"CTMT IN ({lista})")
    seg = seg.to_crs(CRS_METROS)
    print(f"{len(cods)} alimentadores ligados; {len(seg)} trechos de média tensão")

    with open(CSV_1746, encoding="utf-8") as f:
        ch = [r for r in csv.DictReader(f) if r["subtipo"] in SUBTIPOS and r["latitude"] and r["longitude"]]
    pts = gpd.GeoDataFrame({"t": [r["data_inicio"] for r in ch]},
                           geometry=gpd.points_from_xy([float(r["longitude"]) for r in ch],
                                                       [float(r["latitude"]) for r in ch]), crs="EPSG:4326")
    pts = pts.to_crs(CRS_METROS)
    i_pt, i_seg = seg.sindex.query(pts.geometry, predicate="dwithin", distance=RAIO_M)
    pares = pd.DataFrame({"pt": i_pt, "ctmt": seg.CTMT.values[i_seg]}).drop_duplicates()
    por_alim = {c: sorted(pts.t.values[g.pt.values].tolist()) for c, g in pares.groupby("ctmt")}

    linhas = ev.alimentador.isin(chave_para_cod)
    cobertura = {a: round(float(linhas[ev.ano == a].mean()), 3) for a in sorted(ev.ano.unique())}
    SAIDA.write_text(json.dumps({
        "fonte": "BDGD Light base 31/12/2025 (ANEEL) + 1746 'Retirada de árvore caída' (data.rio)",
        "raio_m": RAIO_M, "chave_para_cod": chave_para_cod,
        "chamados_por_alimentador": {c: por_alim.get(c, []) for c in cods},
        "cobertura_por_ano": cobertura,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    com = sum(1 for c in cods if por_alim.get(c))
    print(f"{len(ch)} chamados de árvore caída; {com} alimentadores com ao menos um a até {RAIO_M} m")
    print(f"Quedas rotuladas ligadas a um alimentador da BDGD, por ano: {cobertura}")
    print(f"→ {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
