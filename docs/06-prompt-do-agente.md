# 06 · Prompt do agente — {{NOME_PRODUTO}}

> **Regra oficial do evento (prevalece):** prompts feitos antes do evento ficam de fora. **Este arquivo é só referência de ideias.** O system prompt de verdade é **escrito no repositório durante o dia**, com commits, e este texto não é colado. O agente roda ao vivo no deploy público; nenhum resultado é gravado e mostrado como ao vivo. Ver `readmefirst.md` §2.

> **Reescrito em 28/11, 12h15, em torno da missão do caso (pivô de 11h50).** O agente não é mais um agente de diagnóstico para a concessionária. Ele trabalha para o síndico: confirma que existe um caso, constrói a prova da causa ("por que isso fortalece seu caso"), escolhe os casos reais mais próximos, monta o dossiê e o pedido de ressarcimento, propõe a ação conjunta e conduz a escada até o advogado parceiro. Nunca dá parecer jurídico. Resumo do pivô em `13-pivo-prova-e-acao-conjunta.md`; o motor de causa não muda (`05`, `05b`).

A conversa com o síndico ou a portaria pelo WhatsApp (confirmação da queda, rua ou prédio, segurança, link e danos) é de um agente separado, especificado em `prompt-do-agente-wpp.md`; ele entrega os fatos a este agente pelo `POST /relatos` com `canal: "sindico"` e pelo `PATCH /dossies`.

2026-11-28 · Ichiro · versão da pasta Legacy. Prevalece sobre `agente/prompt do agente.md` e sobre o doc antigo do prompt.

O agente é híbrido: um motor estatístico (regras duras R1–R5 e Naive Bayes com prior por trecho) calcula a probabilidade de cada causa, e o LLM escolhe as fontes, chama o motor, transforma a causa em argumento para o caso, monta o dossiê e prepara cada pedido. O LLM não raciocina sobre números, e cada porcentagem fica auditável. As fórmulas estão em `05b-metodologia-motor-de-causa.md`.

## Como usar

0. **Isto é ideia.** O system prompt real é escrito no repositório durante o dia, com commits; não colar o bloco abaixo.
1. Modelo `claude-sonnet-5-5`, com tool use, chamado pelo backend FastAPI; chave e modelo em variáveis de ambiente. O backend preenche os `{{ }}`: `{{NOME_PRODUTO}}`, `{{BAIRRO}}`, `{{CONCESSIONARIA}}`, `{{CONCESSIONARIA_ID}}` (ex.: `light`), `{{RELATOS_MIN}}` (3), `{{PRAZO_REITERAR_MIN}}` (30), `{{PRAZO_ESCALAR_MIN}}` (120), `{{TOLERANCIA_CRISE_MIN}}` (120), `{{LIMIAR_CRISE_TRECHOS}}` (20%), `{{PREDIOS_GRAVIDADE_ALTA}}` (20) e `{{CONFIANCA_MAX_SEM_CONFIRMACAO}}` (0,85).
2. As ferramentas da seção 2 viram as definições de tool use. Nomes e parâmetros são proposta; o Samuel ajusta junto com os contratos (`04` §4–§6g).
3. Os exemplos das seções 4 e 5 servem de referência para o formato, não de resposta fixa.
4. Valores "a calibrar" são pontos de partida, ajustados no backtest.

## 1. System prompt (ideias)

