# 05 · Motor de causa (resumo para implementar)

> **PIVÔ (28/11, 11h50):** o motor não muda, mas o papel dele muda: ele é o **"por que isso fortalece seu caso"**. A causa `arvore` com vento medido e pedidos de poda no 1746 vira evidência contra a defesa de força maior (vegetação na rede é fortuito interno, TJRJ, J08); as regras R2 (manutenção programada) e R3 (falha local) filtram o que não tem pedido contra a distribuidora. A causa e a confiança entram no dossiê com as fontes, e a categoria é um filtro de `buscar_casos_semelhantes`. Ver `13` §3 (0). **Na tela (28/11, 12h35)** a % não aparece: o front mostra "Força da prova" (Forte, Média, Fraca) pela contagem de 4 provas. O motor continua calculando a posterior e a confiança reportada, que vão no contrato v1.1 e na metodologia. Resumo em `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** o Claude do Samuel, que implementa o motor, e o do Ichiro, que liga o agente a ele. A matemática completa, a procedência de cada número e o plano de calibração estão em `05b-metodologia-motor-de-causa.md`. Aqui está o que é preciso para construir e testar. Fórmulas não aparecem na tela; ficam na metodologia e no README.

## Decisão fechada

Três camadas, sem treino de modelo. **O LLM orquestra e nunca calcula a probabilidade.**

1. **Regras duras R1 a R5**, na ordem. Se uma dispara, ela decide, e as probabilidades e a confiança vêm `null`.
2. **Naive Bayes** com 8 sinais binários e prior por trecho (ANEEL com Laplace, ajuste pelo 1746, tipo de rede).
3. **Contagens Dirichlet** por trecho: cada causa confirmada soma w na contagem, e o prior se atualiza na hora.

## Regras duras

| Regra | Condição | Resultado |
|---|---|---|
| R1 Sinal perdido | Ponto sem heartbeat e sem `last_gasp` | Falha do sensor; não abre ocorrência; avisa o condomínio |
| R2 Manutenção programada | Queda na janela da agenda para a rua ou o trecho | `manutencao_programada`; não aciona como falha |
| R3 Um prédio só | Um prédio caiu e o resto do trecho segue energizado | `tipo_falha: local` |
| R4 Ponto único | O prédio é o único ponto do trecho e não há relatos | `tipo_falha: indeterminada` |
| R5 Relato isolado | Só relatos, sem convergir nem bater com sensor ou clima | Registra, não abre incidente |

Nenhuma regra disparou: é falha da rede, e o Bayes disputa 7 causas (`arvore`, `raio`, `poste_caido`, `desgaste`, `sobrecarga`, `agua_camara`, `desconhecida`).

## Sinais (todos os limiares são estimativa inicial)

| Chave | Vale 1 quando | Fonte |
|---|---|---|
| `vento_forte` | Vento máximo ≥ 50 km/h nas 2 h antes do corte | Alerta Rio, estação meteorológica mais próxima com anemômetro funcionando (em 29/07: Vidigal) |
| `chuva_forte` | Chuva ≥ 15 mm na hora anterior | Alerta Rio pluviométrica (Laranjeiras = estação 31) |
| `pico_tensao` | `tensao_v` > 133 V nos 5 min antes do `last_gasp` | Sensor âncora |
| `simultaneidade` | 2 ou mais trechos com `last_gasp` em até 2 min | Agrupador |
| `calor_pico` | Temperatura ≥ 32 °C e corte entre 18h e 22h | Alerta Rio |
| `chamado_1746` | Chamado de árvore a até 500 m, de 6 h antes a 2 h depois | 1746 |
| `instabilidade_previa` | 3+ oscilações ou tensão fora de 117–133 V na hora anterior | Sensor âncora |
| `tensao_baixa` | Tensão < 117 V nos 15 min antes | Sensor âncora |

Cada sinal vale `1`, `0` ou `sem_dado`. **Fonte que falhou é `sem_dado`, nunca 0**, e o sinal sai do produto (marginalização exata). Sinal de ferramenta que o agente não chamou também vai `sem_dado`.

## Parâmetros iniciais

k = 10 (força do prior), γ = 0,5 (ajuste do 1746, com clip de r entre 0,5 e 2), β = 1 (temperatura), τ = 0,85 (teto sem confirmação direta), w = 1 com foto do síndico ou concessionária, 0,5 com síndico sem foto, e 0,5 por foto do morador aprovada na auditoria (300 m e 1 h; "confirmada no local" com 2 fotos convergentes ou 1 que bate com os sensores; `05b` §9). A tabela de verossimilhanças θ e o prior base por tipo de rede estão nas seções 3 e 4 da metodologia, versão `v0-estimativa-inicial`.

## Decisão pelo limiar

- Causa do topo ≥ 0,50: `decisao = acionar` → relatório, concessionária e, se `arvore`, Comlurb.
- Abaixo de 0,50: `decisao = investigar`. A falha da rede é reportada mesmo assim, com `categoria: desconhecida`, `confianca: null` (decidido em 28/11) e as duas mais prováveis em `hipoteses_alternativas`. Sem Comlurb. O agente pede foto e recalcula.
- Confiança reportada = min(posterior, τ) sem foto ou causa da concessionária. O front mostra **sempre a confiança reportada**, nunca a posterior crua.

## Interface `calcular_probabilidades` (ferramenta do agente)

- **Entrada:** `trecho_id`; `sinais` com as 8 chaves, cada uma `{valor, medida, fonte, horario}`; `contexto` `{trechos_afetados, predios_afetados, inicio, manutencao_programada, ponto_unico_no_trecho, relatos_convergentes, confirmacao_direta, modo}`.
- **Saída:** `regra_aplicada` (R1–R5 ou null), `probabilidades` (7 `{causa, prob}` em ordem decrescente, somando 1), `causa_mais_provavel`, `confianca_reportada`, `decisao`, `motivos` (3 `{sinal, medida, fonte, fator}`, os maiores fatores de Bayes do topo contra a segunda), `priors_usados`, `parametros`.
- É chamada em **todo** incidente: é ela que aplica R1 a R5.

## Caso de teste obrigatório (o cenário da demo)

Entrada: trecho `trafo-lrj-07`, rede aérea, rₜ = 2, histórico com 2 confirmações por árvore e 1 por desgaste; sinais v = 1, c = 0, p = 0, s = 1, q = 0, a = 1, i = 0, b = 0.

Saída esperada: nenhuma regra; **árvore 97,6%**, poste caído 1,8%, raio 0,3%, desconhecida 0,2%, desgaste 0,1%; confiança reportada **0,85**; decisão acionar; motivos = chamado 1746 (fator 3,0), vento (2,3), simultaneidade (1,7). Prior final do trecho: árvore 0,444, desgaste 0,248, desconhecida 0,130, raio 0,068, poste 0,068, sobrecarga 0,034, água 0,007.

Sensibilidade que também serve de teste: sem vento forte e sem chamado 1746, árvore cai para 39,4% (poste 24,0%, desconhecida 23,3%) e a decisão vira **investigar**.

## O que vem de dado real e o que é simulado na demo

Real (snapshot do Alerta Rio de 29/07/2026): chuva 0,0 mm, vento 60,4 km/h no Vidigal. Simulado: o trecho, a simultaneidade, o chamado 1746 a 300 m (conferir no arquivo real do 1746), a densidade de chamados e as 3 confirmações anteriores. O conjunto ANEEL de Laranjeiras está a confirmar (15078 SAMARITANO AEREO URBANO ou 15022 HUMAITA AEREO).

## No front (Luiz)

3 motivos curtos com fonte, barras por causa (topo = confiança reportada; abaixo de 1% soma em "Outras"; largura mínima 1,2%), selo de 3 níveis e o link "Ver metodologia" para o arquivo no GitHub. Sinal sem dado aparece como "sem dado", em cinza.
