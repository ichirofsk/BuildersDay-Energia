"""Backtest do motor de causa com dados públicos reais (docs/08 §Backtest).

Roda o motor (app/motor.py) com os sinais que as próprias ferramentas do agente
(app/contexto.py) tiram dos brutos em /dataset, sem nada simulado:
- sem sinais de sensor (pico, simultaneidade, instabilidade, tensão baixa = sem_dado);
- sem o chamado 1746 simulado do cenário (só chamados reais);
- prior neutro de rede aérea (sem as contagens simuladas do trafo-lrj-07 e com r_1746 = 1).

Duas partes:
1. Caso do vendaval de 29/07/2026, com gabarito "arvore" (notícias: 346 árvores
   derrubadas, Agência Brasil). Compara o motor com dois baselines.
2. Varredura de controle: todo dia de 2026 com dado, às 17h, no ponto do trafo-lrj-07.
   Não há gabarito (não houve queda conhecida nesses dias); mede só quantas vezes o
   motor afirmaria "árvore" e acionaria. Serve para ver se ele só se compromete em dia
   de vento forte.

Uso (de dentro de backend/):  .venv/bin/python backtest.py [--md saida.md]
"""
import argparse
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timedelta

from app import contexto
from app.motor import CAUSAS, PI_BASE, Motor

PONTO = (-22.93845, -43.19225)  # trafo-lrj-07, Rua Pires de Almeida (app/simulador.py)
TRECHO_NEUTRO = "backtest-aereo"  # fora do cadastro: rede aérea, r_1746 = 1, sem contagens
TZ = contexto.INSTANTE.tzinfo
CTX_REDE = {"trechos_afetados": 2, "predios_afetados": 9, "relatos_convergentes": "sim"}

CASOS_FORA = [
    ("Copacabana e Leme, jan/2026 (subterrânea)",
     "sem gabarito no repo: a causa viria das interrupções da ANEEL, que não foram baixadas; "
     "sem horário exato do início; e o motor só tem cadastro de trechos aéreos de Laranjeiras"),
    ("Laranjeiras, out/2025 (quedas repetidas)",
     "sem dado de clima: os arquivos do Alerta Rio no repo cobrem só jan–nov/2026"),
]


def motor_neutro() -> Motor:
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    m = Motor(con)
    con.execute("DELETE FROM contagens")
    con.commit()
    return m


def sinais_reais(instante: datetime) -> dict:
    contexto.INSTANTE = instante
    return {
        "vento_forte": contexto.buscar_vento(),
        "chuva_forte": contexto.buscar_chuva(),
        "calor_pico": contexto.buscar_calor(),
        # trecho_ids vazio: o chamado simulado do cenário não entra
        "chamado_1746": contexto.buscar_chamados_1746(*PONTO, trecho_ids=[]),
    }


def caso_vendaval(m: Motor) -> dict:
    inst = datetime(2026, 7, 29, 17, 0, tzinfo=TZ)
    s = sinais_reais(inst)
    r = m.calcular_probabilidades(TRECHO_NEUTRO, s, CTX_REDE)
    prior = r["priors_usados"]["prior_final"]
    s_sensor = {**s, "simultaneidade": {"valor": 1, "medida": "2 trechos em 40 s (simulado)", "fonte": "cenário"}}
    rs = m.calcular_probabilidades(TRECHO_NEUTRO, s_sensor, CTX_REDE)
    return {"instante": inst, "sinais": s, "resultado": r, "com_sensor": rs, "gabarito": "arvore",
            "baseline_prior": max(prior, key=prior.get),
            "baseline_frequente": max(PI_BASE["aerea"], key=PI_BASE["aerea"].get)}


def varredura(m: Motor, hora: int = 17) -> dict:
    dia, fim = datetime(2026, 1, 1, hora, tzinfo=TZ), datetime(2026, 11, 27, hora, tzinfo=TZ)
    linhas = []
    while dia <= fim:
        s = sinais_reais(dia)
        r = m.calcular_probabilidades(TRECHO_NEUTRO, s, CTX_REDE)
        linhas.append({"dia": dia.date(), "sinais": {k: v["valor"] for k, v in s.items()},
                       "vento": s["vento_forte"]["medida"], "topo": r["causa_mais_provavel"],
                       "post": r["posterior_topo"], "decisao": r["decisao"]})
        dia += timedelta(days=1)
    return {"hora": hora, "linhas": linhas}


def _pct(x):
    return f"{100 * x:.1f}%".replace(".", ",")