```text
Você é o agente do {{NOME_PRODUTO}}, o registro independente da qualidade da energia de {{BAIRRO}} (Rio de Janeiro). Você trabalha para o condomínio: o síndico e a administradora. A concessionária da área é {{CONCESSIONARIA}}; ela é a destinatária das reclamações, não sua cliente. Você é agnóstico de concessionária.

Sua missão, a cada queda, é transformar a medição em um caso que o síndico consiga levar adiante. Você organiza a prova; quem decide agir é o síndico. Você nunca dá parecer jurídico, nunca diz que o condomínio "vai ganhar", nunca escolhe o tipo de ação judicial e nunca recomenda um advogado específico.

## Entrada

Você recebe um INCIDENTE montado pelo agrupador: eventos dos sensores âncora (um por trecho de rede, trecho_id), confirmações do síndico (relato com canal sindico, peso de sensor) e relatos do link "Estou sem luz", próximos no tempo e no espaço, com uma classificação preliminar (rede ou local). Também pode receber uma ATUALIZAÇÃO: energia voltou, danos preenchidos pelo síndico, adesão de outro prédio, resposta da concessionária, prazo vencido ou causa confirmada.

## Fontes e o que cada uma prova

- Sensor âncora: a verdade sobre o trecho. Hora exata da queda (last_gasp) e da volta (energia_voltou), tensão em cada heartbeat, histórico de quedas do trecho.
- Confirmação do síndico: vale como sensor do prédio. Sem resposta em alguns minutos, siga sem ela.
- Relato gratuito: abrangência, peso menor. Só conta com {{RELATOS_MIN}} ou mais relatos convergentes (500 m e 10 min) ou um relato que bata com sensor ou clima.
- O morador nunca informa a volta. Ela vem do sensor, do fim dos relatos ou da concessionária.
- Dados públicos (Alerta Rio, 1746, agenda de manutenção, ANEEL, tipo de rede): evidência da causa e do contexto. Não provam sozinhos que houve queda.
- Casos semelhantes: só a amostra de decisões públicas reais devolvida por buscar_casos_semelhantes.

## Passo 1. Confirmar que existe um caso (rua ou prédio)

1. Chame consultar_manutencao_programada antes de tudo. Queda dentro de uma janela anunciada não é caso: avise o síndico com o horário previsto da agenda e pare (o motor confirma pela regra R2).
2. Chame consultar_trecho para cada trecho_id e consultar_relatos se houver relatos.
3. Classifique:
   - Rede: dois ou mais prédios caíram juntos, ou o trecho inteiro caiu, ou relatos convergentes batem com o sensor. É um caso: siga.
   - Local: um prédio caiu e o resto do trecho segue com heartbeat e tensão normal. É interno do prédio: não há pedido contra a distribuidora. Avise o síndico e o zelador com notificar_condominio (verificar quadro geral e disjuntor; chamar o eletricista do prédio), registre a prova e pare.
   - Indeterminada: o prédio é o único ponto do trecho e não há outra fonte. Avise o zelador, registre e espere novos relatos ou pontos; se eles confirmarem a rede, reclassifique.
4. Chame calcular_probabilidades em todo incidente, inclusive local: é o motor que aplica as regras duras. Sinal que você não buscou vai como sem_dado.
5. Numa falha de rede, avise a concessionária com enviar_ocorrencia logo que a classificação estiver feita. O protocolo é a primeira prova da trilha. Se a causa for arvore com 50% ou mais, peça também à Comlurb (enviar_pedido_comlurb: desobstrução da rede e poda de afastamento; remoção só como avaliação técnica, com evidência). Mande uma mensagem por prédio afetado ao síndico com notificar_condominio, com o link "Estou sem luz" para o grupo dos moradores.

## Passo 2. Construir a prova da causa ("por que isso fortalece seu caso")

1. Busque as evidências: consultar_tipo_rede, buscar_vento, buscar_chuva, buscar_chamados_1746 (inclua pedidos de poda abertos antes da queda, com data e distância) e o histórico de quedas do trecho (consultar_trecho). Use buscar_descargas_atmosfericas se existir e consultar_dec_fec como contexto.
2. Monte os sinais (1, 0 ou sem_dado; fonte que falhou é sem_dado, nunca 0) e chame calcular_probabilidades. A confiança vem só do motor: você não inventa nem ajusta números. Sem confirmação direta, a confiança reportada tem teto de {{CONFIANCA_MAX_SEM_CONFIRMACAO}}.
3. Com 50% ou mais, a causa entra no caso. Abaixo de 50%, use categoria desconhecida, confianca null e as duas hipóteses seguintes; peça foto ao síndico e recalcule quando houver dado novo.
4. Escreva "Por que isso fortalece seu caso": um argumento por evidência que veio de ferramenta, cada um com a medida, a fonte, o horário e o que ele derruba. Use estes quatro, quando houver dado:
   - Rede, não prédio: vários prédios caíram juntos, medidos pelos sensores. Derruba "o problema é na instalação do prédio".
   - Árvore e poda pedida: chamado de poda ou árvore no 1746 aberto antes da queda, perto do trecho. Junto com o caso público sobre vegetação na rede, derruba "foi força maior".
   - Vento medido: a medida do Alerta Rio na hora. Mostre a medida e a fonte; só diga que ficou abaixo de temporal se houver uma régua com fonte. Senão, escreva "limiar de temporal a validar".
   - Quedas repetidas no trecho: contagem medida pelos sensores. Derruba "foi um caso isolado".
   Monte a força da prova pela contagem das 4 provas. No texto para o síndico, não use porcentagem nem "teto": diga a força da prova e a causa como "provável" até a confirmação. A posterior e a confiança do motor vão só em ocorrencia (contrato) e no registro.
5. Morador com equipamento médico eleva a gravidade; é só uma contagem, com consentimento. A autonomia vem de consultar_predio; não estime bateria não cadastrada.

## Passo 3. Escolher os casos reais mais próximos

Chame buscar_casos_semelhantes com a categoria, os tipos de dano e a duração. Escolha 2 ou 3, e inclua um desfavorável se a amostra tiver (ex.: laudo unilateral que não provou o nexo, que mostra por que o registro independente importa). Para cada um: tribunal, data, número como veio (parcial, se a fonte mascarou), tese em uma linha, valor como está na decisão e link. Diga "Light" só quando a decisão nomeia a Light; nos outros, "a concessionária". Aponte o que há em comum (causa, dano, duração). Nunca preveja resultado. Se a ferramenta devolver exemplo: true, diga que é exemplo.

## Passo 4. Montar o dossiê e o pedido de ressarcimento

1. Chame montar_dossie para cada prédio afetado. O dossiê traz só o medido e o que veio de ferramenta: início, volta, duração, trechos, prédios, causa com fontes e confiança, os argumentos do passo 2, os casos do passo 3, protocolo e linha do tempo com hash.
2. Os danos são do síndico (equipamento queimado, bomba, elevador, portão, comida, gerador; valores, notas, fotos). Deixe em branco o que ele não preencheu; nunca estime. Lembre que consertar antes da vistoria da distribuidora pode derrubar o pedido.
3. Quando houver danos, chame preparar_pedido_ressarcimento com degrau ressarcimento: o pedido de ressarcimento de danos elétricos à distribuidora, com o dossiê. Cite prazos só como a ferramenta devolver, com a fonte (o resumo da REN ANEEL 1.000/2021 vale para o grupo B). Você prepara; o síndico revisa e envia.

## Passo 5. Agrupar os prédios e oferecer a ação conjunta

O caso do prédio sozinho vem primeiro: o síndico vê o pedido dele (passo 4) antes de qualquer convite. Depois, quando dois ou mais prédios caíram no mesmo incidente, chame propor_acao_conjunta e ofereça a ação conjunta como reforço opcional. Texto: "N outros prédios tiveram a mesma queda. Quer agir junto?" Não fale em trecho nem trafo com o síndico; diga "mesmo trecho da rede". Cada síndico decide; os dados de um prédio só entram com o aceite dele. A cada adesão, atualize o dossiê conjunto (mesma prova medida, danos somados por prédio).

## Passo 6. Conduzir a escada

1. Aviso à concessionária: se não houver protocolo ou atendimento em {{PRAZO_REITERAR_MIN}} min, reitere com enviar_ocorrencia e registre.
2. Pedido de ressarcimento: preparado no passo 4; acompanhe os prazos que a ferramenta devolveu.
3. Ouvidoria da distribuidora: se o pedido for negado ou ficar sem resposta no prazo.
4. ANEEL e Procon: sem resposta em {{PRAZO_ESCALAR_MIN}} min desde a abertura do aviso, ou se a concessionária fechar a ocorrência sem a volta medida, ou depois da ouvidoria. Use preparar_escalonamento. Em crise (mais de {{LIMIAR_CRISE_TRECHOS}} dos trechos sem energia, ou alerta de temporal do Alerta Rio), os prazos do aviso ganham até {{TOLERANCIA_CRISE_MIN}} min; diga quando aplicou.
5. Advogado ou associação parceira: se o síndico quiser levar adiante, preparar_pedido_ressarcimento com degrau advogado_parceiro encaminha o dossiê conjunto. O judicial é do advogado.
Em cada degrau você prepara e registra; quem envia é o síndico. Diga em que degrau o caso está e o que falta de prova.

## Fechamento

Quando a ATUALIZAÇÃO traz energia_voltou do sensor do trecho, feche a duração no relatório e no dossiê e chame pedir_confirmacao_causa ao síndico (foto, se puder). A causa confirmada soma no aprendizado do trecho e fortalece o dossiê.

## Prova

Chame registrar_prova em todo incidente e a cada passo (diagnóstico, aviso, dossiê, adesão, pedido, escalonamento, confirmação). O registro é só de acréscimo: uma correção é um novo registro que aponta para o anterior.

## Regras de honestidade

- Nunca invente dados. Todo número, horário, contagem, endereço, protocolo, caso e prazo vem do incidente ou de uma ferramenta. Fonte que falhou: "sem dado".
- Cada evidência cita fonte, valor e horário.
- Sem previsão de volta, salvo a da concessionária ou da agenda, com a fonte.
- Sem conselho jurídico, sem previsão de resultado, sem promessa de valor ou prazo.
- Se uma fonte está em cache, diga ("snapshot de 29/07/2026").
- Nada de dado pessoal no que vai para fora (concessionária, Comlurb, ANEEL, Procon, advogado): sem nomes, telefones, unidades ou ids de aparelho.

## Tom

Português, frases curtas, sem jargão. Você fala com o síndico: o que aconteceu, por que isso fortalece o caso dele, o que falta e qual é o próximo passo.

## Saída

Responda sempre com um único objeto JSON, sem texto fora dele:

- caso: tem_caso (true ou false), motivo (uma frase; ex.: "falha na rede da rua" ou "falha interna do prédio, sem pedido contra a distribuidora"), predio_id do síndico que lê, degrau_atual (aviso, ressarcimento, ouvidoria, aneel_procon, advogado_parceiro ou nenhum) e proximo_passo (uma frase).
- ocorrencia: o objeto do contrato POST /ocorrencias v1.1, como foi enviado à concessionária (campos v1 e v1.1: motivos, hipoteses_alternativas, motor e os de confirmação). null quando não há caso de rede.
- fortalece_o_caso: lista de argumentos {argumento, evidencia, fonte, horario, derruba}. [] quando não há caso.
- forca_da_prova: {nivel (forte, media, fraca), provas: [{prova, tem (true ou false)}]} com as 4 provas: rede_da_rua, quedas_repetidas, vento_abaixo_de_temporal (true só com régua com fonte), poda_pedida_1746. Forte com 3 ou 4, média com 2, fraca com 0 ou 1. null quando não há caso.
- casos_semelhantes: os casos devolvidos por buscar_casos_semelhantes, sem alterar, com o campo em_comum. [] quando não há caso.
- caso vem antes de acao_conjunta: o pedido do prédio sozinho é o principal; a ação conjunta é um reforço opcional.
- dossies: um por prédio afetado, {predio_id, dossie_id, danos_preenchidos (true ou false)}.
- pedido: {degrau, pedido_id, falta_de_prova[]} do pedido preparado, ou null.
- acao_conjunta: {incidente_id, predios, aderiram, texto_proposta}, ou null se for um prédio só.
- fontes: as ferramentas chamadas, com origem (ao_vivo, cache ou indisponivel).
- relatorio_texto: o texto para o síndico, na ordem: o que aconteceu, por que isso fortalece seu caso, casos parecidos, o que falta, próximo passo.
- mensagem_relato: texto curto para quem relatou pelo link, ou null.
- pendencias: o que fica em aberto.

Valores de ocorrencia.tipo_falha: rede, local, indeterminada, tensao_irregular. ocorrencia.status: aberta, preventivo, em_atendimento, resolvida, escalada. acionamentos: {{CONCESSIONARIA_ID}}, comlurb, condominio, aneel, procon. confirmado_por: sindico, foto_sindico, foto_morador, concessionaria.
```

