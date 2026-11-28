"""Motor de causa (docs/05-motor-de-causa.md, metodologia em docs/05b).

Três camadas: regras duras R1–R5 → Naive Bayes com prior por trecho → contagens
Dirichlet (cada causa confirmada soma w no trecho). O LLM NUNCA calcula a
probabilidade: ele monta os sinais e chama `calcular_probabilidades`.
Todos os números da tabela são [estimativa inicial], versão v0.
"""
import json
import math
import os
from pathlib import Path

VERSAO_TABELA = "v0-estimativa-inicial"
CAUSAS = ["arvore", "raio", "poste_caido", "desgaste", "sobrecarga", "agua_camara", "desconhecida"]
CATEGORIAS = CAUSAS + ["manutencao_programada"]
SINAIS = ["vento_forte", "chuva_forte", "pico_tensao", "simultaneidade",
          "calor_pico", "chamado_1746", "instabilidade_previa", "tensao_baixa"]

PARAMETROS = {"k": 10.0, "gamma": 0.5, "beta": 1.0, "tau": 0.85, "limiar": 0.50,
              "versao_tabela": VERSAO_TABELA}

# 05b §3 — prior base por tipo de rede (até a ANEEL ser processada).
PI_BASE = {
    "aerea":       {"arvore": .30, "raio": .10, "poste_caido": .10, "desgaste": .25,
                    "sobrecarga": .05, "agua_camara": .01, "desconhecida": .19},
    "subterranea": {"arvore": .02, "raio": .02, "poste_caido": .02, "desgaste": .25,
                    "sobrecarga": .30, "agua_camara": .20, "desconhecida": .19},
}

# 05b §4 — θ = P(sinal = 1 | causa), na ordem de CAUSAS.
THETA = {
    "vento_forte":          [.70, .40, .30, .10, .05, .15, .10],
    "chuva_forte":          [.40, .70, .15, .10, .05, .80, .10],
    "pico_tensao":          [.10, .70, .10, .20, .05, .10, .05],
    "simultaneidade":       [.50, .40, .30, .10, .30, .20, .10],
    "calor_pico":           [.10, .20, .10, .20, .70, .05, .10],
    "chamado_1746":         [.60, .15, .20, .10, .05, .10, .10],
    "instabilidade_previa": [.05, .05, .05, .70, .40, .10, .10],
    "tensao_baixa":         [.05, .05, .05, .30, .70, .05, .05],
}

# Cadastro dos trechos (SIMULADO). Laranjeiras tem rede aérea. r_1746 do trafo-lrj-07
# é o do cenário (dobro da média do bairro); os demais ficam na média (1,0).
# Conjunto ANEEL a confirmar (15078 SAMARITANO AEREO URBANO ou 15022 HUMAITA AEREO).
CONJUNTO_ANEEL = "15078 SAMARITANO AEREO URBANO (a confirmar)"
TRECHOS_CADASTRO = {t: {"tipo_rede": "aerea", "r_1746": 1.0} for t in
                    ["trafo-lrj-03", "trafo-lrj-04", "trafo-lrj-05", "trafo-lrj-06",
                     "trafo-lrj-07", "trafo-lrj-08", "trafo-lrj-09"]}
TRECHOS_CADASTRO["trafo-lrj-07"]["r_1746"] = 2.0
# Histórico simulado de confirmações (05 §caso de teste): 2 árvore + 1 desgaste no 07.
CONTAGENS_INICIAIS = {"trafo-lrj-07": {"arvore": 2.0, "desgaste": 1.0}}

# Limiares dos sinais de contexto (usados por contexto.py). v0 = estimativa inicial.
LIMIARES = {"vento_kmh": 50.0, "chuva_mm_h": 15.0, "calor_c": 32.0, "janela_1746_depois_h": 2.0,
            "subtipos_1746": None}  # None = qualquer chamado de árvore
CALIBRACAO = None  # metadados da versão calibrada, quando carregada

