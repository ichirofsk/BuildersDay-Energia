"""Agente do caso (v1): o LLM orquestra ferramentas; o motor calcula a causa.

v1 (28/11): além do diagnóstico, conduz a missão do caso para o síndico (docs/06 e 13):
casos semelhantes, dossiê, pedido de ressarcimento, ação conjunta, registro de prova
e a entrega do "Seu caso" (entregar_caso). O prompt está em prompt_agente.md.

Roda AO VIVO a cada incidente de rede (regra do evento). Se o LLM falhar, publica
"agente indisponível, tente de novo" e não grava nada como se fosse ao vivo.
Falha local / indeterminada não gasta LLM: as regras duras do motor decidem.
"""
import asyncio
import json
import os
import traceback
from datetime import datetime
from pathlib import Path

import anthropic

from . import contexto
from .motor import CATEGORIAS, SINAIS
from .prova import casos_semelhantes
from .tempo_real import agora_iso

MODELO = os.getenv("LLM_MODELO", "claude-sonnet-5-5")
# Atualizações curtas (degrau da escada, energia voltou) usam um modelo mais barato.
MODELO_ATUALIZACAO = os.getenv("LLM_MODELO_ATUALIZACAO", "claude-haiku-5-5")
ESFORCO = os.getenv("LLM_ESFORCO", "low")
ESFORCO_ATUALIZACAO = os.getenv("LLM_ESFORCO_ATUALIZACAO", "medium")
# US$ por milhão de tokens (tabela da Anthropic, 28/11/2026), só para a ESTIMATIVA no log.
# Escrita de cache entra pelo preço de entrada (piso); o valor exato está no console da Anthropic.
PRECOS = {"claude-sonnet-5-5": {"entrada": 2.00, "saida": 10.00, "cache_leitura": 0.10},
          "claude-haiku-5-5": {"entrada": 0.10, "saida": 0.50, "cache_leitura": None}}
MAX_VOLTAS = 24
SISTEMA = (Path(__file__).parent / "prompt_agente.md").read_text(encoding="utf-8")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

_CONCL = {"conclusao": {"type": "string", "description": "Uma frase curta do que você conclui até aqui."}}


def _tool(nome, descricao, props=None, req=None):
    return {"name": nome, "description": descricao,
            "input_schema": {"type": "object", "properties": {**(props or {}), **_CONCL},
                             "required": req or []}}


_SINAL = {"type": "object", "properties": {
    "valor": {"description": "1, 0 ou \"sem_dado\""}, "medida": {"type": "string"},
    "fonte": {"type": "string"}, "horario": {"type": ["string", "null"]}}, "required": ["valor"]}