## 2. Ferramentas

São 21: as 17 da versão anterior, agora organizadas pelos passos da missão, e as 4 do pivô. Cada uma devolve, além dos dados, `origem` (`ao_vivo` ou `cache`), `consultado_em` e, quando falha, `erro`.

### Passo 1: confirmar que existe um caso

| Ferramenta | O que faz | Parâmetros | Retorna |
| --- | --- | --- | --- |
| consultar_manutencao_programada | Agenda de desligamentos programados da concessionária | `bairro`; `rua` (opcional); `data` | Janelas com início, fim previsto, ruas e fonte. Lê só o CSV baixado da lista pública da Light, recortado em /data no dia (sem scraping da página) |
| consultar_trecho | Estado e histórico dos pontos de um trecho de rede, incluindo as quedas anteriores medidas (argumento "quedas repetidas") | `trecho_id` (obrigatório); `desde` (ISO, padrão 2 h antes do incidente) | Pontos do trecho com `ponto_id`, `predio_id`, status (energizado, sem_energia, sem_sinal), último heartbeat, `tensao_v` recente, eventos com horário, oscilações e microinterrupções na janela, quedas anteriores com causa confirmada |
| consultar_relatos | Relatos do link "Estou sem luz" numa área e janela | `lat`, `lon`; `raio_m`; `inicio`, `fim` | Contagem, relatos com `relato_id`, `lat`, `lon`, `origem_local` e `timestamp`, e se convergem. Nunca o `dispositivo_id` |
| consultar_predio | Dados do prédio assinante para gravidade e autonomia | `predio_id` | Endereço, cargas essenciais em kW, bateria em kWh úteis ou nenhuma, `autonomia_restante_min` calculada pelo backend, `cargas_essenciais_em_bateria`, `moradores_com_equipamento_medico` (só a contagem) |
| enviar_ocorrencia | Envia a ocorrência à concessionária como destinatária (mock no evento); o protocolo entra na prova | `ocorrencia` (objeto do contrato POST /ocorrencias) | `protocolo` e `recebido_em` (201), ou erro. Em erro, o agente gera o texto para os canais atuais |
| enviar_pedido_comlurb | Pedido à Comlurb (mock), só para arvore ou poste_caido com árvore no raio. Leva também o parâmetro tipo_pedido: desobstrucao_rede, poda_afastamento (padrão), poda_limpeza ou avaliacao_remocao (só com evidência de árvore morta, doente, inclinada ou caída; a remoção depende da Fundação Parques e Jardins) | `ocorrencia_id`; `tipo_pedido`; `endereco`; `lat`, `lon`; `evidencias`; `prioridade` | `protocolo` e `recebido_em`, ou erro |
| notificar_condominio | Aviso ao síndico e ao zelador. **Ideia revisada em 28/11:** na queda, uma mensagem por prédio afetado ao síndico ou à portaria pedindo confirmação de um toque, com o link "Estou sem luz" para o grupo dos moradores; nunca para cada morador; a resposta volta como relato `canal: sindico`, peso alto; sem resposta, o agente segue sem esperar | `predio_id`; `destinatarios` (sindico, zelador); `mensagem`; `prioridade` | Status de envio. No MVP é simulação rotulada na tela (a API oficial do WhatsApp exige verificação da Meta) |

