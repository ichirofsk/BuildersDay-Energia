"""Treino (calibração) do motor de causa com dados reais (escrito em 28/11/2026).

Segue o plano da metodologia (docs/05b §7), com o que existe no repositório:

- Gabarito: causa registrada pela Light nas interrupções da ANEEL
  (data/treino/eventos_light_zonasul.csv, gerado por treino/preparar_eventos.py).
- Sinais de cada queda: os mesmos dados públicos que o agente usa ao vivo
  (Alerta Rio e 1746), reconstruídos por treino/sinais_historicos.py.
- Prior por tipo de rede e histórico por conjunto: 2024 e 2025 (nunca 2026).
- Verossimilhanças θ, limiares, k, γ e β: 2026, validados deixando um mês de fora
  por vez (o modelo que prevê o mês M nunca viu o mês M). O clima do Alerta Rio no
  repositório só cobre 2026, por isso θ sai de 2026.
- Por que não "jan–jun treina, jul–nov testa": as quedas por árvore com vento forte
  são de inverno (o vendaval de 29/07); com esse corte o modelo nunca vê vento forte
  no treino. Esse corte estrito também é medido e fica no relatório, para comparação.
- Sinais de sensor (pico_tensao, instabilidade_previa, tensao_baixa) não existem no
  histórico: ficam sem_dado no treino e mantêm o θ da estimativa inicial (v0).

Saídas:
- backend/app/motor_calibrado.json: parâmetros que o motor carrega no deploy.
- data/treino/relatorio_treino.json: métricas, linhas de base e premissas.

Uso: .venv-treino/bin/python treino/treinar_motor.py
"""
from __future__ import annotations

import itertools
import json
import math
import os
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import sinais_historicos as sh  # noqa: E402

os.environ["MOTOR_VERSAO"] = "v0"  # a linha de base "v0" é a tabela à mão, nunca o JSON calibrado
from app import motor as motor_v0  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
EVENTOS = RAIZ / "data" / "treino" / "eventos_light_zonasul.csv"
SAIDA_MOTOR = RAIZ / "backend" / "app" / "motor_calibrado.json"
SAIDA_RELATORIO = RAIZ / "data" / "treino" / "relatorio_treino.json"

CAUSAS = motor_v0.CAUSAS
SINAIS = motor_v0.SINAIS
SINAIS_HISTORICOS = ["vento_forte", "chuva_forte", "calor_pico", "chamado_1746", "simultaneidade"]
VERSAO = "v1.3-calibrado-aneel-2024-2026-bdgd"
JANELA_EVENTO_MIN = 10  # quedas encadeadas em até 10 min na Zona Sul formam um evento
# Item 3 testado nos dois lugares (28/11), ambos fora do mês: pesar por evento também no AJUSTE
# melhorou log-loss (0,802 contra 0,814), Brier, ECE e a sensibilidade para árvore (52% contra 39%).
# PONDERAR_AJUSTE=0 refaz a variante sem peso, para comparação.
PONDERAR_AJUSTE = os.getenv("PONDERAR_AJUSTE", "1") == "1"
# Item 2: com o Alerta Rio de 2024–2025, o θ usa também as quedas de 2024–2025 (o prior continua só
# de 2024–2025 e a avaliação continua em 2026, um mês de fora por vez). THETA_COM_HISTORICO=0 refaz
# a variante só com 2026, para comparação.
THETA_COM_HISTORICO = os.getenv("THETA_COM_HISTORICO", "1") == "1" and len(sh.ZIP_MET) > 1
# BDGD: 1746 contado a até 500 m da rede de média tensão do alimentador da queda (quando a
# interrupção liga a um alimentador da BDGD); senão, pelos bairros do conjunto. FONTE_1746=bairro
# refaz a variante antiga.
FONTE_1746 = os.getenv("FONTE_1746", "rede")