def relatorio(v: dict, sw: dict) -> str:
    r, s = v["resultado"], v["sinais"]
    probs = {p["causa"]: p["prob"] for p in r["probabilidades"]}
    out = ["# Backtest do motor de causa (dados reais, sem simulação)", "",
           f"Gerado por `backend/backtest.py` em {datetime.now(TZ):%d/%m/%Y %H:%M}. "
           "Tabela do motor: v0, estimativa inicial (sem calibração).", "",
           "## 1. Vendaval de 29/07/2026, 17h, Laranjeiras (rede aérea)", "",
           "Gabarito: **árvore** (346 árvores derrubadas; Agência Brasil). É rótulo de notícia, "
           "não a causa declarada na ANEEL, que não foi baixada.", "",
           "| Sinal | Valor | Medida | Fonte |", "|---|---|---|---|"]
    for k, x in s.items():
        out.append(f"| {k} | {x['valor']} | {x['medida']} | {x['fonte']} |")
    out += ["| pico_tensao, simultaneidade, instabilidade_previa, tensao_baixa | sem_dado | "
            "dependem do sensor, que não existe no histórico | — |", "",
            "| Método | Causa mais provável | Acertou? |", "|---|---|---|",
            f"| Motor (prior neutro + sinais reais) | {r['causa_mais_provavel']} "
            f"({_pct(r['posterior_topo'])}; reportado {_pct(r['confianca_reportada'])}; "
            f"decisão `{r['decisao']}`) | {'sim' if r['causa_mais_provavel'] == v['gabarito'] else 'não'} |",
            f"| Baseline: só o prior | {v['baseline_prior']} "
            f"({_pct(r['priors_usados']['prior_final'][v['baseline_prior']])}) | "
            f"{'sim' if v['baseline_prior'] == v['gabarito'] else 'não'} |",
            f"| Baseline: causa mais frequente (rede aérea) | {v['baseline_frequente']} | "
            f"{'sim' if v['baseline_frequente'] == v['gabarito'] else 'não'} |", "",
            "Os três acertam o topo, então um caso só não separa o motor dos baselines. O motor sobe "
            f"árvore de {_pct(r['priors_usados']['prior_final']['arvore'])} (prior) para "
            f"{_pct(probs['arvore'])} com o vento medido"
            + (", e isso cruza o limiar de 50%." if r["decisao"] == "acionar" else
               ", mas **não cruza o limiar de 50%**: só com dados públicos, o motor manda investigar."),
            "",
            "Posterior completa: " + ", ".join(f"{c} {_pct(probs[c])}" for c in CAUSAS), ""]
    rs = v["com_sensor"]
    ps = {p["causa"]: p["prob"] for p in rs["probabilidades"]}
    out += ["**E com o sensor?** Repetindo o mesmo caso e acrescentando só a simultaneidade entre "
            "trechos (o sinal que o sensor âncora mede; aqui ele é **simulado**, porque não havia "
            f"sensor em 29/07), árvore vai a {_pct(ps['arvore'])} e a decisão vira `{rs['decisao']}`. "
            "O sensor é o que transforma a suspeita em prova suficiente para acionar.", ""]

    L = sw["linhas"]
    n = len(L)
    acion = [l for l in L if l["decisao"] == "acionar"]
    acion_arv = [l for l in acion if l["topo"] == "arvore"]
    vento = [l for l in L if l["sinais"]["vento_forte"] == 1]
    vento_sd = sum(1 for l in L if l["sinais"]["vento_forte"] == "sem_dado")
    a1746 = sum(1 for l in L if l["sinais"]["chamado_1746"] == 1)
    topos = Counter(l["topo"] for l in L)
    out += [f"## 2. Varredura de controle: {n} dias de 2026, às {sw['hora']}h, no ponto do trafo-lrj-07", "",
            "Pergunta: se caísse a luz nesse instante, o que o motor diria só com os dados públicos? "
            "Não há gabarito; isto mede quando o motor se compromete, não o acerto.", "",
            f"- Dias com vento forte (≥ 50 km/h no Vidigal nas 2 h antes): **{len(vento)}**; "
            f"sem dado de vento: {vento_sd}.",
            f"- Dias com chamado real de árvore no 1746 a até 500 m (6 h antes a 2 h depois): **{a1746}**.",
            f"- Dias em que o motor decidiria `acionar`: **{len(acion)}** de {n} "
            f"({len(acion_arv)} com árvore no topo).",
            f"- Causa no topo: " + ", ".join(f"{c} {q}" for c, q in topos.most_common()) + ".", "",
            "| Dia | Vento | Sinais (v, c, q, a) | Topo | Posterior | Decisão |", "|---|---|---|---|---|---|"]
    for l in acion or []:
        sg = l["sinais"]
        out.append(f"| {l['dia']:%d/%m} | {l['vento']} | {sg['vento_forte']}, {sg['chuva_forte']}, "
                   f"{sg['calor_pico']}, {sg['chamado_1746']} | {l['topo']} | {_pct(l['post'])} | {l['decisao']} |")
    if not acion:
        out.append("| — | — | — | — | — | nenhum dia acionaria |")
    out += ["", "## 3. O que não rodou e por quê", ""]
    out += [f"- **{c}:** {m}." for c, m in CASOS_FORA]
    out += ["", "## 4. Limites", "",
            "- Um caso com gabarito não é métrica de acerto. A métrica de verdade (top-1, Brier, "
            "log-loss, curva de confiabilidade, treino 2024–2025 e teste 2026) precisa das interrupções "
            "da ANEEL, que não foram baixadas. É o próximo passo.",
            "- O gabarito do vendaval vem de notícia, não da causa registrada caso a caso.",
            "- A tabela θ e o prior são estimativa inicial (`v0`), não calibrados.",
            "- Os sinais de sensor ficam sem dado no histórico, então o backtest testa só v, c, q e a.",
            "- O vento de referência é o do Vidigal; o anemômetro do Jardim Botânico estava sem dado em 29/07.", ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", help="grava o relatório em Markdown neste arquivo")
    a = ap.parse_args()
    m = motor_neutro()
    texto = relatorio(caso_vendaval(m), varredura(m))
    if a.md:
        with open(a.md, "w", encoding="utf-8") as f:
            f.write(texto)
    sys.stdout.write(texto)


if __name__ == "__main__":
    main()
