"""Fluxo do agente v1 de ponta a ponta, com um LLM roteirizado (sem chamar a API).

O roteiro chama as ferramentas na ordem da missão do caso; o que se testa é o backend:
cada ferramenta responde, a ocorrência sai, o dossiê, o pedido e a ação conjunta são
montados, o registro encadeia hash, e entregar_caso calcula a força da prova sozinho.
"""
import os
import sys
import time
from pathlib import Path
from types import SimpleNamespace as NS

os.environ.update({"DB_PATH": ":memory:", "SIMULADOR_AUTO": "0", "AGRUPADOR_ESPERA_S": "0.2"})
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from fastapi.testclient import TestClient  # noqa: E402

from backend.app import main  # noqa: E402
from backend.app.simulador import PONTOS  # noqa: E402


def _uso(i, nome, args=None):
    return NS(type="tool_use", id=f"t{i}", name=nome, input={**(args or {}), "conclusao": f"passo {nome}"})


SINAIS = {s: {"valor": v, "medida": "teste", "fonte": "teste"} for s, v in {
    "vento_forte": 1, "chuva_forte": 0, "pico_tensao": 0, "simultaneidade": 1, "calor_pico": 0,
    "chamado_1746": 1, "instabilidade_previa": 0, "tensao_baixa": 0}.items()}

ROTEIRO = [
    [("consultar_manutencao_programada", {}), ("consultar_trecho", {}), ("consultar_relatos", {})],
    [("notificar_condominio", {"mensagem": "Queda na rua registrada. Confirme com um toque."}),
     ("buscar_vento", {}), ("buscar_chuva", {}), ("buscar_calor", {}), ("buscar_chamados_1746", {}),
     ("consultar_tipo_rede", {"trecho_id": "trafo-lrj-07"}), ("consultar_predios", {})],
    [("calcular_probabilidades", {"trecho_id": "trafo-lrj-07", "sinais": SINAIS, "contexto": {"modo": "cache"}})],
    [("enviar_ocorrencia", {"evidencias": ["Vento de 60,4 km/h no Vidigal (Alerta Rio, snapshot)"],
                            "acao_recomendada": "Desobstrução da rede e poda de afastamento.",
                            "mensagem_relato": "Sua queda está registrada."})],
    [("buscar_casos_semelhantes", {"categoria": "arvore"}), ("montar_dossie", {}),
     ("preparar_pedido_ressarcimento", {"degrau": "ressarcimento"}), ("propor_acao_conjunta", {}),
     ("registrar_prova", {"tipo": "diagnostico", "conteudo": {"causa": "arvore"}})],
    [("entregar_caso", {
        "caso": {"tem_caso": True, "motivo": "Falha na rede da rua.", "degrau_atual": "aviso",
                 "proximo_passo": "Informar os prejuízos."},
        "fortalece_o_caso": [
            {"prova": "rede_da_rua", "tem": True, "evidencia": "vários prédios juntos", "fonte": "sensores", "derruba": "x"},
            {"prova": "quedas_repetidas", "tem": True, "evidencia": "2 confirmações", "fonte": "motor", "derruba": "x"},
            {"prova": "vento_abaixo_de_temporal", "tem": True, "evidencia": "60,4 km/h", "fonte": "Alerta Rio", "derruba": "x"},
            {"prova": "poda_pedida_1746", "tem": True, "evidencia": "chamado a 307 m", "fonte": "1746", "derruba": "x"}],
        "casos_escolhidos": [{"id": "J08", "em_comum": "árvore na rede"}, {"id": "J99", "em_comum": "inventado"}],
        "relatorio_texto": "Seu prédio caiu junto com outros."})],
    # --- atualização: o síndico clicou em "Gerar pedido" (degrau ressarcimento)
    [("calcular_probabilidades", {"trecho_id": "trafo-lrj-07", "sinais": SINAIS, "contexto": {}})],  # proibida aqui
    [("preparar_pedido_ressarcimento", {"degrau": "ressarcimento"})],
    [("atualizar_caso", {"degrau_atual": "ressarcimento", "proximo_passo": "Revisar e enviar o pedido.",
                         "resumo_atualizacao": "Pedido de ressarcimento preparado.",
                         "pedido": {"degrau": "ressarcimento", "texto": "Pedido de ressarcimento (texto do agente)."}})],
    # --- atualização: a energia voltou
    [("registrar_prova", {"tipo": "atualizacao", "conteudo": {"energia": "voltou"}}),
     ("pedir_confirmacao_causa", {"pergunta": "Você viu a causa da queda?", "pedir_foto": True})],
    [("atualizar_caso", {"degrau_atual": "ressarcimento", "proximo_passo": "Responder a pergunta.",
                         "resumo_atualizacao": "Energia voltou; duração fechada."})],
]