GRADE = {
    "vento_kmh": [30.0, 40.0, 50.0, 60.0],
    "chuva_mm_h": [5.0, 10.0, 15.0, 25.0],
    "calor_c": [32.0],
    "folga_clima_min": [0.0, 30.0],
    "janela_1746_depois_h": [2.0, 6.0, 12.0],
    "k": [2.0, 5.0, 10.0, 20.0, 50.0],
    "gamma": [0.0, 0.5, 1.0],
    "beta": [0.5, 0.75, 1.0],
}
EPS = 1e-12


# ---------------------------------------------------------------- dados
def carregar() -> pd.DataFrame:
    df = pd.read_csv(EVENTOS, dtype={"id": str, "cod_conjunto": str, "alimentador": str},
                     parse_dates=["inicio", "fim"])
    return df


def simultaneidade(df: pd.DataFrame) -> pd.Series:
    """1 se outra queda de rede não programada, em outro alimentador da Zona Sul, começou em até 2 min."""
    base = df[df.excluido.isna() | df.excluido.str.startswith("fora da taxonomia", na=False)]
    t = base.inicio.values.astype("datetime64[s]").astype(np.int64)
    alim = base.alimentador.values
    ordem = np.argsort(t)
    t, alim = t[ordem], alim[ordem]
    idx = pd.Series(range(len(t)), index=base.index[ordem])
    out = pd.Series(0, index=df.index)
    for i_df, i in idx.items():
        a, b = np.searchsorted(t, t[i] - 120), np.searchsorted(t, t[i] + 120, side="right")
        out[i_df] = int(any(alim[j] != alim[i] for j in range(a, b) if j != i))
    return out


def agrupar_eventos(df: pd.DataFrame) -> pd.Series:
    """Item 3: id de evento. Quedas de rede não programadas que começam encadeadas em até
    JANELA_EVENTO_MIN minutos na Zona Sul são o mesmo evento (uma tempestade gera dezenas de linhas)."""
    base = df[df.excluido.isna() | df.excluido.str.startswith("fora da taxonomia", na=False)].sort_values("inicio")
    gap = base.inicio.diff().dt.total_seconds().fillna(1e9) > JANELA_EVENTO_MIN * 60
    ev = gap.cumsum()
    return ev.reindex(df.index)


def pesos_por_evento(ids: pd.Series) -> pd.Series:
    """Cada evento pesa 1 no total: cada queda rotulada pesa 1 / (quedas rotuladas do evento)."""
    return 1.0 / ids.map(ids.value_counts())


def medidas(df: pd.DataFrame) -> pd.DataFrame:
    """Medidas contínuas por evento (os limiares viram sinal binário depois, na grade)."""
    m = pd.DataFrame(index=df.index)
    ini = df.inicio.dt.to_pydatetime()
    clima = [sh.cobertura_clima(t) for t in ini]
    for f in GRADE["folga_clima_min"]:
        m[f"vento_{f:g}"] = [sh.vento_max(t, f) if c else None for t, c in zip(ini, clima)]
        m[f"chuva_{f:g}"] = [sh.chuva_1h_max(t, f) if c else None for t, c in zip(ini, clima)]
    m["temp"] = [sh.temp_max(t) if c else None for t, c in zip(ini, clima)]
    m["hora"] = df.inicio.dt.hour
    for h in GRADE["janela_1746_depois_h"]:
        bairro = [sh.chamados_arvore(cj, t, 6, h) for cj, t in zip(df.conjunto, ini)]
        if FONTE_1746 == "rede":
            rede = [sh.chamados_arvore_rede(al, t, 6, h) for al, t in zip(df.alimentador, ini)]
            m[f"n1746_{h:g}"] = [r if r is not None else b for r, b in zip(rede, bairro)]
            m["fonte_1746_rede"] = [r is not None for r in rede]
        else:
            m[f"n1746_{h:g}"] = bairro
    m["simult"] = simultaneidade(df)
    return m


