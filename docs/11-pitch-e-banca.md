# 11 · Pitch e perguntas da banca

**Para quem é este arquivo:** o time e o Claude que ajudar a ajustar o deck **depois do code freeze (16h30)**. Regra oficial: os 5 finalistas apresentam às **18h30**, em **6 minutos cravados**, mais perguntas. Pesos da banca: Impacto 30, Fluxo agêntico 20, Produto 15, Engenharia 15, Ideia 10, Apresentação 10; empate vai para Impacto. Por isso o usuário com nome (o síndico) e o agente decidindo os passos ganham tempo de palco.

Deck: https://claude.ai/artifact/9RptzSWb69UWQwc4cNApN3 (11 slides, visual escuro com âmbar #FFB627 e ciano #4CC9F0). Editar esse deck, não criar outro. Tempo: 6 minutos cravados (regra oficial).

## Regras de palco

- Sem "fase 1" e "fase 2". Mostrar o que funciona hoje e fechar com a visão.
- Tudo o que é simulado é dito como simulado: sensores, quedas, protocolo, chamado 1746 a 300 m, histórico de confirmações.
- Dados reais da demo: vento de 60,4 km/h no Vidigal e 0,0 mm de chuva, Alerta Rio, 29/07/2026. **Não citar o INMET.**
- A API da concessionária é "a nossa proposta, mockada". Hoje o relatório sai pelos canais atuais.
- Não prometer previsão de volta; não prometer valor de ressarcimento.
- Masset é "um canal possível", não parceira.

## Correções pendentes no deck (fazer depois do freeze)

| Slide | O que está | Corrigir para |
|---|---|---|
| Todos | `[NOME]` | O nome que o time decidir no evento |
| solucao | "ANEEL, 1746, Alerta Rio e INMET" | "ANEEL, 1746 e Alerta Rio" |
| backtest | Rodapé "Dados: Alerta Rio, INMET, 1746" | "Dados: Alerta Rio, 1746, ANEEL" |
| backtest | "Agente apontou [__] · [__]%" | Resultado real, ou "rodando no evento" |
| demo | Terminal com "árvore sobre a rede · 72%" e "rajada de vento + chamados" | "árvore sobre a rede · 85%" e "vento de 60,4 km/h + chamado 1746 a 300 m · sem chuva" |
| demo (notas) | Passo 1 "Prevenção: mapa de risco… modelador" e "ESP32" | Tirar: prevenção não foi construída; o sensor do palco é o notebook |
| voz | "recebe a causa provável, a previsão de volta e o caminho do ressarcimento" | "recebe a causa provável, o protocolo e o caminho do ressarcimento" |
| negocio | "Sensor de R$100 a R$500 por prédio e R$50 a R$200 por mês" | "A partir de R$100 por mês em Laranjeiras, proporcional ao valor do m² do bairro (de R$60 a R$180), sensor em comodato, piloto grátis de 3 meses (estimativas)" |
| negocio | Sem canal | Acrescentar "via administradoras; seguradoras ajudam a pagar" |
| (novo) | Não há slide do produto completo | Depois da demo: "O que vocês viram funcionando é o núcleo. Aqui está o produto completo." + o mapa de `00-escopo-completo.md` resumido (Construído / Mostrado / Documentado) |
| (novo) | Não há slide "Como construímos" | Uma linha: código escrito no dia com Claude Code a partir da especificação; o que veio pronto está declarado no README |
| (novo) | Não há slide de mercado | Slide TAM/SAM/SOM do Cenário 2: R$526 mi / R$47 mi / R$1,1 mi, "estimativa" |
| time | Samuel "Simulador, agente, APIs" | Ichiro: PO/PM, agente e integração. Plácido: dados, backtest e números. Samuel: back e motor de causa. Luiz: front |
| sindico | Citação e números em branco | Manter os cartões com o texto "preencher após entrevista"; o Ichiro faz a entrevista e preenche (nunca estimar) |
| frentes | Prevenção como lista | Manter, mas dizer "visão" na fala |

## Roteiro de 6 minutos (cravados) · versão do pivô (28/11, 11h50)

A demo roda **no deploy público**, ao vivo. Frase-tese: **"Um prédio sozinho não consegue provar nada. Nove prédios com a mesma prova medida conseguem."**