class _LLMRoteirizado:
    def __init__(self):
        self.voltas, self.n = iter(ROTEIRO), 0
        self.modelos = []
        self.beta = NS(messages=NS(create=self.create))
        self.messages = NS(create=self.create)

    async def create(self, **kw):
        self.modelos.append(kw["model"])
        volta = next(self.voltas)
        blocos = []
        for nome, args in volta:
            self.n += 1
            blocos.append(_uso(self.n, nome, args))
        uso = NS(input_tokens=1000, output_tokens=100, cache_read_input_tokens=5000, cache_creation_input_tokens=0)
        return NS(content=blocos, stop_reason="tool_use", usage=uso)


def test_missao_do_caso_de_ponta_a_ponta():
    publicados = []
    original = main.hub.publicar

    async def espiar(tipo, **kw):
        publicados.append((tipo, kw))
        await original(tipo, **kw)

    main.agente.publicar = espiar
    llm = main.agente._cliente = _LLMRoteirizado()
    with TestClient(main.app) as cliente:
        _rodar(cliente, publicados)
        # Missão no Sonnet (6 voltas), atualizações no Haiku (3 + 2 voltas)
        assert llm.modelos == ["claude-sonnet-5-5"] * 6 + ["claude-haiku-5-5"] * 5
        uso = cliente.get("/agente/uso").json()
        assert [e["gatilho"] for e in uso["execucoes"]] == ["missao", "degrau", "energia_voltou"]
        assert uso["total"]["chamadas"] == 11 and uso["total"]["cache_leitura"] == 55000
        assert uso["execucoes"][0]["estimativa_usd"] == round((6000 * 2 + 30000 * 0.10 + 600 * 10) / 1e6, 4)