# Versão calibrada com dados reais (treino/treinar_motor.py → motor_calibrado.json).
# MOTOR_VERSAO=v0 força a estimativa inicial; o padrão é usar a calibrada se existir.
_ARQ_CALIBRADO = Path(__file__).with_name("motor_calibrado.json")
if os.getenv("MOTOR_VERSAO", "calibrado") != "v0" and _ARQ_CALIBRADO.exists():
    CALIBRACAO = json.loads(_ARQ_CALIBRADO.read_text(encoding="utf-8"))
    VERSAO_TABELA = CALIBRACAO["versao"]
    PI_BASE = {t: {c: d.get(c, 0.0) for c in CAUSAS} for t, d in CALIBRACAO["pi_base"].items()}
    THETA = {n: list(CALIBRACAO["theta"][n]) for n in SINAIS}
    PARAMETROS = {**CALIBRACAO["parametros"], "versao_tabela": VERSAO_TABELA}
    LIMIARES = {**LIMIARES, **CALIBRACAO["limiares"]}

PESO_CONFIRMACAO = {"concessionaria": 1.0, "foto_sindico": 1.0, "sindico": 0.5, "foto_morador": 0.5}

ESQUEMA = """
CREATE TABLE IF NOT EXISTS contagens (
  trecho_id TEXT NOT NULL, causa TEXT NOT NULL, n REAL NOT NULL,
  PRIMARY KEY (trecho_id, causa)
);
"""


def _sim(v) -> bool:
    return v in (True, 1, "sim", "true", "1")