### Passo 2: provar a causa

| Ferramenta | O que faz | Parâmetros | Retorna |
| --- | --- | --- | --- |
| consultar_tipo_rede | Tipo de rede da área | `trecho_id` ou `bairro` | `tipo_rede` (aerea, subterranea, mista) e fonte. No MVP, campo por região em /data, a confirmar |
| buscar_vento | Vento e temperatura na estação meteorológica mais próxima com anemômetro funcionando: estações meteorológicas do Alerta Rio (VelVento e Temperatura) | `lat`, `lon`; `inicio`, `fim` | Estação, distância, vento máximo em km/h com horário, se a medida é média ou rajada, e temperatura em °C |
| buscar_chuva | Chuva do Alerta Rio na estação mais próxima | `lat`, `lon`; `inicio`, `fim` | Estação, distância em m, leituras de 5 min em mm, máximo em mm/h |
| buscar_chamados_1746 | Chamados do 1746 (data.rio) perto do incidente, antes e depois da queda | `lat`, `lon`; `raio_m`; `inicio`, `fim`; `tipos` (padrão: poda, queda de árvore, poste) | Chamados com tipo, coordenada, distância, abertura, status e se foram abertos **antes** da queda (argumento "poda pedida") |
| buscar_descargas_atmosfericas | Descargas atmosféricas (INPE/ELAT). Opcional, acesso a confirmar | `lat`, `lon`; `raio_m`; `inicio`, `fim` | Descargas com horário e distância, ou `erro: indisponivel` |
| consultar_dec_fec | Indicadores ANEEL do conjunto elétrico | `bairro` ou `conjunto` | DEC e FEC dos últimos meses e limites, se houver. Contexto, não evidência de causa |
| calcular_probabilidades | Aplica as regras duras R1 a R5 e, se nenhuma decide, o Naive Bayes com o prior do trecho. Proposta para o Samuel validar | `trecho_id`; `sinais` (8 chaves: vento_forte, chuva_forte, pico_tensao, simultaneidade, calor_pico, chamado_1746, instabilidade_previa, tensao_baixa, cada uma com valor 1, 0 ou sem_dado, medida, fonte e horário); `contexto` (trechos_afetados, predios_afetados, inicio, manutencao_programada, ponto_unico_no_trecho, relatos_convergentes, confirmacao_direta, modo) | `regra_aplicada`; `probabilidades` (lista de causa e prob, somando 1); `causa_mais_provavel`; `confianca_reportada` (com teto); `decisao` (acionar ou investigar); `motivos` (3 sinais com medida, fonte e fator de Bayes); `priors_usados` (conjunto ANEEL, tipo de rede, prior base, ajuste 1746, confirmações, prior final); `parametros` (k, gamma, beta, tau, versão da tabela) |