| Tempo | Quem | Tela | Fala |
|---|---|---|---|
| 0:00–0:40 | Ichiro | Problema + usuário | "Em julho, um vendaval deixou 1,1 milhão de clientes da Light sem luz. [Nome do síndico, com autorização] é síndico em Laranjeiras: [como resolve hoje] e [quanto custa]. Bomba, elevador e portão queimados quase nunca são ressarcidos, porque falta prova e falta fôlego." (preencher após a entrevista; nunca estimar) |
| 0:40–1:00 | Ichiro | Solução | "O [Nome] é um registro independente da energia para o condomínio. Um sensor por trecho mede a queda; um agente transforma isso em prova e junta os prédios atingidos." |
| 1:00–2:15 | Luiz na tela, Ichiro narra | Mapa no deploy; tirar o carregador; "Estou sem luz" no celular; mensagem simulada ao síndico | "O sensor mede na hora. O síndico confirma com um toque e repassa o link. Agora o agente trabalha, ao vivo." |
| 2:15–2:50 | Samuel | Raciocínio do agente e relatório | "Agenda, trechos juntos, vento de 60,4 km/h no Vidigal, chamado de árvore: árvore na rede, 85%, com as fontes. A ocorrência e o protocolo vão para a concessionária e entram na trilha de prova." |
| 2:50–3:50 | Luiz e Ichiro | **Dossiê** e **Ação conjunta** | "Para cada prédio, o dossiê do prejuízo: hora, duração, causa, protocolo, e o síndico lista os danos. O agente acha casos parecidos e vê que 9 prédios caíram na mesma queda: agir juntos? Um toque e o dossiê vira conjunto." |
| 3:50–4:20 | Ichiro | Escada | "Primeiro o caminho administrativo: pedido de ressarcimento, ouvidoria, ANEEL, Procon. Se não resolver, o dossiê conjunto vai para um advogado ou associação parceira. Nós não somos advogados: entregamos a prova." |
| 4:20–5:10 | Plácido | Negócio e mercado | "Quem paga é o condomínio, via administradora: a partir de R$100 por mês. Parceiros jurídicos recebem casos com prova pronta. Outras concessionárias, com menos controle regulatório, são roadmap; hoje defendemos a prova e a ação conjunta." (TAM/SAM/SOM como estimativa) |
| 5:10–5:40 | Ichiro | Como construímos | "Tudo isso foi escrito hoje, com IA, a partir da especificação declarada em 'O que veio pronto'." |
| 5:40–6:00 | Ichiro | Fechamento | "Um prédio sozinho não consegue provar nada. Nove prédios com a mesma prova medida conseguem. Começamos por Laranjeiras." |

Se passar de 6:00, corta-se primeiro "Como construímos" (vira uma frase), depois o mercado (só o SOM).

## Perguntas prováveis da banca (resposta curta primeiro)

- **Isso é advocacia? (Ichiro)** Não. Medimos, organizamos a prova e preparamos os pedidos administrativos, que o síndico envia. O judicial é do advogado ou da associação parceira; não damos conselho jurídico nem captamos cliente.
- **Os casos semelhantes são reais? (Plácido)** Só decisões públicas coletadas à mão, com o link. Onde a amostra não tem caso, a tela diz "exemplo".
- **Por que não vender para a Light? (Ichiro)** Porque o prejuízo é do condomínio, e é ele quem precisa da prova. A Light vira destinatária da reclamação; outras concessionárias são roadmap.

- **Quem paga? (Plácido)** O condomínio, via administradoras, pelo monitoramento, pela prova para ressarcimento e pelo plano de bateria. Referência de R$100/mês em Laranjeiras, proporcional ao m² do bairro (piso R$60, teto R$180), com sensor em comodato e piloto grátis de 3 meses (estimativas, validando com síndicos). Seguradoras podem dar desconto.
- **Por que não falar direto com a Light? (Ichiro)** Porque o condomínio precisa de um registro que não dependa da concessionária. O relatório vai para ela agir e fica guardado de forma independente; sem resposta, embasa ANEEL e Procon. Funciona com qualquer distribuidora.
- **Os sensores existem? (Samuel)** Sim, peças de prateleira: ESP32 com ZMPT101B ou PZEM-004T, R$100 a R$150 (estimativa). No palco o notebook faz o papel do sensor e fala o mesmo contrato `POST /eventos`, então o sensor real se pluga sem mudar o back. Falta o `last_gasp` por LoRa ou 4G, porque o Wi-Fi cai junto com a luz.
- **Os dados são reais? (Plácido)** O contexto é real e público: ANEEL, 1746 e Alerta Rio. As quedas ao vivo são simuladas, porque não existe feed público de quedas; é esse o buraco que o produto preenche.
- **Como o agente chega em 85%? (Samuel)** Um motor estatístico calcula, não o LLM: regras duras, Naive Bayes com prior por trecho vindo da ANEEL e do 1746, e contagens que aprendem com cada causa confirmada. O motor deu 97,6%; mostramos 85% porque há um teto até haver foto ou confirmação da concessionária.
- **E se o agente errar? (Samuel)** Abaixo de 50% ele diz "causa em investigação" e pede foto. A causa real é confirmada depois, em 3 níveis, e recalibra o trecho. Antes do uso real, ele passa pelo backtest.
- **Por que não mandar mensagem para todos os moradores? (Ichiro)** Porque o WhatsApp oficial cobra por conversa: mandamos uma só por prédio, para o síndico ou a portaria, que confirma com um toque e repassa o link "Estou sem luz" no grupo dos moradores. O síndico confirma a queda; o site recebe o volume. Se ele não responder, o sensor e os relatos seguem sozinhos. Hoje a mensagem é simulada; em produção, o síndico recebe isso no WhatsApp.
- **E relato falso? (Luiz)** Um relato por aparelho por ocorrência; um relato isolado não dispara nada. Só conta com 3 relatos convergentes ou batendo com sensor ou clima.
- **E a árvore? (Ichiro)** Desobstrução e poda de afastamento primeiro; remoção só com avaliação técnica. "Protegemos a rede e a arborização."
- **Como escala? (Ichiro)** Um sensor por trecho, não por casa; o relato não tem custo de hardware; a base começa com dados públicos; é agnóstico de concessionária.
- **Reserva: o morador ganha algo além do ressarcimento? (Ichiro)** A ANEEL obriga compensação automática na fatura acima dos limites de DIC, FIC e DMIC, e quase ninguém confere. O registro independente pode apontar quando ela faltou. É roadmap, só para resposta.

## O que levar para o pitch

Autorização do síndico para usar o nome e a frase, resultado do backtest, slide de TAM/SAM/SOM, slide de prevenção (visão), o deploy aberto numa aba e o vídeo (se houver) noutra como reserva, hotspot 4G e o notebook do palco com o carregador.