class Motor:
    def __init__(self, con):
        self.con = con
        con.executescript(ESQUEMA)
        if not con.execute("SELECT 1 FROM contagens LIMIT 1").fetchone():
            self.semear()
        con.commit()

    def semear(self) -> None:
        self.con.execute("DELETE FROM contagens")
        for t, cs in CONTAGENS_INICIAIS.items():
            for c, n in cs.items():
                self.con.execute("INSERT INTO contagens VALUES (?,?,?)", (t, c, n))
        self.con.commit()

    # ---------- camada 3: aprendizado ----------
    def contagens(self, trecho_id: str) -> dict[str, float]:
        n = {c: 0.0 for c in CAUSAS}
        for r in self.con.execute("SELECT causa, n FROM contagens WHERE trecho_id=?", (trecho_id,)):
            if r["causa"] in n:
                n[r["causa"]] = r["n"]
        return n

    def registrar_confirmacao(self, trecho_id: str, causa: str, confirmado_por: str) -> float:
        """Soma w na contagem do trecho. manutencao_programada não entra (é regra R2)."""
        w = PESO_CONFIRMACAO.get(confirmado_por, 0.0)
        if causa not in CAUSAS or w == 0:
            return 0.0
        self.con.execute(
            "INSERT INTO contagens VALUES (?,?,?) ON CONFLICT(trecho_id, causa) DO UPDATE SET n = n + excluded.n",
            (trecho_id, causa, w))
        self.con.commit()
        return w

    # ---------- prior ----------
    def prior(self, trecho_id: str) -> dict:
        cad = TRECHOS_CADASTRO.get(trecho_id, {"tipo_rede": "aerea", "r_1746": 1.0})
        k, g = PARAMETROS["k"], PARAMETROS["gamma"]
        base = PI_BASE[cad["tipo_rede"]]
        r = min(max(cad["r_1746"], 0.5), 2.0)
        pi = dict(base)
        pi["arvore"] *= r ** g
        s = sum(pi.values())
        pi = {c: v / s for c, v in pi.items()}
        n = self.contagens(trecho_id)
        N = sum(n.values())
        final = {c: (k * pi[c] + n[c]) / (k + N) for c in CAUSAS}
        return {
            "conjunto_aneel": CONJUNTO_ANEEL, "tipo_rede": cad["tipo_rede"],
            "pi_base": base, "r_1746": cad["r_1746"],
            "pi_trecho": {c: round(v, 4) for c, v in pi.items()},
            "n_confirmadas": {c: v for c, v in n.items() if v},
            "prior_final": final,
        }

    # ---------- ferramenta do agente ----------
    def calcular_probabilidades(self, trecho_id: str, sinais: dict, contexto: dict) -> dict:
        regra = self._regra(contexto)
        priors = self.prior(trecho_id)
        par = dict(PARAMETROS)
        if regra:
            causa = "manutencao_programada" if regra == "R2" else None
            return {
                "regra_aplicada": regra, "descricao_regra": REGRAS[regra],
                "probabilidades": None, "causa_mais_provavel": causa,
                "confianca_reportada": None, "decisao": DECISAO_REGRA[regra],
                "motivos": [], "priors_usados": _arred(priors), "parametros": par,
            }

        prior = priors["prior_final"]
        beta = par["beta"]
        observados = {}
        for nome in SINAIS:
            s = (sinais or {}).get(nome) or {}
            v = s.get("valor", "sem_dado") if isinstance(s, dict) else s
            if v in (1, 0, "1", "0", True, False):
                observados[nome] = int(v)
        log_post = {}
        for i, c in enumerate(CAUSAS):
            ll = sum(math.log(THETA[n][i] if v == 1 else 1 - THETA[n][i]) for n, v in observados.items())
            log_post[c] = math.log(prior[c]) + beta * ll
        m = max(log_post.values())
        tot = sum(math.exp(v - m) for v in log_post.values())
        post = {c: math.exp(v - m) / tot for c, v in log_post.items()}
        ordem = sorted(CAUSAS, key=lambda c: -post[c])
        topo, seg = ordem[0], ordem[1]
        direta = _sim(contexto.get("confirmacao_direta"))
        conf = post[topo] if direta else min(post[topo], par["tau"])
        decisao = "acionar" if post[topo] >= par["limiar"] else "investigar"

        it, iseg = CAUSAS.index(topo), CAUSAS.index(seg)
        fatores = []
        for n, v in observados.items():
            a = THETA[n][it] if v == 1 else 1 - THETA[n][it]
            b = THETA[n][iseg] if v == 1 else 1 - THETA[n][iseg]
            s = sinais.get(n) if isinstance(sinais.get(n), dict) else {}
            fatores.append({"sinal": n, "valor": v, "medida": s.get("medida"), "fonte": s.get("fonte"),
                            "fator": round(a / b, 2)})
        motivos = sorted(fatores, key=lambda f: -f["fator"])[:3]
        return {
            "regra_aplicada": None,
            "probabilidades": [{"causa": c, "prob": round(post[c], 4)} for c in ordem],
            "causa_mais_provavel": topo,
            "posterior_topo": round(post[topo], 4),
            "confianca_reportada": round(conf, 4),
            "teto_aplicado": (not direta) and post[topo] > par["tau"],
            "decisao": decisao,
            "motivos": motivos,
            "sinais_sem_dado": [n for n in SINAIS if n not in observados],
            "priors_usados": _arred(priors),
            "parametros": par,
        }

    @staticmethod
    def _regra(ctx: dict) -> str | None:
        if _sim(ctx.get("sinal_perdido")):
            return "R1"
        if _sim(ctx.get("manutencao_programada")):
            return "R2"
        predios = int(ctx.get("predios_afetados") or 0)
        relatos = _sim(ctx.get("relatos_convergentes"))
        if predios == 1 and _sim(ctx.get("ponto_unico_no_trecho")) and not relatos:
            return "R4"
        if predios == 1 and int(ctx.get("trechos_afetados") or 1) <= 1 and not relatos:
            return "R3"
        if predios == 0 and not relatos:
            return "R5"
        return None


REGRAS = {
    "R1": "Sinal perdido: ponto sem heartbeat e sem last_gasp. Falha do sensor, não queda.",
    "R2": "Manutenção programada: queda dentro da janela da agenda da concessionária.",
    "R3": "Um prédio só: os outros pontos do trecho seguem energizados. Falha local.",
    "R4": "Ponto único: o prédio é o único ponto do trecho e não há relatos. Indeterminada.",
    "R5": "Relato isolado: só relatos, sem convergir nem bater com sensor ou clima.",
}
DECISAO_REGRA = {"R1": "avisar_condominio", "R2": "registrar", "R3": "avisar_condominio",
                 "R4": "investigar", "R5": "registrar"}


def _arred(p: dict) -> dict:
    return json.loads(json.dumps(p), parse_float=lambda x: round(float(x), 4))