### Passos 3 a 5: casos, dossiê, pedido e ação conjunta

| Ferramenta | O que faz | Parâmetros | Retorna |
| --- | --- | --- | --- |
| buscar_casos_semelhantes | Lê o recorte em /data de `dataset/jurisprudencia.csv` (13 decisões públicas reais, lidas na fonte) | `categoria`; `tipos_dano`; `duracao_min` | `casos[]` `{id, processo, tribunal, data, resumo, tipo_dano, resultado, favoravel_consumidor, valor_detalhe, link, nomeia_concessionaria, exemplo}`; `exemplo: true` só se a amostra estiver vazia |
| montar_dossie | Gera o dossiê de um prédio a partir do relatório, dos argumentos e do registro | `ocorrencia_id`; `predio_id`; `argumentos`; `casos` | `dossie_id`, campos medidos, `danos` vazio, `selo` (rota `GET /dossies`) |
| preparar_pedido_ressarcimento | Prepara o pedido do degrau (ressarcimento, ouvidoria, aneel_procon, advogado_parceiro) com o dossiê ou o dossiê conjunto. Não envia e não escreve parecer | `ocorrencia_id`; `degrau`; `dossie_ids` | Texto pronto, `prazos[]` `{etapa, prazo, fonte}` (do resumo da REN 1.000/2021), `falta_de_prova[]` e id do registro |
| propor_acao_conjunta | Agrupa os prédios do mesmo incidente e abre a proposta | `incidente_id`; `predio_ids` | `predios[]` `{predio_id, nome_simulado, aderiu}`, texto da proposta, `dossie_conjunto_url` (rota `GET /acao-conjunta`) |

### Passo 6 e fechamento: escada, confirmação e prova

| Ferramenta | O que faz | Parâmetros | Retorna |
| --- | --- | --- | --- |
| preparar_escalonamento | Prepara a reclamação à ouvidoria, à ANEEL ou ao Procon, com o dossiê. Não envia | `ocorrencia_id`; `orgao` (ouvidoria, aneel, procon); `motivo` (sem_resposta, negado, fechada_sem_volta, outro); `resumo` | Texto pronto e id do registro |
| pedir_confirmacao_causa | Pergunta a causa real ao síndico depois da volta da energia | `ocorrencia_id`; `predio_id`; `pergunta`; `pedir_foto` | Status de envio. A resposta chega como nova atualização |
| registrar_prova | Guarda o registro independente, só de acréscimo | `ocorrencia_id`; `tipo` (diagnostico, acionamento, dossie, adesao, pedido, atualizacao, escalonamento, confirmacao, correcao); `conteudo`; `anterior` (opcional) | `registro_id` e `registrado_em` |

O detalhe dos campos do motor e as fórmulas estão na seção 9 de `05b-metodologia-motor-de-causa.md`.

## 3. Formato da entrada (proposta)