FERRAMENTAS = [
    _tool("consultar_manutencao_programada", "Agenda pública de desligamentos programados da concessionária para os trechos do incidente. Chame antes de tudo."),
    _tool("consultar_trecho", "Estado do incidente e sinais dos sensores âncora: pico_tensao, instabilidade_previa, tensao_baixa e simultaneidade (sensores simulados)."),
    _tool("consultar_tipo_rede", "Tipo de rede (aérea ou subterrânea) e conjunto ANEEL do trecho.",
          {"trecho_id": {"type": "string"}}, ["trecho_id"]),
    _tool("buscar_vento", "Vento máximo nas 2 h antes do corte (Alerta Rio, snapshot de 29/07/2026). Devolve o sinal vento_forte."),
    _tool("buscar_chuva", "Chuva na hora anterior ao corte (Alerta Rio, estação Laranjeiras, snapshot). Devolve o sinal chuva_forte."),
    _tool("buscar_calor", "Temperatura e horário de pico (Alerta Rio, snapshot). Devolve o sinal calor_pico."),
    _tool("buscar_chamados_1746", "Chamados de árvore do 1746 a até 500 m, de 6 h antes a 2 h depois do corte. Devolve o sinal chamado_1746."),
    _tool("consultar_predios", "Cadastro dos prédios afetados (simulado): moradores com equipamento médico (só contagem), cargas essenciais e autonomia da bateria."),
    _tool("consultar_relatos", "Relatos 'Estou sem luz' recebidos na área do incidente."),
    _tool("calcular_probabilidades",
          "Motor de causa: regras R1–R5, Naive Bayes e contagens Dirichlet do trecho. É a ÚNICA fonte de probabilidade e confiança.",
          {"trecho_id": {"type": "string"},
           "sinais": {"type": "object", "properties": {s: _SINAL for s in SINAIS}, "required": SINAIS},
           "contexto": {"type": "object", "properties": {
               "trechos_afetados": {"type": "integer"}, "predios_afetados": {"type": "integer"},
               "inicio": {"type": "string"}, "manutencao_programada": {"type": "boolean"},
               "ponto_unico_no_trecho": {"type": "boolean"}, "relatos_convergentes": {"type": "boolean"},
               "confirmacao_direta": {"type": "boolean"}, "modo": {"type": "string", "enum": ["ao_vivo", "cache"]}}}},
          ["trecho_id", "sinais", "contexto"]),
    _tool("notificar_condominio",
          "Uma mensagem por prédio afetado ao síndico ou à portaria (simulada): confirmação de um toque e o link 'Estou sem luz' para o grupo dos moradores. Nunca para cada morador.",
          {"mensagem": {"type": "string", "description": "Texto curto para o síndico. Sem previsão de volta."}}, ["mensagem"]),
    _tool("enviar_ocorrencia",
          "Envia a ocorrência à API (mock) da concessionária e, se a causa for árvore com decisão acionar, o pedido à Comlurb. Causa, confiança, abrangência e motor são preenchidos pelo backend a partir do motor.",
          {"evidencias": {"type": "array", "items": {"type": "string"},
                          "description": "3 a 5 frases curtas, cada uma com número e fonte vindos das ferramentas."},
           "acao_recomendada": {"type": "string", "description": "Até 3 linhas. Árvore: desobstrução e poda de afastamento, nunca remoção."},
           "tipo_pedido_comlurb": {"type": "string", "enum": ["desobstrucao_rede", "poda_afastamento", "poda_limpeza", "avaliacao_remocao"]},
           "explicacao": {"type": "string", "description": "1 ou 2 frases explicando as contas do motor, sem fórmulas."},
           "mensagem_relato": {"type": "string", "description": "Mensagem curta para quem relatar 'Estou sem luz' na área. Sem previsão de volta."}},
          ["evidencias", "acao_recomendada", "mensagem_relato"]),
    _tool("buscar_casos_semelhantes",
          "Decisões judiciais públicas e reais, coletadas à mão (dataset/jurisprudencia.csv), ordenadas pela afinidade com a causa. Não é aconselhamento jurídico.",
          {"categoria": {"type": "string", "enum": CATEGORIAS}}, ["categoria"]),
    _tool("montar_dossie",
          "Monta o dossiê do prejuízo de cada prédio afetado: o medido pelos sensores, a causa com fontes, o protocolo e a linha do tempo com hash. Danos só do síndico. Exige a ocorrência enviada.",
          {"predio_ids": {"type": "array", "items": {"type": "string"}, "description": "Vazio = todos os prédios do incidente."}}),
    _tool("preparar_pedido_ressarcimento",
          "Prepara o pedido do degrau da escada (o síndico revisa e envia): texto, prazos com a fonte e o que falta de prova.",
          {"degrau": {"type": "string", "enum": ["ressarcimento", "ouvidoria", "aneel_procon", "advogado_parceiro"]}}, ["degrau"]),
    _tool("propor_acao_conjunta",
          "Agrupa os prédios da mesma queda e abre a proposta de ação conjunta (reforço opcional, depois do pedido do prédio)."),
    _tool("registrar_prova",
          "Grava um registro só de acréscimo no registro independente, encadeado por hash.",
          {"tipo": {"type": "string", "enum": ["diagnostico", "acionamento", "dossie", "adesao", "pedido", "atualizacao", "escalonamento", "confirmacao", "correcao"]},
           "conteudo": {"type": "object", "description": "O que está sendo registrado, só com dados vindos das ferramentas."},
           "anterior": {"type": "string", "description": "registro_id corrigido, se for correção."}}, ["tipo", "conteudo"]),
    _tool("preparar_escalonamento",
          "Prepara a reclamação à ouvidoria da distribuidora ou à ANEEL e ao Procon, com o dossiê. Não envia: o síndico envia.",
          {"orgao": {"type": "string", "enum": ["ouvidoria", "aneel_procon"]},
           "motivo": {"type": "string", "enum": ["sem_resposta", "negado", "fechada_sem_volta", "outro"]}}, ["orgao", "motivo"]),
    _tool("pedir_confirmacao_causa",
          "Depois da volta da energia, pergunta ao síndico a causa real (simulado no MVP). A resposta chega pela tela e soma no aprendizado do trecho.",
          {"pergunta": {"type": "string", "description": "Uma pergunta curta, sem jargão."},
           "pedir_foto": {"type": "boolean"}}, ["pergunta"]),
    _tool("atualizar_caso",
          "Fecha uma ATUALIZAÇÃO do caso já entregue: novo degrau, próximo passo, o que falta e, se preparou um pedido, o texto final dele. Chame uma vez, no fim da atualização.",
          {"degrau_atual": {"type": "string", "enum": ["aviso", "ressarcimento", "ouvidoria", "aneel_procon", "advogado_parceiro", "nenhum"]},
           "proximo_passo": {"type": "string"},
           "falta_de_prova": {"type": "array", "items": {"type": "string"}},
           "resumo_atualizacao": {"type": "string", "description": "1 ou 2 frases para o síndico sobre o que mudou."},
           "pedido": {"type": "object", "properties": {
               "degrau": {"type": "string", "enum": ["ressarcimento", "ouvidoria", "aneel_procon", "advogado_parceiro"]},
               "texto": {"type": "string", "description": "O texto final do pedido, pronto para o síndico revisar e enviar. Só dados das ferramentas."}},
               "required": ["degrau", "texto"]}},
          ["degrau_atual", "proximo_passo", "resumo_atualizacao"]),
    _tool("entregar_caso",
          "Entrega final para o síndico ('Seu caso'). Chame uma única vez, no fim. O backend calcula o nível da força da prova pela contagem das provas.",
          {"caso": {"type": "object", "properties": {
              "tem_caso": {"type": "boolean"},
              "motivo": {"type": "string", "description": "Uma frase: 'falha na rede da rua' ou por que não há caso."},
              "degrau_atual": {"type": "string", "enum": ["aviso", "ressarcimento", "ouvidoria", "aneel_procon", "advogado_parceiro", "nenhum"]},
              "proximo_passo": {"type": "string"}}, "required": ["tem_caso", "motivo", "degrau_atual", "proximo_passo"]},
           "fortalece_o_caso": {"type": "array", "items": {"type": "object", "properties": {
               "prova": {"type": "string", "enum": ["rede_da_rua", "quedas_repetidas", "vento_abaixo_de_temporal", "poda_pedida_1746"]},
               "tem": {"type": "boolean"}, "evidencia": {"type": "string"}, "fonte": {"type": "string"},
               "horario": {"type": ["string", "null"]}, "derruba": {"type": "string"}},
               "required": ["prova", "tem", "evidencia", "fonte", "derruba"]},
               "description": "As 4 provas, cada uma uma vez."},
           "casos_escolhidos": {"type": "array", "items": {"type": "object", "properties": {
               "id": {"type": "string"}, "em_comum": {"type": "string"}}, "required": ["id", "em_comum"]},
               "description": "Até 3 favoráveis e, se houver, 1 desfavorável: todos os casos citados no relatório entram aqui, só ids devolvidos por buscar_casos_semelhantes."},
           "falta_de_prova": {"type": "array", "items": {"type": "string"}},
           "relatorio_texto": {"type": "string", "description": "Para o síndico: o que aconteceu, por que isso fortalece o caso, casos parecidos, o que falta, próximo passo. Sem porcentagem."},
           "pendencias": {"type": "array", "items": {"type": "string"}}},
          ["caso", "fortalece_o_caso", "casos_escolhidos", "relatorio_texto"]),
]
PROVAS = ["rede_da_rua", "quedas_repetidas", "vento_abaixo_de_temporal", "poda_pedida_1746"]
# Cache de prompt: o system prompt e as ferramentas são reenviados a cada volta; com o
# cache, as repetições custam uma fração. O último bloco da conversa também é marcado.
FERRAMENTAS[-1] = {**FERRAMENTAS[-1], "cache_control": {"type": "ephemeral"}}
SISTEMA_BLOCOS = [{"type": "text", "text": SISTEMA, "cache_control": {"type": "ephemeral"}}]