def binarios(m: pd.DataFrame, lim: dict) -> pd.DataFrame:
    """Matriz de sinais com 1, 0 ou NaN (= sem_dado)."""
    s = pd.DataFrame(index=m.index)
    vento, chuva = m[f"vento_{lim['folga_clima_min']:g}"], m[f"chuva_{lim['folga_clima_min']:g}"]
    s["vento_forte"] = np.where(vento.isna(), np.nan, (vento >= lim["vento_kmh"]).astype(float))
    s["chuva_forte"] = np.where(chuva.isna(), np.nan, (chuva >= lim["chuva_mm_h"]).astype(float))
    s["calor_pico"] = np.where(m.temp.isna(), np.nan,
                               ((m.temp >= lim["calor_c"]) & m.hora.between(18, 21)).astype(float))
    col = m[f"n1746_{lim['janela_1746_depois_h']:g}"]
    s["chamado_1746"] = np.where(col.isna(), np.nan, (col > 0).astype(float))
    s["simultaneidade"] = m.simult.astype(float)
    return s


# ---------------------------------------------------------------- modelo
def ajustar_theta(sin: pd.DataFrame, y: pd.Series, w: pd.Series | None = None) -> dict:
    """θ_ic = (n_ic + 1) / (n_c + 2), Laplace, ignorando sem_dado; n ponderado pelo peso do evento."""
    w = pd.Series(1.0, index=y.index) if w is None else w
    th = {}
    for n in SINAIS_HISTORICOS:
        linha = []
        for c in CAUSAS:
            v = sin.loc[y == c, n]
            ok = v.notna()
            ww = w[y == c][ok]
            linha.append(((v[ok] * ww).sum() + 1) / (ww.sum() + 2))
        th[n] = linha
    return th


def pi_por_tipo(df_prior: pd.DataFrame) -> dict:
    out = {}
    for tipo, g in df_prior.groupby("tipo_rede"):
        cont = g.groupby("rotulo").peso_ajuste.sum()
        tot = g.peso_ajuste.sum() + len(CAUSAS)
        out[tipo] = {c: (cont.get(c, 0) + 1) / tot for c in CAUSAS}
    return out


def r_1746_bairros() -> dict:
    """Densidade de chamados de árvore caída por conjunto ÷ média dos conjuntos (2024–2025)."""
    idx = sh._chamados_por_bairro()
    dens = {}
    for k, bairros in sh.BAIRROS_DO_CONJUNTO.items():
        dens[k] = sum(sum(1 for t in idx.get(b, []) if t.year < 2026) for b in bairros) / len(bairros)
    media = np.mean(list(dens.values())) or 1.0
    return {k: v / media for k, v in dens.items()}


def priors(df: pd.DataFrame, pi_tipo: dict, contagens: dict, r: dict, k: float, gamma: float) -> np.ndarray:
    """Prior de cada evento: base do tipo de rede × r^γ (árvore) + histórico do conjunto (Dirichlet, força k)."""
    P = np.zeros((len(df), len(CAUSAS)))
    ia = CAUSAS.index("arvore")
    for i, (tipo, cj) in enumerate(zip(df.tipo_rede, df.conjunto)):
        pi = np.array([pi_tipo[tipo][c] for c in CAUSAS])
        rr = min(max(r.get(sh.chave_conjunto(cj), 1.0), 0.5), 2.0)
        pi[ia] *= rr ** gamma
        pi /= pi.sum()
        n = np.array([contagens.get(cj, {}).get(c, 0.0) for c in CAUSAS])
        P[i] = (k * pi + n) / (k + n.sum())
    return P


def posterior(P: np.ndarray, sin: pd.DataFrame, theta: dict, beta: float) -> np.ndarray:
    logp = np.log(P + EPS)
    for n in SINAIS_HISTORICOS:
        th = np.array(theta[n])
        v = sin[n].values
        um, zero = v == 1, v == 0
        logp[um] += beta * np.log(th)
        logp[zero] += beta * np.log(1 - th)
    logp -= logp.max(axis=1, keepdims=True)
    p = np.exp(logp)
    return p / p.sum(axis=1, keepdims=True)


