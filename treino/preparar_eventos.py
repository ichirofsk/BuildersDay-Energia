"""Recorte das interrupções da ANEEL para o treino do motor (escrito em 28/11/2026).

Entrada: dataset/aneel_brutos/interrupcoes-{2024,2025,2026}.parquet (dados abertos da
ANEEL, fora do git). Saída: data/treino/eventos_light_zonasul.csv (no git).

Filtros:
1. Distribuidora LIGHT SESA, conjuntos da Zona Sul e vizinhos (dataset/README.md).
2. Só interrupções não programadas (programada é a regra R2 do motor, não entra no Bayes).
3. Só quedas de rede: 5 ou mais unidades consumidoras afetadas. Queda de 1 cliente é
   falha local (regra R3), que o sensor do trecho não enxerga como queda de rede.
4. 2024 e 2025 vêm com cada interrupção repetida: uma linha por NumOrdemInterrupcao.

Rótulo: a causa registrada pela distribuidora, mapeada para as 7 causas do motor
(MAPA_CAUSA abaixo). Causas que não são falha da rede do trecho (roubo, vandalismo,
erro de operação, defeito interno do cliente etc.) ficam fora, com o motivo na coluna
`excluido`.

Uso: .venv-treino/bin/python treino/preparar_eventos.py
"""
from __future__ import annotations

import sys
import unicodedata
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = RAIZ / "dataset" / "aneel_brutos"
SAIDA = RAIZ / "data" / "treino" / "eventos_light_zonasul.csv"

LIGHT = "LIGHT SESA          "
ZONA_SUL = ("SAMARITANO", "HUMAITA", "BOTAFOGO", "COPACABANA", "LEME", "POSTO SEIS",
            "JARDIM BOTANICO", "LEBLON", "SAO CONRADO", "FREI CANECA", "SANTO ANTONIO")
MIN_CONSUMIDORES = 5

# Detalhe do fato gerador (normalizado) → causa do motor.
# PREMISSA: "Vento" vira `arvore`. Em rede aérea, o vento derruba galho ou árvore
# sobre os cabos; foi o rótulo dominante do vendaval de 29/07/2026 (327 de 697 na
# Zona Sul). O relatório do treino mede o efeito desta premissa.
MAPA_CAUSA = {
    "ARVORE OU VEGETACAO": "arvore",
    "VENTO": "arvore",
    "DESCARGA ATMOSFERICA": "raio",
    "ABALROAMENTO": "poste_caido",
    "ACIDENTE": "poste_caido",
    "FALHA DE MATERIAL OU EQUIPAMENTO": "desgaste",
    "SOBRECARGA": "sobrecarga",
    "ALIVIO DE CARGA": "sobrecarga",
    "INUNDACAO": "agua_camara",
    "NAO IDENTIFICADA": "desconhecida",
    "NAO CLASSIFICADA": "desconhecida",
    "MEIO AMBIENTE": "desconhecida",  # meio ambiente sem detalhamento
}


def _norm(s) -> str:
    s = str(s or "").replace("??", "A")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return " ".join(s.upper().split())


def _rotulo(causa: str, detalhe: str) -> tuple[str | None, str | None]:
    """(rótulo, motivo_exclusão). Recebe causa e detalhe já normalizados."""
    if detalhe in MAPA_CAUSA:
        return MAPA_CAUSA[detalhe], None
    if detalhe in ("SEM DETALHAMENTO", "") and causa in MAPA_CAUSA:
        return MAPA_CAUSA[causa], None
    return None, f"fora da taxonomia: {causa} / {detalhe}".strip(" /")


def _tipo_rede(conjunto: str) -> str:
    c = _norm(conjunto)
    if "SUBTERRANEO" in c:
        return "subterranea"
    if "AEREO" in c:
        return "aerea"
    return "subterranea"  # COPACABANA e LEBLON: rede majoritariamente subterrânea (premissa)


def _filtro_zs(df: pd.DataFrame) -> pd.DataFrame:
    return df[df.DscConjuntoUnidadeConsumidora.map(_norm).str.startswith(ZONA_SUL)]