# Atualizações: execuções curtas, só com as ferramentas daquele fato novo.
GATILHOS = {
    "degrau": {"preparar_pedido_ressarcimento", "preparar_escalonamento", "montar_dossie", "registrar_prova",
               "atualizar_caso"},
    "energia_voltou": {"pedir_confirmacao_causa", "registrar_prova", "atualizar_caso"},
}
MAX_VOLTAS_ATUALIZACAO = 6

TITULOS = {
    "consultar_manutencao_programada": "Conferindo a agenda de manutenção",
    "consultar_trecho": "Lendo os sensores âncora",
    "consultar_tipo_rede": "Tipo de rede do trecho",
    "buscar_vento": "Vento no Alerta Rio",
    "buscar_chuva": "Chuva no Alerta Rio",
    "buscar_calor": "Calor e horário de pico",
    "buscar_chamados_1746": "Chamados de árvore no 1746",
    "consultar_predios": "Prédios afetados e gravidade",
    "consultar_relatos": "Relatos dos moradores",
    "calcular_probabilidades": "Motor de causa",
    "enviar_ocorrencia": "Acionando a concessionária",
    "notificar_condominio": "Mensagem aos síndicos",
    "buscar_casos_semelhantes": "Casos semelhantes",
    "montar_dossie": "Dossiê do prejuízo",
    "preparar_pedido_ressarcimento": "Pedido de ressarcimento",
    "propor_acao_conjunta": "Ação conjunta",
    "registrar_prova": "Registro independente",
    "entregar_caso": "Seu caso pronto",
    "preparar_escalonamento": "Reclamação preparada",
    "pedir_confirmacao_causa": "Pergunta ao síndico",
    "atualizar_caso": "Seu caso atualizado",
}


def _resumo(nome: str, r: dict) -> tuple[str, str | None]:
    if "medida" in r and "sinal" in r:
        return f"{r['sinal']} = {r['valor']} ({r['medida']})", r.get("fonte")
    if nome == "calcular_probabilidades":
        if r.get("regra_aplicada"):
            return f"Regra {r['regra_aplicada']}: {r.get('descricao_regra')}", "motor de causa"
        return (f"{r['causa_mais_provavel']} {r['posterior_topo']:.1%} · confiança reportada "
                f"{r['confianca_reportada']:.0%} · {r['decisao']}"), "motor de causa"
    if nome == "consultar_manutencao_programada":
        return ("Manutenção programada no trecho" if r["manutencao_programada"] else
                f"Sem manutenção programada nos trechos ({len(r['avisos_no_bairro'])} aviso(s) no bairro)"), r["fonte"]
    if nome == "consultar_trecho":
        s = r["sinais_sensores"]
        return (f"{r['pontos_afetados']} pontos, {r['predios_afetados']} prédios, {len(r['trecho_ids'])} trecho(s); "
                + ", ".join(f"{k}={v['valor']}" for k, v in s.items())), "sensores âncora (simulados)"
    if nome == "consultar_predios":
        return (f"{r['total_equipamento_medico']} morador(es) com equipamento médico; autonomia mínima "
                f"{r['autonomia_minima_min']} min"), r["fonte"]
    if nome == "consultar_relatos":
        return f"{r['total']} relato(s) na área", "página Estou sem luz"
    if nome == "consultar_tipo_rede":
        return f"Rede {r['tipo_rede']} · {r['conjunto_aneel']}", r["fonte"]
    if nome == "enviar_ocorrencia":
        return f"POST /ocorrencias → 201 · protocolo {r.get('protocolo')}", "API mock da concessionária (simulação)"
    if nome == "notificar_condominio":
        return f"{r['mensagens']} mensagem(ns), uma por prédio (simulado)", "WhatsApp (simulação)"
    if nome == "buscar_casos_semelhantes":
        return f"{len(r['casos'])} decisão(ões) públicas na amostra · {r['rotulo']}", "jurisprudencia.csv (coletada à mão)"
    if nome == "montar_dossie":
        return f"{len(r['dossies'])} dossiê(s) · danos informados em {sum(d['danos_preenchidos'] for d in r['dossies'])}", "registro independente"
    if nome == "preparar_pedido_ressarcimento":
        return f"Degrau {r['degrau']} · falta: {len(r['falta_de_prova'])} item(ns)", r.get("fonte_prazos")
    if nome == "propor_acao_conjunta":
        return f"{len(r['predios'])} prédios na mesma queda · {r['aderiram']} na ação", "ação conjunta (simulação)"
    if nome == "registrar_prova":
        return f"{r['registro_id']} · hash {r['hash']}", "registro independente"
    if nome == "entregar_caso":
        return f"Força da prova: {r['forca_da_prova']['nivel']} · degrau {r['caso']['degrau_atual']}", None
    if nome == "preparar_escalonamento":
        return f"{r['degrau']} · falta: {len(r['falta_de_prova'])} item(ns)", r.get("fonte_prazos")
    if nome == "pedir_confirmacao_causa":
        return f"Pergunta enviada a {r['mensagens']} síndico(s) (simulado)", "WhatsApp (simulação)"
    if nome == "atualizar_caso":
        return f"Degrau {r['caso']['degrau_atual']} · {r['historico'][-1]['resumo']}", None
    return json.dumps(r, ensure_ascii=False)[:160], None