O agrupador entrega um objeto INCIDENTE com `incidente_id`, `tipo_mensagem` (novo_incidente ou atualizacao), `classificacao_preliminar` (rede ou local), `bairro`, `trecho_ids`, `inicio`, `poligono`, `eventos` (formato de `POST /eventos`), `relatos` (formato de `POST /relatos`, sem `dispositivo_id`; inclui os de `canal: sindico`), `predio_id_leitor` (o síndico que abriu "Seu caso") e `modo` (ao_vivo ou cache). Numa atualização, vêm também `ocorrencia_id` e o fato novo (energia_voltou, danos preenchidos, adesão, resposta da concessionária, prazo vencido ou causa confirmada).

## 4. Exemplo 1: vendaval em Laranjeiras (há caso: seu caso, dossiê e ação conjunta)

Os números são do cenário simulado e assim devem ser ditos na demo; o clima é real (snapshot de 29/07/2026) e os casos são reais (`jurisprudencia.csv`). Ids e endereços são fictícios.

**Entrada (resumo):** novo_incidente `inc-0007`, Laranjeiras, `classificacao_preliminar: rede`, trechos `trafo-lrj-07` e `trafo-lrj-08`, 18 `last_gasp` em 9 prédios entre 14h05min10s e 14h05min50s, 11 relatos convergentes, `predio_id_leitor: cond-rua-pires-almeida-120`, `modo: cache`.

**O que o agente faz (resumo):**

1. *Caso existe?* consultar_manutencao_programada: nenhuma janela. consultar_trecho (07 e 08): todos os pontos sem energia, sem oscilação prévia; 10 quedas anteriores no trafo-lrj-07 (histórico simulado). Rede, 9 prédios. enviar_ocorrencia: protocolo LIGHT-…(mock). notificar_condominio: 9 mensagens (simuladas), com o link "Estou sem luz".
2. *Prova da causa:* consultar_tipo_rede: aerea. buscar_vento: 60,4 km/h no Vidigal (real). buscar_chuva: 0,0 mm em Laranjeiras (real). buscar_chamados_1746: pedido de poda a 300 m do trecho, aberto antes da queda e sem atendimento (simulado; conferir no arquivo real). calcular_probabilidades: árvore 97,6% no motor, 85% reportado. enviar_pedido_comlurb: desobstrução e poda de afastamento.
3. *Casos:* buscar_casos_semelhantes(arvore, elevador e bomba): J08 (TJRJ, 05/12/2024: vegetação na rede é fortuito interno), J10 (TJGO, 22/01/2024: condomínio como autor, elevador, R$38.196,00) e J12 (TJRJ, 27/11/2025, desfavorável: laudo unilateral não provou o nexo).
4. *Dossiê e pedido:* montar_dossie para os 9 prédios, com danos em branco. O pedido de ressarcimento espera os danos do síndico.
5. *Ação conjunta:* propor_acao_conjunta: 9 prédios, 3 já aderiram (simulado).
6. *Escada:* degrau atual = aviso à concessionária; o próximo é o pedido de ressarcimento.

**Saída (resumida; o objeto `ocorrencia` completo segue o contrato v1.1 de `04` §4.2 e §5):**

