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
]


class _LLMRoteirizado:
    def __init__(self):
        self.voltas, self.n = iter(ROTEIRO), 0
        self.beta = NS(messages=NS(create=self.create))
        self.messages = NS(create=self.create)

    async def create(self, **_):
        volta = next(self.voltas)
        blocos = []
        for nome, args in volta:
            self.n += 1
            blocos.append(_uso(self.n, nome, args))
        return NS(content=blocos, stop_reason="tool_use")


def test_missao_do_caso_de_ponta_a_ponta():
    publicados = []
    original = main.hub.publicar

    async def espiar(tipo, **kw):
        publicados.append((tipo, kw))
        await original(tipo, **kw)

    main.agente.publicar = espiar
    main.agente._cliente = _LLMRoteirizado()
    with TestClient(main.app) as cliente:
        _rodar(cliente, publicados)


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