def _corta_tag(t):
    """Corta marcação de ferramenta que o modelo às vezes escreve dentro de um texto ('</x>', '<parameter')."""
    if not isinstance(t, str):
        return t
    i = min([k for k in (t.find("</"), t.find("<parameter")) if k >= 0], default=-1)
    return t[:i].rstrip() if i >= 0 else t


def limpar_vazamento(args: dict) -> dict:
    """Se um campo de texto trouxe a marcação de outro parâmetro, recupera o parâmetro e limpa o texto."""
    out = dict(args)
    for campo, v in args.items():
        if isinstance(v, str) and "<parameter" in v and "falta_de_prova" in v and not args.get("falta_de_prova"):
            ini = v.find("[", v.find("falta_de_prova"))
            fim = v.find("]", ini)
            if ini >= 0 and fim > ini:
                try:
                    out["falta_de_prova"] = json.loads(v[ini:fim + 1])
                except ValueError:
                    pass
        out[campo] = _corta_tag(v)
    if isinstance(out.get("pedido"), dict):
        out["pedido"] = {k: _corta_tag(x) for k, x in out["pedido"].items()}
    return out


def somar_uso(uso: dict, u) -> None:
    uso["chamadas"] += 1
    if u is None:
        return
    uso["entrada"] += getattr(u, "input_tokens", 0) or 0
    uso["saida"] += getattr(u, "output_tokens", 0) or 0
    uso["cache_leitura"] += getattr(u, "cache_read_input_tokens", 0) or 0
    uso["cache_escrita"] += getattr(u, "cache_creation_input_tokens", 0) or 0


def estimar_usd(uso: dict) -> float | None:
    p = PRECOS.get(uso["modelo"])
    if not p:
        return None
    leitura = p["cache_leitura"] if p["cache_leitura"] is not None else p["entrada"]
    v = ((uso["entrada"] + uso["cache_escrita"]) * p["entrada"] + uso["cache_leitura"] * leitura
         + uso["saida"] * p["saida"]) / 1e6
    return round(v, 4)