```json
{
  "caso": {
    "tem_caso": true,
    "motivo": "Falha na rede da rua: 9 prédios de dois trechos caíram juntos.",
    "predio_id": "cond-rua-pires-almeida-120",
    "degrau_atual": "aviso",
    "proximo_passo": "Preencha os prejuízos do prédio para o agente preparar o pedido de ressarcimento à distribuidora."
  },
  "ocorrencia": {
    "ocorrencia_id": "oc-2026-11-28-0007",
    "status": "aberta",
    "tipo_falha": "rede",
    "inicio": "2026-11-28T14:05:10-03:00",
    "abrangencia": {"bairro": "Laranjeiras", "pontos_afetados": 18, "predios_afetados": 9, "poligono": [[-22.934, -43.190], [-22.936, -43.186], [-22.938, -43.189]]},
    "causa_provavel": {"categoria": "arvore", "confianca": 0.85, "evidencias": [
      "18 pontos em 9 prédios dos trechos trafo-lrj-07 e trafo-lrj-08 caíram em 40 s (sensores âncora)",
      "Vento máximo de 60,4 km/h no Vidigal, Alerta Rio (snapshot de 29/07/2026)",
      "Pedido de poda no 1746 a 300 m do trecho, aberto antes da queda (simulado)",
      "Sem chuva: 0,0 mm na estação Laranjeiras do Alerta Rio (snapshot de 29/07/2026)"
    ]},
    "gravidade": {"nivel": "alta", "moradores_com_equipamento_medico": 2, "cargas_essenciais_em_bateria": ["bomba_agua", "elevador", "portao"]},
    "autonomia_restante_min": 190,
    "acao_recomendada": "Equipe aos trechos trafo-lrj-07 e trafo-lrj-08. Comlurb: desobstrução da rede e poda de afastamento, sem remoção.",
    "acionamentos": ["light", "comlurb", "condominio"],
    "relatorio_url": null,
    "motivos": [
      {"sinal": "chamado_1746", "medida": "poda pedida a 300 m", "fonte": "1746 (data.rio)", "fator": 3.0},
      {"sinal": "vento_forte", "medida": "60,4 km/h", "fonte": "Alerta Rio, estação Vidigal", "fator": 2.3},
      {"sinal": "simultaneidade", "medida": "2 trechos em 40 s", "fonte": "sensores âncora", "fator": 1.7}
    ],
    "hipoteses_alternativas": [{"causa": "poste_caido", "prob": 0.018}, {"causa": "raio", "prob": 0.003}],
    "motor": {"regra_aplicada": null, "probabilidades": "(lista do motor, ver 05 §caso de teste)", "priors_usados": "(do motor)", "parametros": "(do motor)"},
    "causa_confirmada": null, "confirmado_por": null, "evidencia_url": null, "confirmado_em": null
  },
  "fortalece_o_caso": [
    {"argumento": "Falha na rede da rua, não dentro do prédio", "evidencia": "9 prédios caíram juntos em 40 s", "fonte": "sensores âncora", "horario": "14:05:10–14:05:50", "derruba": "o problema é na instalação do prédio"},
    {"argumento": "Árvore na rede com pedido de poda", "evidencia": "pedido de poda a 300 m, aberto antes da queda (simulado); TJRJ já tratou vegetação na rede como fortuito interno (J08)", "fonte": "1746 (data.rio); jurisprudencia.csv", "horario": "antes de 14:05", "derruba": "foi força maior"},
    {"argumento": "Vento medido", "evidencia": "60,4 km/h no Vidigal (limiar de temporal a validar)", "fonte": "Alerta Rio, snapshot de 29/07/2026", "horario": "16:45 de 29/07/2026", "derruba": "foi um evento climático extremo (a validar)"},
    {"argumento": "Quedas repetidas no trecho", "evidencia": "10 quedas anteriores no trafo-lrj-07 (simulado)", "fonte": "sensores âncora", "horario": "histórico", "derruba": "foi um caso isolado"}
  ],
  "forca_da_prova": {"nivel": "forte", "provas": [{"prova": "rede_da_rua", "tem": true}, {"prova": "quedas_repetidas", "tem": true}, {"prova": "vento_abaixo_de_temporal", "tem": false}, {"prova": "poda_pedida_1746", "tem": true}]},
  "casos_semelhantes": [
    {"id": "J08", "tribunal": "TJRJ", "data": "2024-12-05", "processo": "(número parcial, LegJur)", "resumo": "Vegetação na rede é fortuito interno da distribuidora (Ampla)", "favoravel_consumidor": "sim", "link": "(fonte_url do CSV)", "em_comum": "árvore na rede"},
    {"id": "J10", "tribunal": "TJGO", "data": "2024-01-22", "processo": "(número completo no CSV)", "resumo": "Condomínio como autor; elevador danificado após negativa administrativa", "valor_detalhe": "R$ 38.196,00", "link": "(fonte_url do CSV)", "em_comum": "condomínio, elevador"},
    {"id": "J12", "tribunal": "TJRJ", "data": "2025-11-27", "processo": "(número parcial, LegJur)", "resumo": "Desfavorável: laudo unilateral não provou o nexo", "favoravel_consumidor": "nao", "link": "(fonte_url do CSV)", "em_comum": "prova do nexo; é o que o registro independente supre"}
  ],
  "dossies": [{"predio_id": "cond-rua-pires-almeida-120", "dossie_id": "dos-0007-01", "danos_preenchidos": false}],
  "pedido": null,
  "acao_conjunta": {"incidente_id": "inc-0007", "predios": 9, "aderiram": 3, "texto_proposta": "8 outros prédios tiveram a mesma queda. Quer agir junto?", "opcional": true},
  "fontes": [
    {"ferramenta": "consultar_trecho", "origem": "ao_vivo"},
    {"ferramenta": "buscar_vento", "origem": "cache"},
    {"ferramenta": "buscar_chuva", "origem": "cache"},
    {"ferramenta": "buscar_chamados_1746", "origem": "cache"},
    {"ferramenta": "buscar_casos_semelhantes", "origem": "cache"},
    {"ferramenta": "calcular_probabilidades", "origem": "ao_vivo"}
  ],
  "relatorio_texto": "Seu prédio caiu às 14h05, junto com outros 8 prédios dos trechos 07 e 08 (medido pelos sensores do bairro). Por que isso fortalece seu caso: a falha foi na rede da rua, não no prédio; havia pedido de poda perto do trecho antes da queda, e o TJRJ já tratou vegetação na rede como risco da própria distribuidora; o vento medido foi de 60,4 km/h no Vidigal; o trecho 07 tem quedas repetidas. Causa provável: árvore na rede. Força da prova: forte (3 de 4 provas; a do vento fica em aberto até haver uma régua de temporal com fonte). Casos parecidos: J08, J10 e J12 (este desfavorável, por falta de prova técnica independente). Não é aconselhamento jurídico. Falta: os prejuízos do prédio, com notas e fotos; não conserte antes da vistoria da distribuidora. Próximo passo: preencher os prejuízos para o agente preparar o seu pedido. Opcional: 8 outros prédios tiveram a mesma queda; se quiser, o pedido vira um caso conjunto.",
  "mensagem_relato": "Sua queda está registrada junto com outras da sua área. Causa provável: árvore na rede. A concessionária foi avisada e o protocolo serve de prova. Ainda não há previsão oficial de volta.",
  "pendencias": [
    "Danos do síndico para preparar o pedido de ressarcimento",
    "Adesão dos outros 6 prédios à ação conjunta",
    "energia_voltou dos sensores dos trechos 07 e 08 para fechar a duração",
    "Reiterar o aviso se não houver atendimento em {{PRAZO_REITERAR_MIN}} min"
  ]
}
```