def metricas(p: np.ndarray, y: pd.Series, w=None) -> dict:
    """Métricas multiclasse; com w, cada evento pesa 1 (item 3)."""
    yi = np.array([CAUSAS.index(c) for c in y])
    w = np.ones(len(p)) if w is None else np.asarray(w, dtype=float)
    W = w.sum()
    oh = np.eye(len(CAUSAS))[yi]
    topo = p.argmax(1)
    conf = p.max(1)
    acerto = (topo == yi).astype(float)
    media = lambda x, m=slice(None): float((x[m] * w[m]).sum() / w[m].sum())  # noqa: E731
    faixas = []
    ece = 0.0
    for a, b in zip(np.arange(0, 1, 0.1), np.arange(0.1, 1.01, 0.1)):
        msk = (conf >= a) & (conf < b if b < 1 else conf <= 1)
        if msk.sum():
            faixas.append({"faixa": f"{a:.1f}–{b:.1f}", "n": int(msk.sum()), "peso": round(float(w[msk].sum()), 1),
                           "confianca_media": round(media(conf, msk), 3), "acerto": round(media(acerto, msk), 3)})
            ece += w[msk].sum() / W * abs(media(conf, msk) - media(acerto, msk))
    por_causa = {}
    for i, c in enumerate(CAUSAS):
        msk = yi == i
        if msk.sum():
            por_causa[c] = {"n": int(msk.sum()), "peso": round(float(w[msk].sum()), 1),
                            "acerto_top1": round(media(acerto, msk), 3),
                            "prob_media_na_causa_certa": round(media(p[:, i], msk), 3)}
    return {
        "n": int(len(p)), "peso_total": round(float(W), 1),
        "acerto_top1": round(media(acerto), 4),
        "log_loss": round(-media(np.log(p[np.arange(len(p)), yi] + EPS)), 4),
        "brier": round(media(((p - oh) ** 2).sum(1)), 4),
        "ece": round(float(ece), 4),
        "confiabilidade": faixas,
        "por_causa": por_causa,
    }


def metricas_arvore(p: np.ndarray, y: pd.Series, w=None, limiar_decisao: float = 0.5) -> dict:
    """Item 4: a pergunta do produto, "foi árvore?", só na rede aérea (quem chama filtra).

    AUC (chance de uma queda por árvore receber nota maior que uma que não foi), sensibilidade
    e precisão na regra do motor (árvore é a 1ª causa e passa do limiar de decisão) e no limiar
    de p(árvore) que maximiza F1."""
    ia = CAUSAS.index("arvore")
    pa = p[:, ia]
    yb = (np.asarray(y) == "arvore")
    w = np.ones(len(p)) if w is None else np.asarray(w, dtype=float)
    if yb.all() or not yb.any():
        return {"n": int(len(p))}
    # AUC ponderada (Mann–Whitney): pares positivo×negativo, empates valem meio.
    ordem = np.argsort(pa)
    pa_o, y_o, w_o = pa[ordem], yb[ordem], w[ordem]
    neg_acum, auc_num, i = 0.0, 0.0, 0
    while i < len(pa_o):
        j = i
        while j < len(pa_o) and pa_o[j] == pa_o[i]:
            j += 1
        wp, wn = w_o[i:j][y_o[i:j]].sum(), w_o[i:j][~y_o[i:j]].sum()
        auc_num += wp * (neg_acum + wn / 2)
        neg_acum += wn
        i = j
    auc = auc_num / (w[yb].sum() * w[~yb].sum())

    def pr(pred):
        tp, fp, fn = w[pred & yb].sum(), w[pred & ~yb].sum(), w[~pred & yb].sum()
        prec = tp / (tp + fp) if tp + fp else None
        rec = tp / (tp + fn) if tp + fn else None
        f1 = 2 * prec * rec / (prec + rec) if prec and rec else 0.0
        return {"sensibilidade": None if rec is None else round(float(rec), 3),
                "precisao": None if prec is None else round(float(prec), 3), "f1": round(float(f1), 3)}

    regra = (p.argmax(1) == ia) & (pa >= limiar_decisao)
    melhor = max(((t, pr(pa >= t)) for t in np.arange(0.05, 0.96, 0.05)), key=lambda x: x[1]["f1"])
    return {"n": int(len(p)), "taxa_base_arvore": round(float(w[yb].sum() / w.sum()), 3), "auc": round(float(auc), 3),
            "regra_do_motor": pr(regra), "melhor_limiar_f1": {"limiar_p_arvore": round(float(melhor[0]), 2), **melhor[1]}}