class Agente:
    def __init__(self, con, motor, agrupador, repo, publicar):
        self.con, self.motor, self.agrupador, self.repo, self.publicar = con, motor, agrupador, repo, publicar
        self.prova = None  # ligado em main.py depois de criar Prova
        self.uso: list[dict] = []  # tokens de cada execução (GET /agente/uso)
        self._cliente = None
        self.em_execucao: set[str] = set()

    @property
    def cliente(self):
        if self._cliente is None:
            self._cliente = anthropic.AsyncAnthropic()
        return self._cliente

    # ---------- sinais dos sensores ----------
    def sinais_sensores(self, inc: dict) -> dict:
        ini = inc["inicio"]
        trechos = inc["trecho_ids"]
        marc = ",".join("?" * len(trechos))
        t0 = datetime.fromisoformat(ini)

        def leituras(minutos):
            desde = (t0.timestamp() - minutos * 60)
            rs = self.con.execute(
                f"SELECT tensao_v, timestamp FROM eventos WHERE tipo='heartbeat' AND trecho_id IN ({marc})", trechos)
            return [r["tensao_v"] for r in rs if desde <= datetime.fromisoformat(r["timestamp"]).timestamp() <= t0.timestamp()]

        l5, l15, l60 = leituras(5), leituras(15), leituras(60)
        fora = [v for v in l60 if v < 117 or v > 133]
        quedas = self.con.execute(
            f"SELECT trecho_id, MIN(timestamp) t FROM eventos WHERE tipo='last_gasp' AND trecho_id IN ({marc}) "
            "GROUP BY trecho_id", trechos).fetchall()
        ts = sorted(datetime.fromisoformat(q["t"]) for q in quedas)
        simult = len(ts) >= 2 and (ts[-1] - ts[0]).total_seconds() <= 120
        janela = f"{int((ts[-1] - ts[0]).total_seconds())} s" if len(ts) >= 2 else "1 trecho"
        fonte = "sensores âncora (simulados)"

        def s(v, medida):
            return {"valor": v, "medida": medida, "fonte": fonte, "horario": ini}
        return {
            "pico_tensao": s(int(any(v > 133 for v in l5)), f"máx {max(l5):.0f} V nos 5 min antes" if l5 else "sem leitura") if l5 else s("sem_dado", "sem leitura nos 5 min antes"),
            "instabilidade_previa": s(int(len(fora) >= 3), f"{len(fora)} leituras fora de 117–133 V na hora anterior") if l60 else s("sem_dado", "sem leitura na hora anterior"),
            "tensao_baixa": s(int(any(v < 117 for v in l15)), f"mín {min(l15):.0f} V nos 15 min antes") if l15 else s("sem_dado", "sem leitura nos 15 min antes"),
            "simultaneidade": {"valor": int(simult), "medida": f"{len(ts)} trechos com last_gasp em {janela}",
                               "fonte": "agrupador", "horario": ini},
        }

    def _centro(self, inc):
        pol = inc["poligono"]
        return sum(p[0] for p in pol) / len(pol), sum(p[1] for p in pol) / len(pol)

    # ---------- execução das ferramentas ----------
    async def executar(self, nome: str, args: dict, inc: dict, estado: dict) -> dict:
        permitidas = estado.get("permitidas")
        if permitidas is not None and nome not in permitidas:
            return {"erro": f"Nesta atualização use só: {', '.join(sorted(permitidas))}."}
        if nome == "consultar_manutencao_programada":
            return contexto.consultar_manutencao_programada(inc["trecho_ids"])
        if nome == "consultar_trecho":
            return {"incidente_id": inc["incidente_id"], "trecho_ids": inc["trecho_ids"], "inicio": inc["inicio"],
                    "pontos_afetados": inc["pontos_afetados"], "predios_afetados": inc["predios_afetados"],
                    "tipo_falha_agrupador": inc["tipo_falha"], "sinais_sensores": self.sinais_sensores(inc)}
        if nome == "consultar_tipo_rede":
            return contexto.consultar_tipo_rede(args.get("trecho_id") or inc["trecho_ids"][0])
        if nome == "buscar_vento":
            return contexto.buscar_vento()
        if nome == "buscar_chuva":
            return contexto.buscar_chuva()
        if nome == "buscar_calor":
            return contexto.buscar_calor()
        if nome == "buscar_chamados_1746":
            lat, lon = self._centro(inc)
            return contexto.buscar_chamados_1746(lat, lon, inc["trecho_ids"])
        if nome == "consultar_predios":
            r = contexto.consultar_predios(inc["predio_ids"])
            estado["predios"] = r
            return r
        if nome == "consultar_relatos":
            rs = [r for r in self.repo.relatos() if r.get("incidente_id") == inc["incidente_id"]]
            return {"total": len(rs), "relatos": rs[:20]}
        if nome == "calcular_probabilidades":
            trecho = args.get("trecho_id") or inc["trecho_ids"][0]
            ctx = {"trechos_afetados": len(inc["trecho_ids"]), "predios_afetados": inc["predios_afetados"],
                   "inicio": inc["inicio"], **(args.get("contexto") or {})}
            ctx["trechos_afetados"], ctx["predios_afetados"] = len(inc["trecho_ids"]), inc["predios_afetados"]
            r = self.motor.calcular_probabilidades(trecho, args.get("sinais") or {}, ctx)
            estado["motor"] = r
            estado["trecho_motor"] = trecho
            return r
        if nome == "enviar_ocorrencia":
            if "motor" not in estado:
                return {"erro": "Chame calcular_probabilidades antes de enviar a ocorrência."}
            if "ocorrencia" in estado:
                return {"erro": "Ocorrência já enviada.", "protocolo": estado["ocorrencia"]["protocolo"]}
            oc = await self.enviar_ocorrencia(inc, estado, args)
            return {"protocolo": oc["protocolo"], "ocorrencia_id": oc["ocorrencia_id"], "acionamentos": oc["acionamentos"]}
        if nome == "notificar_condominio":
            return {"mensagens": len(inc["predio_ids"]), "destinatarios": "síndico ou portaria de cada prédio",
                    "link": "/semluz", "simulado": True, "texto": args.get("mensagem", "")}
        if nome == "buscar_casos_semelhantes":
            r = casos_semelhantes(args.get("categoria"))
            campos = ("id", "tribunal", "data", "processo", "resumo", "tipo_dano", "resultado", "favoravel_consumidor",
                      "valor", "condominio", "link", "exemplo")
            completos = [{k: c.get(k) for k in campos} for c in r["casos"]]
            estado["casos"] = {c["id"]: c for c in completos if c.get("id")}
            # Para o LLM, só os 8 mais afins e sem campos longos (economia de tokens).
            curtos = [{"id": c["id"], "tribunal": c["tribunal"], "data": c["data"],
                       "resumo": (c["resumo"] or "")[:200], "tipo_dano": c["tipo_dano"],
                       "favoravel_consumidor": c["favoravel_consumidor"], "condominio": c["condominio"],
                       "exemplo": c["exemplo"]} for c in completos[:8]
                      + [c for c in completos[8:] if c.get("favoravel_consumidor") == "nao"]]
            return {"rotulo": r["rotulo"], "aviso": r["aviso"], "casos": curtos}
        if nome == "propor_acao_conjunta":
            return self.prova.acao_conjunta(inc["incidente_id"])
        if nome == "registrar_prova":
            return self.prova.registrar(inc["incidente_id"], args.get("tipo", "atualizacao"),
                                        args.get("conteudo") or {}, args.get("anterior"))
        if nome in ("montar_dossie", "preparar_pedido_ressarcimento"):
            if "ocorrencia" not in estado:
                return {"erro": "Envie a ocorrência antes: o protocolo é a primeira prova do dossiê."}
            oc_id = estado["ocorrencia"]["ocorrencia_id"]
            predios = [p for p in (args.get("predio_ids") or []) if p in inc["predio_ids"]] or inc["predio_ids"]
            if nome == "preparar_pedido_ressarcimento":
                r = self.prova.preparar_pedido(oc_id, args.get("degrau", "ressarcimento"), predios)
                if "erro" not in r:
                    estado["ultimo_pedido"] = r
                return r
            dossies = []
            for p in predios:
                d = self.prova.dossie(oc_id, p)
                dossies.append({"predio_id": p, "dossie_id": f"dos-{oc_id}-{p}", "nome_simulado": d["nome_simulado"],
                                "danos_preenchidos": bool(d["danos"]), "hash_registro": d["hash_registro"],
                                "eventos_na_linha_do_tempo": len(d["linha_do_tempo"])})
            primeiro = self.prova.dossie(oc_id, predios[0])
            return {"ocorrencia_id": oc_id, "dossies": dossies, "medido": primeiro["medido"],
                    "selo": primeiro["selo"], "url": f"/dossies/{oc_id}?predio_id=<predio_id>", "simulacao": True}
        if nome == "entregar_caso":
            return await self.entregar_caso(inc, estado, args)
        if nome == "preparar_escalonamento":
            if "ocorrencia" not in estado:
                return {"erro": "Sem ocorrência enviada."}
            r = self.prova.preparar_pedido(estado["ocorrencia"]["ocorrencia_id"], args.get("orgao", "ouvidoria"),
                                           inc["predio_ids"])
            if "erro" not in r:
                r["motivo"] = args.get("motivo")
                estado["ultimo_pedido"] = r
            return r
        if nome == "pedir_confirmacao_causa":
            estado["pergunta"] = {"pergunta": args.get("pergunta", ""), "pedir_foto": bool(args.get("pedir_foto")),
                                  "enviada_em": agora_iso()}
            return {"mensagens": len(inc["predio_ids"]), "simulado": True, **estado["pergunta"]}
        if nome == "atualizar_caso":
            return await self.atualizar_caso(inc, estado, args)
        return {"erro": f"ferramenta desconhecida: {nome}"}

    async def atualizar_caso(self, inc: dict, estado: dict, args: dict) -> dict:
        args = limpar_vazamento(args)
        oc = estado.get("ocorrencia")
        if not oc or not (oc.get("caso") or estado.get("caso")):
            return {"erro": "Não há caso entregue para atualizar."}
        caso = dict(estado.get("caso") or oc["caso"])
        caso["caso"] = {**caso["caso"], "degrau_atual": args.get("degrau_atual", caso["caso"]["degrau_atual"]),
                        "proximo_passo": args.get("proximo_passo", caso["caso"]["proximo_passo"])}
        if args.get("falta_de_prova") is not None:
            caso["falta_de_prova"] = args["falta_de_prova"]
        pedidos = dict(caso.get("pedidos") or {})
        p = args.get("pedido")
        if p and p.get("texto"):
            base = estado.get("ultimo_pedido") or {}
            pedidos[p["degrau"]] = {"texto": p["texto"], "prazos": base.get("prazos", []),
                                    "fonte_prazos": base.get("fonte_prazos"), "falta_de_prova": base.get("falta_de_prova", []),
                                    "quem_envia": "síndico", "preparado_em": agora_iso(),
                                    "aviso": "Preparado pelo agente; o síndico revisa e envia. Não é aconselhamento jurídico."}
        caso["pedidos"] = pedidos
        if estado.get("pergunta"):
            caso["pergunta_ao_sindico"] = estado["pergunta"]
        caso["historico"] = [*(caso.get("historico") or []),
                             {"em": agora_iso(), "gatilho": estado.get("gatilho"), "resumo": args.get("resumo_atualizacao", "")}]
        estado["caso"] = caso
        estado["atualizado"] = True
        self.repo.atualizar_ocorrencia(oc["ocorrencia_id"], {"caso": caso})
        await self.publicar("caso_atualizado", ocorrencia_id=oc["ocorrencia_id"], **caso)
        return caso

    async def entregar_caso(self, inc: dict, estado: dict, args: dict) -> dict:
        if "caso" in estado:
            return {"erro": "Caso já entregue."}
        caso = args.get("caso") or {}
        if caso.get("tem_caso") and "ocorrencia" not in estado:
            return {"erro": "Há caso de rede: envie a ocorrência antes de entregar."}
        provas = {p.get("prova"): p for p in args.get("fortalece_o_caso") or [] if p.get("prova") in PROVAS}
        # Sem régua de temporal com fonte, essa prova não conta (docs/06): o backend garante.
        if "vento_abaixo_de_temporal" in provas:
            provas["vento_abaixo_de_temporal"]["tem"] = False
        lista = [provas.get(p) or {"prova": p, "tem": False, "evidencia": "sem dado", "fonte": None, "derruba": None}
                 for p in PROVAS]
        n = sum(bool(p.get("tem")) for p in lista)
        nivel = "forte" if n >= 3 else "media" if n == 2 else "fraca"
        vistos = estado.get("casos", {})
        escolhidos = [{**vistos[c["id"]], "em_comum": c.get("em_comum")} for c in args.get("casos_escolhidos") or []
                      if c.get("id") in vistos][:4]
        entrega = {
            "versao_agente": "v1", "incidente_id": inc["incidente_id"],
            "caso": caso, "fortalece_o_caso": lista,
            "forca_da_prova": {"nivel": nivel if caso.get("tem_caso") else None, "provas_com_evidencia": n, "de": 4},
            "casos_semelhantes": escolhidos, "falta_de_prova": args.get("falta_de_prova") or [],
            "relatorio_texto": args.get("relatorio_texto", ""), "pendencias": args.get("pendencias") or [],
            "entregue_em": agora_iso(),
        }
        estado["caso"] = entrega
        if "ocorrencia" in estado:
            self.repo.atualizar_ocorrencia(estado["ocorrencia"]["ocorrencia_id"], {"caso": entrega})
        await self.publicar("caso_pronto", ocorrencia_id=estado.get("ocorrencia", {}).get("ocorrencia_id"), **entrega)
        return entrega

    async def enviar_ocorrencia(self, inc: dict, estado: dict, args: dict) -> dict:
        m = estado["motor"]
        predios = estado.get("predios") or contexto.consultar_predios(inc["predio_ids"])
        acionar = m.get("decisao") == "acionar"
        if m.get("regra_aplicada") == "R2":
            categoria, conf = "manutencao_programada", None
        elif acionar:
            categoria, conf = m["causa_mais_provavel"], m["confianca_reportada"]
        else:
            categoria, conf = "desconhecida", None
        probs = m.get("probabilidades") or []
        alternativas = probs[1:3] if acionar else probs[:2]
        medico = predios["total_equipamento_medico"]
        decorrido = (datetime.fromisoformat(agora_iso()) - datetime.fromisoformat(inc["inicio"])).total_seconds() / 60
        autonomia = predios["autonomia_minima_min"]
        comlurb = categoria == "arvore" and acionar
        oc_id = self.repo.nova_ocorrencia_id(inc["inicio"][:10])
        oc = {
            "ocorrencia_id": oc_id, "incidente_id": inc["incidente_id"], "status": "aberta",
            "tipo_falha": inc["tipo_falha"], "inicio": inc["inicio"], "trecho_ids": inc["trecho_ids"],
            "abrangencia": {"bairro": "Laranjeiras", "pontos_afetados": inc["pontos_afetados"],
                            "predios_afetados": inc["predios_afetados"], "poligono": inc["poligono"]},
            "causa_provavel": {"categoria": categoria, "confianca": conf, "evidencias": args.get("evidencias") or [],
                               "nivel_confirmacao": "estimada"},
            "gravidade": {"nivel": "alta" if medico or inc["predios_afetados"] >= 5 else "media",
                          "moradores_com_equipamento_medico": medico,
                          "cargas_essenciais_em_bateria": sorted({c for p in predios["predios"] for c in p["cargas_essenciais_em_bateria"]})},
            "autonomia_restante_min": max(0, round(autonomia - decorrido)) if autonomia else None,
            "acao_recomendada": args.get("acao_recomendada", ""),
            "acionamentos": ["light"] + (["comlurb"] if comlurb else []),
            "relatorio_url": f"{BACKEND_URL}/ocorrencias/{oc_id}",
            "motivos": m.get("motivos", []), "hipoteses_alternativas": alternativas,
            "motor": {k: m.get(k) for k in ("regra_aplicada", "probabilidades", "priors_usados", "parametros",
                                             "posterior_topo", "decisao", "sinais_sem_dado")},
            "explicacao": args.get("explicacao"), "mensagem_relato": args.get("mensagem_relato"),
        }
        oc = self.repo.criar_ocorrencia(oc, inc["incidente_id"])
        self.agrupador.vincular_ocorrencia(inc["incidente_id"], oc_id)
        estado["ocorrencia"] = oc
        await self.publicar("ocorrencia_enviada", **oc)
        if comlurb:
            lat, lon = self._centro(inc)
            pedido = self.repo.criar_pedido_comlurb({
                "ocorrencia_id": oc_id, "tipo_pedido": args.get("tipo_pedido_comlurb") or "poda_afastamento",
                "endereco": "R. das Laranjeiras, Laranjeiras, Rio de Janeiro (trechos " + ", ".join(inc["trecho_ids"]) + ")",
                "lat": round(lat, 6), "lon": round(lon, 6), "evidencias": oc["causa_provavel"]["evidencias"],
                "prioridade": "alta" if medico else "media"})
            await self.publicar("agente_passo", passo=estado["passo"] + 1, ferramenta="enviar_pedido_comlurb",
                                titulo="Pedido à Comlurb", resultado=f"{pedido['tipo_pedido']} · {pedido['pedido_id']}",
                                fonte="API mock da Comlurb (simulação)", conclusao=None,
                                incidente_id=inc["incidente_id"])
        return oc

    # ---------- orquestração ----------
    async def ao_abrir_incidente(self, inc: dict) -> None:
        if inc["incidente_id"] in self.em_execucao:
            return
        self.em_execucao.add(inc["incidente_id"])
        try:
            if inc["tipo_falha"] != "rede":
                await self.sem_llm(inc)
            else:
                await self.rodar_llm(inc)
        finally:
            self.em_execucao.discard(inc["incidente_id"])

    async def sem_llm(self, inc: dict) -> None:
        """Falha local (R3) ou ponto único (R4): regra dura decide, aviso ao condomínio (simulado)."""
        ctx = {"predios_afetados": inc["predios_afetados"], "trechos_afetados": len(inc["trecho_ids"]),
               "ponto_unico_no_trecho": inc["regra_aplicada"] == "R4", "inicio": inc["inicio"]}
        r = self.motor.calcular_probabilidades(inc["trecho_ids"][0], {}, ctx)
        await self.publicar("agente_passo", passo=1, ferramenta="calcular_probabilidades", titulo="Motor de causa",
                            resultado=f"Regra {r['regra_aplicada']}: {r['descricao_regra']}", fonte="motor de causa",
                            conclusao="Falha local: não aciona a concessionária.", incidente_id=inc["incidente_id"])
        await self.publicar("agente_passo", passo=2, ferramenta="notificar_condominio", titulo="Aviso ao zelador",
                            resultado=f"Mensagem ao síndico de {', '.join(inc['predio_ids'])} (simulada): "
                                      "queda só no seu prédio, verifique o quadro de entrada.",
                            fonte="simulação", conclusao=None, incidente_id=inc["incidente_id"])

    async def rodar_llm(self, inc: dict) -> None:
        """Missão completa, na queda de rede. Termina em entregar_caso."""
        estado = {"passo": 0}
        pedido = (f"Incidente {inc['incidente_id']}: falha de rede em {', '.join(inc['trecho_ids'])}, "
                  f"{inc['pontos_afetados']} pontos em {inc['predios_afetados']} prédios "
                  f"({', '.join(inc['predio_ids'])}), início {inc['inicio']}. "
                  "Conduza a missão do caso e termine com entregar_caso.")
        try:
            await self._loop(inc, estado, pedido, MAX_VOLTAS, "caso", MODELO)
            sem_caso = (estado.get("caso") or {}).get("caso", {}).get("tem_caso") is False
            if "ocorrencia" not in estado and not sem_caso:
                raise RuntimeError("o agente terminou sem enviar a ocorrência")
            if "caso" not in estado:
                await self.publicar("agente_erro", incidente_id=inc["incidente_id"],
                                    mensagem="o agente não entregou o caso; o diagnóstico e a ocorrência valem",
                                    detalhe="sem entregar_caso")
        except Exception as e:
            traceback.print_exc()
            await self.publicar("agente_erro", incidente_id=inc["incidente_id"],
                                mensagem="agente indisponível, tente de novo", detalhe=str(e)[:200])

    async def atualizar(self, inc: dict, gatilho: str, fato: str, extra: dict | None = None) -> bool:
        """Execução curta para um fato novo (docs/06 "ATUALIZAÇÃO"). Termina em atualizar_caso."""
        oc = self.repo.ocorrencia_do_incidente(inc["incidente_id"])
        if not oc or not oc.get("caso") or inc["incidente_id"] in self.em_execucao:
            return False
        self.em_execucao.add(inc["incidente_id"])
        estado = {"passo": 0, "gatilho": gatilho, "permitidas": GATILHOS[gatilho], "ocorrencia": oc,
                  "caso": oc["caso"], "motor": oc.get("motor")}
        caso = oc["caso"]
        resumo = {"ocorrencia_id": oc["ocorrencia_id"], "protocolo": oc["protocolo"],
                  "causa": oc["causa_provavel"]["categoria"], "nivel_confirmacao": oc["causa_provavel"].get("nivel_confirmacao"),
                  "inicio": oc["inicio"], "fim": oc.get("fim"), "duracao_min": oc.get("duracao_min"),
                  "degrau_atual": caso["caso"]["degrau_atual"], "proximo_passo": caso["caso"]["proximo_passo"],
                  "pedidos_ja_preparados": sorted((caso.get("pedidos") or {}).keys())}
        pedido = (f"ATUALIZAÇÃO do caso já entregue ({inc['incidente_id']}). Fato novo: {fato}. "
                  f"Estado do caso: {json.dumps({**resumo, **(extra or {})}, ensure_ascii=False)}. "
                  f"Use só as ferramentas: {', '.join(sorted(GATILHOS[gatilho]))}. Não refaça o diagnóstico. "
                  "Termine com atualizar_caso.")
        try:
            await self._loop(inc, estado, pedido, MAX_VOLTAS_ATUALIZACAO, "atualizado", MODELO_ATUALIZACAO)
            if not estado.get("atualizado"):
                raise RuntimeError("o agente não fechou a atualização")
            return True
        except Exception as e:
            traceback.print_exc()
            await self.publicar("agente_erro", incidente_id=inc["incidente_id"], gatilho=gatilho,
                                mensagem="agente indisponível, tente de novo", detalhe=str(e)[:200])
            return False
        finally:
            self.em_execucao.discard(inc["incidente_id"])

    async def ao_energia_voltou(self, inc: dict) -> None:
        if inc.get("tipo_falha") == "rede":
            await self.atualizar(inc, "energia_voltou",
                                 f"a energia voltou às {inc.get('fim')}, medida pelos sensores âncora; "
                                 f"duração {inc.get('duracao_min')} min. Feche a duração e pergunte a causa real ao síndico.")

    async def _loop(self, inc: dict, estado: dict, pedido: str, max_voltas: int, chave_fim: str, modelo: str) -> None:
        msgs = [{"role": "user", "content": pedido}]
        uso = {"incidente_id": inc["incidente_id"], "gatilho": estado.get("gatilho") or "missao", "modelo": modelo,
               "chamadas": 0, "entrada": 0, "saida": 0, "cache_leitura": 0, "cache_escrita": 0, "inicio": agora_iso()}
        try:
            await self._voltas(inc, estado, msgs, max_voltas, chave_fim, modelo, uso)
        finally:
            uso["estimativa_usd"] = estimar_usd(uso)
            self.uso.append(uso)
            print(f"[uso] {uso['gatilho']} {uso['incidente_id']} {modelo}: {uso['chamadas']} chamadas, "
                  f"entrada {uso['entrada']}, cache lido {uso['cache_leitura']}, cache escrito {uso['cache_escrita']}, "
                  f"saída {uso['saida']} → ~US$ {uso['estimativa_usd']}", flush=True)

    async def _voltas(self, inc, estado, msgs, max_voltas, chave_fim, modelo, uso) -> None:
        for _ in range(max_voltas):
            resp = await self._chamar(msgs, modelo)
            somar_uso(uso, getattr(resp, "usage", None))
            if resp.stop_reason == "refusal":
                raise RuntimeError("o modelo recusou")
            msgs.append({"role": "assistant", "content": resp.content})
            usos = [b for b in resp.content if b.type == "tool_use"]
            if not usos:
                break
            resultados = []
            for u in usos:
                args = u.input if isinstance(u.input, dict) else {}
                try:
                    r = await self.executar(u.name, args, inc, estado)
                    erro = "erro" in r
                except Exception as e:  # ferramenta quebrou: o agente vê o erro
                    r, erro = {"erro": str(e)}, True
                estado["passo"] += 1
                res, fonte = (r["erro"], None) if erro else _resumo(u.name, r)
                await self.publicar("agente_passo", passo=estado["passo"], ferramenta=u.name,
                                    titulo=TITULOS.get(u.name, u.name), resultado=res, fonte=fonte,
                                    conclusao=args.get("conclusao"), incidente_id=inc["incidente_id"],
                                    gatilho=estado.get("gatilho"))
                resultados.append({"type": "tool_result", "tool_use_id": u.id,
                                   "content": json.dumps(r, ensure_ascii=False, default=str), "is_error": erro})
            msgs.append({"role": "user", "content": resultados})
            if estado.get(chave_fim):
                break

    async def _chamar(self, msgs, modelo: str = MODELO):
        # Marca o último bloco da conversa para o cache incremental (3 marcas: sistema, ferramentas, conversa).
        ult = msgs[-1]
        conteudo = ult["content"] if isinstance(ult["content"], list) else [{"type": "text", "text": ult["content"]}]
        conteudo = [*conteudo[:-1], {**conteudo[-1], "cache_control": {"type": "ephemeral"}}]
        envio = [*msgs[:-1], {**ult, "content": conteudo}]
        base = dict(model=modelo, max_tokens=8000, system=SISTEMA_BLOCOS, tools=FERRAMENTAS, messages=envio,
                    output_config={"effort": ESFORCO if modelo == MODELO else ESFORCO_ATUALIZACAO})
        if "haiku" in modelo:  # o Haiku não tem fallback no servidor
            return await self.cliente.messages.create(**base)
        try:
            return await self.cliente.beta.messages.create(
                **base, betas=["server-side-fallback-2026-07-01"], fallbacks="default")
        except (TypeError, anthropic.BadRequestError) as e:
            if isinstance(e, anthropic.BadRequestError) and "fallback" not in str(e).lower():
                raise
            return await self.cliente.messages.create(**base)