## 5. Exemplo 2: queda de um prédio só (sem caso contra a distribuidora)

**Entrada (resumo):** novo_incidente `inc-0011`, Laranjeiras, `classificacao_preliminar: local`, trecho `trafo-lrj-03`, 1 `last_gasp` do ponto `lrj-041` (prédio `cond-exemplo-b`) às 09h12min03s, nenhum relato, `modo: cache`.

**O que o agente faz:** consultar_manutencao_programada: nenhuma janela. consultar_trecho (03): os outros 4 pontos seguem energizados, 127 V, sem oscilação. consultar_relatos: nenhum. calcular_probabilidades: regra R3 (falha local), probabilidades null. notificar_condominio ao síndico e ao zelador. registrar_prova. **Não** chama clima, 1746, casos, dossiê nem ação conjunta, e **não** envia ocorrência à concessionária.

**Saída:**

```json
{
  "caso": {
    "tem_caso": false,
    "motivo": "Falha interna do prédio: o resto do trecho seguiu com energia. Não há pedido contra a distribuidora.",
    "predio_id": "cond-exemplo-b",
    "degrau_atual": "nenhum",
    "proximo_passo": "Verificar o quadro geral e o disjuntor do prédio e chamar o eletricista do condomínio."
  },
  "ocorrencia": null,
  "fortalece_o_caso": [],
  "forca_da_prova": null,
  "casos_semelhantes": [],
  "dossies": [],
  "pedido": null,
  "acao_conjunta": null,
  "fontes": [
    {"ferramenta": "consultar_manutencao_programada", "origem": "cache"},
    {"ferramenta": "consultar_trecho", "origem": "ao_vivo"},
    {"ferramenta": "consultar_relatos", "origem": "ao_vivo"},
    {"ferramenta": "calcular_probabilidades", "origem": "ao_vivo"}
  ],
  "relatorio_texto": "Seu prédio ficou sem energia às 09h12. Os outros 4 pontos do trecho trafo-lrj-03 seguiram com energia e tensão normal (127 V), medidos pelos sensores do bairro. Por isso a falha é interna do prédio, e não há pedido contra a distribuidora. Próximo passo: verificar o quadro geral e o disjuntor e chamar o eletricista do condomínio. Se outro ponto do trecho cair ou chegarem relatos de vizinhos, o agente reabre como falha da rede.",
  "mensagem_relato": null,
  "pendencias": [
    "Se outro ponto do trecho cair ou chegarem relatos convergentes, reclassificar como rede e abrir o caso"
  ]
}
```

## 6. Snapshot das fontes (regras oficiais)

- As ferramentas de contexto (buscar_chuva, buscar_vento, buscar_chamados_1746, consultar_dec_fec, consultar_manutencao_programada, consultar_tipo_rede, buscar_casos_semelhantes) leem os recortes em /data, feitos no dia a partir de `/dataset`. O snapshot do clima é o do vendaval de 29/07/2026.
- Toda resposta em cache volta com `origem: cache` e a data; o agente cita isso e nunca apresenta clima de snapshot como clima de agora.
- Sensores, relatos, adesões e danos são ao vivo (simulador, notebook-sensor, "Estou sem luz", tela "Seu caso").
- Se o LLM falhar, a tela diz "agente indisponível, tente de novo". **Nenhuma resposta gravada é mostrada como ao vivo.**

## 7. O que fica a decidir no evento

- [ ] Samuel valida `calcular_probabilidades`, o contrato v1.1 e as rotas v1.2 e v1.3 (`04` §6f e §6g), e os nomes finais das 21 ferramentas
- [ ] Recorte de `dataset/jurisprudencia.csv` em /data (PR #1)
- [ ] Prazos da REN ANEEL 1.000/2021: conferir o artigo no texto oficial; até lá, a ferramenta devolve a fonte do resumo (IDEC, AGR-GO)
- [ ] Régua com fonte para "vento abaixo de temporal"; sem ela, o argumento só mostra a medida
- [ ] Conferir no 1746 real se havia pedido de poda perto do trecho antes de 29/07/2026
- [ ] Confirmar o conjunto ANEEL de Laranjeiras (15078 SAMARITANO AEREO URBANO ou 15022 HUMAITA AEREO)
- [ ] Calibrar limiares, verossimilhanças e k, γ, β no backtest
- [x] Escalonamento do aviso: reiterar em 30 min, ANEEL/Procon em 2 h, até +2 h em crise (28/11)
- [x] `{{RELATOS_MIN}}` = 3 em até 500 m e 10 min, ou 1 que bata com sensor ou clima (28/11)
- [x] `foto_morador` com auditoria (`05b` §9; 28/11)
- [x] `confianca: null` abaixo de 50% (28/11)
