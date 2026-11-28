# 11 · Pitch e perguntas da banca

**Para quem é este arquivo:** o time e o Claude que ajudar a ajustar o deck **depois do code freeze (16h30)**. Regra oficial: os 5 finalistas apresentam às **18h30**, em **6 minutos cravados**, mais perguntas. Pesos da banca: Impacto 30, Fluxo agêntico 20, Produto 15, Engenharia 15, Ideia 10, Apresentação 10; empate vai para Impacto. Por isso o usuário com nome (o síndico) e o agente decidindo os passos ganham tempo de palco.

Deck: o deck do time (link privado, fora do repositório; 11 slides, visual escuro com âmbar #FFB627 e ciano #4CC9F0). Editar esse deck, não criar outro. Tempo: 6 minutos cravados (regra oficial).

## Regras de palco

- Sem "fase 1" e "fase 2". Mostrar o que funciona hoje e fechar com a visão.
- Tudo o que é simulado é dito como simulado: sensores, quedas, protocolo, chamado 1746 a 300 m, histórico de confirmações.
- Dados reais da demo: vento de 60,4 km/h no Vidigal e 0,0 mm de chuva, Alerta Rio, 29/07/2026. **Não citar o INMET.**
- A concessionária é destinatária: o aviso é mock rotulado e o protocolo entra na prova.
- Casos semelhantes: são reais, com link; dizer "decisões públicas", nunca "a Light perdeu" (só J01 e J13 nomeiam a Light). Os prazos da ANEEL vêm de resumo do IDEC (grupo B).
- Não prometer previsão de volta; não prometer valor de ressarcimento.
- Masset é "um canal possível", não parceira.

## Correções pendentes no deck (fazer depois do freeze)

| Slide | O que está | Corrigir para |
|---|---|---|
| Todos | BREU | Nome decidido pelo time em 28/11 |
| solucao | "ANEEL, 1746, Alerta Rio e INMET" | "ANEEL, 1746 e Alerta Rio" |
| backtest | Rodapé "Dados: Alerta Rio, INMET, 1746" | "Dados: Alerta Rio, 1746, ANEEL" |
| backtest | "Agente apontou [__] · [__]%" | Resultado real, ou "rodando no evento" |
| demo | Terminal com "árvore sobre a rede · 72%" e "rajada de vento + chamados" | "árvore sobre a rede · força da prova: forte" e "vento de 60,4 km/h + chamado 1746 a 300 m · sem chuva" |
| demo (notas) | Passo 1 "Prevenção: mapa de risco… modelador" e "ESP32" | Tirar: prevenção não foi construída; o sensor do palco é o notebook |
| voz | "recebe a causa provável, a previsão de volta e o caminho do ressarcimento" | "recebe a causa provável, o protocolo e o caminho do ressarcimento" |
| negocio | "Sensor de R$100 a R$500 por prédio e R$50 a R$200 por mês" | "De R$100 a R$300 por mês, pela faixa de consumo da área comum e pela estrutura de internet; sensor em comodato; no prédio entrevistado, R$100 (~2% da conta de luz); piloto grátis de 3 meses (estimativas)" |
| negocio (roadmap) | Sem add-on | Uma linha: "O mesmo sensor, com um alicate a mais, também audita a conta" (add-on Medição, roadmap, sem preço) |
| negocio | Sem canal | Acrescentar "via administradoras; advogados e associações parceiros recebem casos com prova; seguradoras como canal possível no roadmap" |
| (todos) | Centro de operações, "API para a concessionária", concessionária como cliente | Tirar: a concessionária é destinatária (pivô) |
| (novo) | Não há slide do produto completo | Depois da demo: "O que vocês viram funcionando é o núcleo. Aqui está o produto completo." + o mapa de `00-escopo-completo.md` resumido (Construído / Mostrado / Documentado) |
| (novo) | Não há slide "Como construímos" | Uma linha: código escrito no dia com Claude Code a partir da especificação; o que veio pronto está declarado no README |
| (novo) | Não há slide de mercado | Slide TAM/SAM/SOM do Cenário 1 (condomínios via administradoras): R$393 mi / R$41 mi / R$480 mil, "estimativa"; parceiros jurídicos e seguradoras como upside sem número (ver `10`) |
| time | Samuel "Simulador, agente, APIs" | Ichiro: PO/PM, agente e integração. Plácido: dados, backtest e números. Samuel: back e motor de causa. Luiz: front |
| sindico | Citação e números em branco | Manter os cartões com o texto "preencher após entrevista"; o Ichiro faz a entrevista e preenche (nunca estimar) |
| frentes | Prevenção como lista | Manter, mas dizer "visão" na fala |

## Roteiro de 6 minutos (cravados) · versão do pivô (28/11, 11h50)

A demo roda **no deploy público**, ao vivo. Frase-tese: **"Um prédio sozinho não consegue provar nada. Nove prédios com a mesma prova medida conseguem."**

| Tempo | Quem | Tela | Fala |
|---|---|---|---|
| 0:00–0:40 | Ichiro | Problema + usuário | "Em julho, um vendaval deixou 1,1 milhão de clientes da Light sem luz. [Nome do síndico, com autorização] é síndico em Laranjeiras: [como resolve hoje] e [quanto custa]. Bomba, elevador e portão queimados quase nunca são ressarcidos, porque falta prova e falta fôlego." (preencher após a entrevista; nunca estimar) |
| 0:40–1:00 | Ichiro | Solução | "O BREU é um registro independente da energia para o condomínio. Um sensor no prédio mede a queda; um agente transforma isso em prova e junta os prédios atingidos." |
| 1:00–2:15 | Luiz na tela, Ichiro narra | Mapa no deploy; tirar o carregador; "Estou sem luz" no celular; mensagem simulada ao síndico | "O sensor mede na hora. O síndico confirma com um toque e repassa o link. Agora o agente trabalha, ao vivo." |
| 2:15–2:50 | Samuel | Raciocínio do agente e "Por que isso fortalece seu caso" | "Agenda, trechos juntos, vento de 60,4 km/h no Vidigal, chamado de árvore: árvore na rede, força da prova forte, com as fontes. E isso importa para o caso: o tribunal do Rio já tratou vegetação na rede como risco da própria distribuidora, não como força maior. Se fosse só este prédio, o agente diria: é interno, chame o eletricista. O protocolo vai para a concessionária e entra na prova." |
| 2:50–3:50 | Luiz e Ichiro | **Dossiê** e **Ação conjunta** | "Para cada prédio, o dossiê do prejuízo: hora, duração, causa, protocolo, e o síndico lista os danos. O agente acha casos parecidos e vê que 9 prédios caíram na mesma queda: agir juntos? Um toque e o dossiê vira conjunto." |
| 3:50–4:20 | Ichiro | Escada | "Primeiro o caminho administrativo: pedido de ressarcimento, ouvidoria, ANEEL, Procon. Se não resolver, o dossiê conjunto vai para um advogado ou associação parceira. Nós não somos advogados: entregamos a prova." |
| 4:20–5:10 | Plácido | Negócio e mercado | "Quem paga é o condomínio, via administradora: de R$100 a R$300 por mês, conforme o consumo da área comum; R$100 no prédio que entrevistamos, cerca de 2% da conta de luz. Parceiros jurídicos recebem casos com prova pronta. Outras concessionárias, com menos controle regulatório, são roadmap; hoje defendemos a prova e a ação conjunta." (TAM/SAM/SOM como estimativa) |
| 5:10–5:40 | Ichiro | Como construímos | "Tudo isso foi escrito hoje, com IA, a partir da especificação declarada em 'O que veio pronto'." |
| 5:40–6:00 | Ichiro | Fechamento | "Um prédio sozinho não consegue provar nada. Nove prédios com a mesma prova medida conseguem. Começamos por Laranjeiras." |

Se passar de 6:00, corta-se primeiro "Como construímos" (vira uma frase), depois o mercado (só o SOM).

## Perguntas prováveis da banca (resposta curta primeiro)

- **Isso é advocacia? (Ichiro)** Não. Medimos, organizamos a prova e preparamos os pedidos administrativos, que o síndico envia. O judicial é do advogado ou da associação parceira; não damos conselho jurídico nem captamos cliente.
- **Os casos semelhantes são reais? (Plácido)** Sim: 13 decisões públicas, lidas uma a uma na fonte, com link. Limites ditos na hora: a maioria tem o número parcial (a fonte gratuita mascara), só duas nomeiam a Light, não há STJ verificado. O agente aponta semelhança; não prevê resultado.
- **Para o síndico, importa por que a luz caiu? (Ichiro)** Importa para o caso. A distribuidora alega força maior; árvore na rede, poda pedida no 1746 e quedas repetidas no trecho mostram risco da própria atividade. E o motor filtra o que não tem pedido: se só um prédio caiu, é interno, e o agente não abre reclamação.
- **Por que não vender para a Light? (Ichiro)** Porque o prejuízo é do condomínio, e é ele quem precisa da prova. A Light vira destinatária da reclamação; outras concessionárias são roadmap.

- **Quem paga? (Plácido)** O condomínio, via administradoras, pelo monitoramento e pela prova para ressarcimento. De R$100 a R$300 por mês, pela faixa de consumo da área comum (R$100 / R$130 / R$160) mais adicionais de 4G e sensores extras, com sensor em comodato e piloto grátis de 3 meses (estimativas, validando com síndicos). Seguradoras são canal possível no roadmap, sem número. Sem taxa de sucesso sobre o ressarcimento (regras da OAB).
- **E se a internet cai junto com a luz? (Samuel)** O sensor mede a queda no prédio em milissegundos e guarda o horário com hash. Em prédio com portaria remota, a internet costuma ficar no nobreak; onde não fica, o sensor leva chip de celular, e é por isso que esses prédios pagam R$20 a mais.
- **Quanto custa atender um prédio? (Plácido)** Em torno de R$15 a R$25 por mês, entre sensor amortizado, chip quando precisa e o agente rodando nas quedas (estimativa). A assinatura começa em R$100.
- **E a seguradora? (Plácido)** O seguro condominial costuma cobrir dano elétrico. Quando a seguradora paga, pode cobrar da distribuidora pelo direito de regresso (Lei 15.040/2024 art. 94; Súmula 188 do STF), mas precisa provar o nexo causal, porque não herda a inversão do ônus do CDC (STJ Tema 1282). Nosso dossiê serve aos dois lados: o condomínio recebe mais rápido e a seguradora recupera o que pagou. Hoje é modelo possível, roadmap, sem número de receita. Se apertarem: laudo unilateral já foi derrubado (J12) e o regresso vai só até o valor pago. Não é parecer jurídico.
- **Por que não falar direto com a Light? (Ichiro)** Porque o condomínio precisa de um registro que não dependa da concessionária. O aviso vai para ela e o protocolo fica guardado de forma independente; sem resposta, embasa ouvidoria, ANEEL e Procon. Funciona com qualquer distribuidora.
- **Os sensores existem? (Samuel)** Sim, peças de prateleira: ESP32 com ZMPT101B ou PZEM-004T: peças e plano 4G de R$100 a R$150; com bateria e caixa, cerca de R$250 por prédio (estimativa). No palco o notebook faz o papel do sensor e fala o mesmo contrato `POST /eventos`, então o sensor real se pluga sem mudar o back. Falta o `last_gasp` por LoRa ou 4G, porque o Wi-Fi cai junto com a luz.
- **Os dados são reais? (Plácido)** O contexto é real e público: ANEEL, 1746 e Alerta Rio. As quedas ao vivo são simuladas, porque não existe feed público de quedas; é esse o buraco que o produto preenche.
- **Como o agente chega na "força da prova"? (Samuel)** Na tela, contamos 4 provas (rede da rua, quedas repetidas, vento, poda pedida). Por trás, quem calcula é um motor estatístico, não o LLM: regras duras, Naive Bayes com prior por trecho vindo da ANEEL e do 1746, e contagens que aprendem com cada causa confirmada. Na tela não aparece porcentagem, só a "Força da prova" (Forte, Média ou Fraca). O motor deu 97,6% no caso de teste; esse número fica na metodologia.
- **E se o agente errar? (Samuel)** Abaixo de 50% ele diz "causa em investigação" e pede foto. A causa real é confirmada depois, em 3 níveis, e recalibra o trecho. Antes do uso real, ele passa pelo backtest.
- **Por que não mandar mensagem para todos os moradores? (Ichiro)** Porque o WhatsApp oficial cobra por conversa: mandamos uma só por prédio, para o síndico ou a portaria, que confirma com um toque e repassa o link "Estou sem luz" no grupo dos moradores. O síndico confirma a queda; o site recebe o volume. Se ele não responder, o sensor e os relatos seguem sozinhos. Hoje a mensagem é simulada; em produção, o síndico recebe isso no WhatsApp.
- **E relato falso? (Luiz)** Um relato por aparelho por ocorrência; um relato isolado não dispara nada. Só conta com 3 relatos convergentes ou batendo com sensor ou clima.
- **E a árvore? (Ichiro)** Desobstrução e poda de afastamento primeiro; remoção só com avaliação técnica. "Protegemos a rede e a arborização."
- **Como escala? (Ichiro)** Um sensor por prédio, não por apartamento; o relato não tem custo de hardware; a base começa com dados públicos; é agnóstico de concessionária.
- **O sensor mede o consumo do condomínio? (Samuel)** Hoje não; é o add-on "Medição", roadmap. "O mesmo sensor, com um alicate a mais, também audita a conta": TC (alicate de corrente) nas fases do quadro geral do condomínio e um chip de medição de energia junto do ESP32, para calcular o consumo em kWh; a instalação exige eletricista. Serve para contestar conta inconsistente e pedir a aferição do medidor à distribuidora. Limites: não tem certificação do INMETRO, então é evidência de apoio e não substitui o medidor da distribuidora em juízo; e cobre só o medidor do condomínio (áreas comuns), não os apartamentos. Sem preço.
- **Reserva: o morador ganha algo além do ressarcimento? (Ichiro)** A ANEEL obriga compensação automática na fatura acima dos limites de DIC, FIC e DMIC, e quase ninguém confere. O registro independente pode apontar quando ela faltou. É roadmap, só para resposta.

## O que levar para o pitch

Autorização do síndico para usar o nome e a frase, resultado do backtest, slide de TAM/SAM/SOM, slide de prevenção (visão), o deploy aberto numa aba e o vídeo (se houver) noutra como reserva, hotspot 4G e o notebook do palco com o carregador.