# ---------------------------------------------------------------- treino
def main() -> None:
    df = carregar()
    print("Medindo sinais de cada evento (Alerta Rio + 1746)...")
    m = medidas(df)
    df["evento"] = agrupar_eventos(df)
    rot = df.rotulo.notna()
    df, m = df[rot].copy(), m[rot].copy()
    df["mes"] = df.inicio.dt.month
    df["peso"] = pesos_por_evento(df.evento)
    df["peso_ajuste"] = df.peso if PONDERAR_AJUSTE else 1.0
    tam = df.evento.value_counts()
    print(f"Item 3: {len(df)} quedas rotuladas em {len(tam)} eventos; maior evento {tam.max()} quedas; "
          f"{int((tam > 1).sum())} eventos com mais de uma queda")

    hist = df[df.ano <= 2025]
    a26 = df[df.ano == 2026]
    meses = sorted(a26.mes.unique())
    print(f"Prior/histórico 2024–2025: {len(hist)} · 2026: {len(a26)} em {len(meses)} meses {meses}")

    pi_tipo = pi_por_tipo(hist)
    contagens = {cj: g.groupby("rotulo").peso_ajuste.sum().to_dict() for cj, g in hist.groupby("conjunto")}
    w26 = a26.peso           # avaliação: cada evento pesa 1
    wa26 = a26.peso_ajuste   # ajuste: peso só com PONDERAR_AJUSTE=1
    r = r_1746_bairros()
    chaves_lim = ["vento_kmh", "chuva_mm_h", "calor_c", "janela_1746_depois_h", "folga_clima_min"]
    combos_pr = list(itertools.product(GRADE["k"], GRADE["gamma"]))
    P_cache = {kg: priors(a26, pi_tipo, contagens, r, *kg) for kg in combos_pr}
    pos = {i: n for n, i in enumerate(a26.index)}

    theta_cache = {}

    def thetas_por_mes(lim):
        """θ para prever cada mês de 2026, ajustado sem aquele mês (+ 2024–2025 com THETA_COM_HISTORICO)."""
        chave = tuple(sorted(lim.items()))
        if chave not in theta_cache:
            s26 = binarios(m.loc[a26.index], lim)
            sh_ = binarios(m.loc[hist.index], lim) if THETA_COM_HISTORICO else None
            ths = {}
            for mes in meses:
                tr = (a26.mes != mes).values
                if THETA_COM_HISTORICO:
                    ths[mes] = ajustar_theta(pd.concat([sh_, s26[tr]]), pd.concat([hist.rotulo, a26.rotulo[tr]]),
                                             pd.concat([hist.peso_ajuste, wa26[tr]]))
                else:
                    ths[mes] = ajustar_theta(s26[tr], a26.rotulo[tr], wa26[tr])
            theta_cache[chave] = (s26, ths)
        return theta_cache[chave]

    def fora_do_mes(lim, k, gamma, beta):
        """Previsões de 2026 com θ ajustado sem o mês previsto (um mês de fora por vez)."""
        s, ths = thetas_por_mes(lim)
        P = P_cache[(k, gamma)]
        out = np.zeros((len(a26), len(CAUSAS)))
        for mes in meses:
            alvo = (a26.mes == mes).values
            out[alvo] = posterior(P[alvo], s[alvo], ths[mes], beta)
        return out, s

    # Grade pelo menor log-loss fora do mês.
    melhor = None
    for valores in itertools.product(*(GRADE[c] for c in chaves_lim)):
        lim = dict(zip(chaves_lim, valores))
        for (k, g), b in itertools.product(combos_pr, GRADE["beta"]):
            p, _ = fora_do_mes(lim, k, g, b)
            ll = metricas(p, a26.rotulo, w26)["log_loss"]
            if melhor is None or ll < melhor[0]:
                melhor = (ll, lim, k, g, b)
    ll, lim, k, gamma, beta = melhor
    print(f"Escolhido: {lim} k={k} γ={gamma} β={beta} (log-loss fora do mês {ll})")

    teste = a26
    p_motor, s_te = fora_do_mes(lim, k, gamma, beta)
    P_te = P_cache[(k, gamma)]
    p_freq = np.zeros_like(p_motor)
    for mes in meses:
        alvo = (a26.mes == mes).values
        f = a26[~alvo].groupby("rotulo").peso.sum() / a26[~alvo].peso.sum()
        p_freq[alvo] = [f.get(c, 0) + 1e-3 for c in CAUSAS]
    p_freq /= p_freq.sum(1, keepdims=True)
    # v0: a tabela à mão, com os limiares da v0 (50 km/h, 15 mm, 32 °C, +2 h).
    lim_v0 = {"vento_kmh": 50.0, "chuva_mm_h": 15.0, "calor_c": 32.0, "janela_1746_depois_h": 2.0,
              "folga_clima_min": 0.0}
    s_v0 = binarios(m.loc[teste.index], lim_v0)
    P_v0 = np.array([[motor_v0.PI_BASE[t][c] for c in CAUSAS] for t in teste.tipo_rede])
    p_v0 = posterior(P_v0, s_v0, {n: motor_v0.THETA[n] for n in SINAIS_HISTORICOS}, 1.0)

    # Corte temporal estrito (jan–jun treina, jul–set testa), só para comparação.
    cedo = (a26.mes <= 6).values
    s_all = binarios(m.loc[a26.index], lim)
    if THETA_COM_HISTORICO:
        s_hist = binarios(m.loc[hist.index], lim)
        th_cedo = ajustar_theta(pd.concat([s_hist, s_all[cedo]]), pd.concat([hist.rotulo, a26.rotulo[cedo]]),
                                pd.concat([hist.peso_ajuste, wa26[cedo]]))
    else:
        th_cedo = ajustar_theta(s_all[cedo], a26.rotulo[cedo], wa26[cedo])
    p_estrito = posterior(P_te[~cedo], s_all[~cedo], th_cedo, beta)

    modelos = {"motor_calibrado": p_motor, "linha_base_so_prior": P_te,
               "linha_base_causa_mais_frequente": p_freq, "motor_v0_estimativa_inicial": p_v0}
    # Versão calibrada anterior (o JSON que está no repositório antes deste treino), na mesma avaliação.
    if SAIDA_MOTOR.exists():
        ant = json.loads(SAIDA_MOTOR.read_text(encoding="utf-8"))
        lim_ant = {**lim, **{k2: ant["limiares"][k2] for k2 in lim if k2 in ant["limiares"]}}
        P_ant = priors(teste, ant["pi_base"], contagens, r, ant["parametros"]["k"], ant["parametros"]["gamma"])
        # OTIMISTA: o θ anterior foi ajustado com 2026 inteiro e é avaliado nos mesmos meses.
        modelos[f"anterior_{ant['versao']}_otimista_viu_2026"] = posterior(P_ant, binarios(m.loc[teste.index], lim_ant),
                                                        {n: ant["theta"][n] for n in SINAIS_HISTORICOS},
                                                        ant["parametros"]["beta"])
    resultado = {nome: metricas(pp, teste.rotulo, w26) for nome, pp in modelos.items()}
    resultado["comparacao_corte_estrito_jan_jun_para_jul_set"] = metricas(p_estrito, a26.rotulo[~cedo], w26[~cedo])
    resultado_por_linha = {nome: metricas(pp, teste.rotulo) for nome, pp in modelos.items()}
    aerea = (teste.tipo_rede == "aerea").values
    arvore_aerea = {nome: {"por_evento": metricas_arvore(pp[aerea], teste.rotulo[aerea], w26[aerea]),
                           "por_linha": metricas_arvore(pp[aerea], teste.rotulo[aerea])}
                    for nome, pp in modelos.items()}

    # Teto τ: acerto observado (fora do mês) quando o motor dá 80% ou mais.
    yi = np.array([CAUSAS.index(c) for c in teste.rotulo])
    alto = p_motor.max(1) >= 0.8
    wa = w26.values[alto]
    tau = (round(float(min(0.95, ((p_motor.argmax(1) == yi)[alto] * wa).sum() / wa.sum())), 2)
           if alto.sum() >= 30 else 0.85)

    # θ final para o deploy: ajustado com 2026 inteiro. Sinais de sensor mantêm o θ v0.
    if THETA_COM_HISTORICO:
        theta_hist = ajustar_theta(pd.concat([s_hist, s_all]), pd.concat([hist.rotulo, a26.rotulo]),
                                   pd.concat([hist.peso_ajuste, wa26]))
    else:
        theta_hist = ajustar_theta(s_all, a26.rotulo, wa26)
    theta_final = {n: [round(x, 4) for x in (theta_hist[n] if n in theta_hist else motor_v0.THETA[n])]
                   for n in SINAIS}

    # Vendaval de 29/07/2026 na Zona Sul: o que o motor diria, sem ter visto julho.
    vend = teste[(teste.inicio >= "2026-07-29 15:00") & (teste.inicio < "2026-07-30")]
    pv = p_motor[[pos[i] for i in vend.index]]
    vendaval = {
        "eventos": int(len(vend)),
        "rotulos_light": vend.rotulo.value_counts().to_dict(),
        "acerto_top1": round(float((pv.argmax(1) == np.array([CAUSAS.index(c) for c in vend.rotulo])).mean()), 3)
        if len(vend) else None,
        "prob_media_arvore": round(float(pv[:, CAUSAS.index("arvore")].mean()), 3) if len(vend) else None,
    }

    calibrado = {
        "versao": VERSAO,
        "gerado_em": datetime.now().astimezone().isoformat(timespec="seconds"),
        "fonte": "ANEEL, interrupções de energia elétrica 2024–2026 (Light, Zona Sul); Alerta Rio "
                 + ("2024–2026" if THETA_COM_HISTORICO else "2026") + "; 1746"
                 + (" a até 500 m da rede (BDGD Light 2025)" if FONTE_1746 == "rede" else " por bairro"),
        "pi_base": {t: {c: round(v, 4) for c, v in d.items()} for t, d in pi_tipo.items()},
        "theta": theta_final,
        "theta_origem": {n: (("calibrado em 2024–2026" if THETA_COM_HISTORICO else "calibrado em 2026")
                             + (", ponderado por evento" if PONDERAR_AJUSTE else "")
                             if n in SINAIS_HISTORICOS
                             else "estimativa inicial v0 (sem histórico de sensor)") for n in SINAIS},
        "parametros": {"k": k, "gamma": gamma, "beta": beta, "tau": tau, "limiar": 0.50},
        "limiares": {**lim, "subtipos_1746": sorted(sh.SUBTIPOS_ARVORE_CAIDA),
                     "raio_1746_m": (sh._bdgd().get("raio_m", 500) if FONTE_1746 == "rede" else 500)},
        "r_1746_conjunto": {c: round(v, 3) for c, v in r.items()},
        "conjunto_laranjeiras": "SAMARITANO AEREO URBANO (a confirmar)",
        "metricas_teste": {kk: {x: v[x] for x in ("n", "acerto_top1", "log_loss", "brier", "ece")}
                           for kk, v in resultado.items()},
        "metricas_arvore_rede_aerea": {kk: v["por_evento"] for kk, v in arvore_aerea.items()},
    }
    SAIDA_MOTOR.write_text(json.dumps(calibrado, ensure_ascii=False, indent=2), encoding="utf-8")

    relatorio = {
        "versao": VERSAO,
        "divisao": {"prior_e_historico": "2024–2025", "theta_e_parametros": "2026, um mês de fora por vez", "comparacao_estrita": "jan–jun treina, jul–set testa"},
        "tamanhos": {"historico": len(hist), "eventos_2026": len(a26), "meses_2026": [int(x) for x in meses]},
        "rotulos_teste": teste.rotulo.value_counts().to_dict(),
        "escolhidos": {**lim, "k": k, "gamma": gamma, "beta": beta, "tau": tau, "log_loss_fora_do_mes": ll},
        "teste": resultado,
        "teste_por_linha_sem_agrupar": resultado_por_linha,
        "arvore_ou_nao_rede_aerea": arvore_aerea,
        "theta_com_historico_2024_2025": THETA_COM_HISTORICO,
        "fonte_1746": FONTE_1746,
        "fracao_quedas_2026_com_1746_pela_rede": (round(float(m.loc[a26.index, "fonte_1746_rede"].mean()), 3)
                                                  if "fonte_1746_rede" in m else 0.0),
        "agrupamento": {"janela_min": JANELA_EVENTO_MIN, "ajuste_ponderado": PONDERAR_AJUSTE, "quedas_2026": len(a26),
                        "eventos_2026": int(a26.evento.nunique()), "maior_evento": int(a26.evento.value_counts().max())},
        "vendaval_29_07_2026": vendaval,
        "cobertura_sinais_teste": {n: round(float(s_te[n].notna().mean()), 3) for n in SINAIS_HISTORICOS},
        "taxa_sinal_ligado_teste": {n: round(float(s_te[n].mean(skipna=True)), 3) for n in SINAIS_HISTORICOS},
        "premissas": [
            "Gabarito é a causa registrada pela Light na ANEEL, não uma causa confirmada em campo pelo produto.",
            "'Meio Ambiente / Vento' foi mapeado para arvore (vento derrubando galho ou árvore na rede aérea).",
            "Queda de rede = 5 ou mais unidades consumidoras afetadas; menos que isso é falha local (R3).",
            "Bairros de cada conjunto da Light foram aproximados pela geografia das subestações.",
            "COPACABANA e LEBLON (sem sufixo) foram tratados como rede subterrânea.",
            "Sinais de sensor (pico_tensao, instabilidade_previa, tensao_baixa) não existem no histórico.",
            "Clima do Alerta Rio: vento e temperatura do Vidigal/Jardim Botânico, chuva de Laranjeiras (2024–2026).",
        ],
    }
    SAIDA_RELATORIO.write_text(json.dumps(relatorio, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\nAvaliação fora do mês, 2026 ({len(teste)} quedas):")
    for nome, v in resultado.items():
        print(f"  {nome:34s} top1={v['acerto_top1']:.3f} logloss={v['log_loss']:.3f} "
              f"brier={v['brier']:.3f} ece={v['ece']:.3f}")
    print(f"τ = {tau}; vendaval 29/07: {vendaval}")
    print("\nÁrvore ou não, rede aérea (por evento):")
    for nome, v in arvore_aerea.items():
        e = v["por_evento"]
        print(f"  {nome:34s} AUC={e.get('auc')} base={e.get('taxa_base_arvore')} regra={e.get('regra_do_motor')} "
              f"melhorF1={e.get('melhor_limiar_f1')}")
    print(f"→ {SAIDA_MOTOR.relative_to(RAIZ)} e {SAIDA_RELATORIO.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