def _rodar(cliente, publicados):
    cliente.post("/reiniciar")
    agora = time.strftime("%Y-%m-%dT%H:%M:%S-03:00")
    for p in [p for p in PONTOS if p["trecho_id"] in ("trafo-lrj-07", "trafo-lrj-08")]:
        r = cliente.post("/eventos", json={**{k: p[k] for k in ("ponto_id", "predio_id", "trecho_id", "lat", "lon")},
                                           "tipo": "last_gasp", "tensao_v": 0, "bateria_sensor_pct": 97,
                                           "canal": "simulador", "timestamp": agora})
        assert r.status_code == 201, r.text
    for _ in range(50):
        if any(t == "caso_pronto" for t, _ in publicados):
            break
        time.sleep(0.1)
    tipos = [t for t, _ in publicados]
    assert "agente_erro" not in tipos, publicados
    assert "caso_pronto" in tipos

    caso = next(kw for t, kw in publicados if t == "caso_pronto")
    # vento_abaixo_de_temporal não conta sem régua com fonte: 3 de 4 → forte
    assert caso["forca_da_prova"] == {"nivel": "forte", "provas_com_evidencia": 3, "de": 4}
    assert [c["id"] for c in caso["casos_semelhantes"]] == ["J08"]  # J99 não veio da ferramenta
    oc = cliente.get("/ocorrencias").json()[0]
    assert oc["caso"]["versao_agente"] == "v1" and oc["acionamentos"] == ["light", "comlurb"]
    regs = cliente.get(f"/registros/{oc['incidente_id']}").json()
    assert len(regs) == 1 and regs[0]["tipo"] == "diagnostico"
    passos = [kw["ferramenta"] for t, kw in publicados if t == "agente_passo"]
    for f in ("montar_dossie", "preparar_pedido_ressarcimento", "propor_acao_conjunta", "registrar_prova"):
        assert f in passos

    # Atualização 1: degrau de ressarcimento, pedido escrito pelo agente
    cliente.patch(f"/dossies/{oc['ocorrencia_id']}", json={"predio_id": oc["caso"]["caso"].get("predio_id") or
                                                         cliente.get("/incidentes").json()[0]["predio_ids"][0],
                                                         "danos": [{"tipo": "outro", "descricao": "bomba", "valor_estimado_pelo_sindico": 2800}]})
    assert cliente.post(f"/caso/{oc['ocorrencia_id']}/degrau", json={"degrau": "ressarcimento"}).status_code == 202
    _esperar(publicados, "caso_atualizado", 1)
    proibida = [kw for t, kw in publicados if t == "agente_passo" and kw.get("gatilho") == "degrau"][0]
    assert proibida["ferramenta"] == "calcular_probabilidades" and "Nesta atualização" in proibida["resultado"]
    caso = cliente.get(f"/ocorrencias/{oc['ocorrencia_id']}").json()["caso"]
    ped = caso["pedidos"]["ressarcimento"]
    assert ped["texto"].startswith("Pedido de ressarcimento") and ped["prazos"] and "IDEC" in ped["fonte_prazos"]
    assert caso["caso"]["degrau_atual"] == "ressarcimento"

    # Atualização 2: a energia voltou (todos os pontos) → fecha a duração e pergunta a causa
    agora = time.strftime("%Y-%m-%dT%H:%M:%S-03:00")
    for p in [p for p in PONTOS if p["trecho_id"] in ("trafo-lrj-07", "trafo-lrj-08")]:
        cliente.post("/eventos", json={**{k: p[k] for k in ("ponto_id", "predio_id", "trecho_id", "lat", "lon")},
                                       "tipo": "energia_voltou", "tensao_v": 127, "bateria_sensor_pct": 97,
                                       "canal": "simulador", "timestamp": agora})
    _esperar(publicados, "caso_atualizado", 2)
    caso = cliente.get(f"/ocorrencias/{oc['ocorrencia_id']}").json()["caso"]
    assert caso["pergunta_ao_sindico"]["pedir_foto"] is True
    assert [h["gatilho"] for h in caso["historico"]] == ["degrau", "energia_voltou"]
    assert "agente_erro" not in [t for t, _ in publicados]

    # Adesão e confirmação vão para o registro sem LLM
    inc_id = oc["incidente_id"]
    pid = cliente.get("/incidentes").json()[0]["predio_ids"][1]
    cliente.post(f"/acao-conjunta/{inc_id}/adesao", json={"predio_id": pid})
    cliente.patch(f"/ocorrencias/{oc['ocorrencia_id']}", json={"causa_confirmada": "arvore", "confirmado_por": "sindico"})
    tipos_reg = [r["tipo"] for r in cliente.get(f"/registros/{inc_id}").json()]
    assert tipos_reg[-2:] == ["adesao", "confirmacao"]
    regs = cliente.get(f"/registros/{inc_id}").json()
    assert all(regs[i]["hash"] for i in range(len(regs)))


def _esperar(publicados, tipo, n):
    for _ in range(80):
        if sum(t == tipo for t, _ in publicados) >= n:
            return
        time.sleep(0.1)
    raise AssertionError(f"{tipo} não chegou {n} vez(es): {[t for t, _ in publicados][-15:]}")