def ler_2026() -> pd.DataFrame:
    df = pq.read_table(BRUTOS / "interrupcoes-2026.parquet", filters=[("SigAgente", "==", LIGHT)]).to_pandas()
    df = _filtro_zs(df)
    out = pd.DataFrame({
        "id": df.CodInterrupcao.astype(str),
        "conjunto": df.DscConjuntoUnidadeConsumidora.map(_norm),
        "cod_conjunto": df.CodConjUnidadeConsumidora.astype(str),
        "alimentador": df.CodAlimentador.astype(str),
        "inicio": pd.to_datetime(df.DatInicioInterrupcao),
        "fim": pd.to_datetime(df.DatFimInterrupcao),
        "consumidores": pd.to_numeric(df.QtdConsumidoresAfetados, errors="coerce"),
        "elemento": df.DscTipoElementoInterrompido,
        "programada": df.DscFatoGeradorTipo.map(_norm) == "PROGRAMADA",
        "externa": df.DscFatoGeradorOrigem.map(_norm) == "EXTERNA",
        "causa_aneel": df.DscFatoGeradorCausa.map(_norm),
        "detalhe_aneel": df.DscFatoGeradorDetalhe.map(_norm),
    })
    return out


def ler_antigo(ano: int) -> pd.DataFrame:
    df = pq.read_table(BRUTOS / f"interrupcoes-{ano}.parquet", filters=[("SigAgente", "==", LIGHT)]).to_pandas()
    df = _filtro_zs(df).drop_duplicates("NumOrdemInterrupcao")
    partes = df.DscFatoGeradorInterrupcao.map(_norm).str.split(" - ")
    out = pd.DataFrame({
        "id": df.NumOrdemInterrupcao.astype(str),
        "conjunto": df.DscConjuntoUnidadeConsumidora.map(_norm),
        "cod_conjunto": df.IdeConjuntoUnidadeConsumidora.astype(str),
        "alimentador": df.DscAlimentadorSubestacao.astype(str),
        "inicio": pd.to_datetime(df.DatInicioInterrupcao),
        "fim": pd.to_datetime(df.DatFimInterrupcao),
        "consumidores": pd.to_numeric(df.NumUnidadeConsumidora, errors="coerce"),
        "elemento": None,
        "programada": df.DscTipoInterrupcao.map(_norm) == "PROGRAMADA",
        "externa": partes.str[0] == "EXTERNA",
        "causa_aneel": partes.str[2].fillna(""),
        "detalhe_aneel": partes.str[3].fillna("SEM DETALHAMENTO"),
    })
    return out


def main() -> None:
    df = pd.concat([ler_antigo(2024), ler_antigo(2025), ler_2026()], ignore_index=True)
    total = len(df)
    df["ano"] = df.inicio.dt.year
    df["tipo_rede"] = df.conjunto.map(_tipo_rede)
    rot = [_rotulo(c, d) for c, d in zip(df.causa_aneel, df.detalhe_aneel)]
    df["rotulo"] = [r for r, _ in rot]
    df["excluido"] = [m for _, m in rot]
    df.loc[df.programada, "excluido"] = "programada (regra R2)"
    df.loc[df.externa & df.excluido.isna(), "excluido"] = "origem externa ao sistema de distribuição"
    df.loc[(df.consumidores < MIN_CONSUMIDORES) & df.excluido.isna(), "excluido"] = \
        f"menos de {MIN_CONSUMIDORES} consumidores (falha local, regra R3)"
    df.loc[df.excluido.notna(), "rotulo"] = None
    df = df.sort_values("inicio")
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    cols = ["id", "ano", "conjunto", "cod_conjunto", "tipo_rede", "alimentador", "inicio", "fim",
            "consumidores", "elemento", "causa_aneel", "detalhe_aneel", "rotulo", "excluido"]
    df[cols].to_csv(SAIDA, index=False)
    uteis = df[df.rotulo.notna()]
    print(f"{total} interrupções da Light na Zona Sul; {len(uteis)} rotuladas para o treino → {SAIDA.relative_to(RAIZ)}")
    print(uteis.groupby(["ano", "rotulo"]).size().unstack(fill_value=0).to_string())
    print("\nExcluídas:\n" + df.excluido.str.split(":").str[0].value_counts().to_string())


if __name__ == "__main__":
    sys.exit(main())
