# 02 · Solução

> **PIVÔ (28/11, 11h50), já incorporado:** o cliente é o condomínio e a administradora; o sensor, a causa e o relatório são a camada de prova, e o agente termina em dossiê do prejuízo, casos semelhantes, ação conjunta e escada de reclamação. Resumo em `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** quem precisa explicar o produto (README, pitch, textos de tela) ou entender por que cada peça existe antes de construí-la.

## Em uma frase

**A prova da falta de luz, para o condomínio.** Um **registro independente da qualidade da energia**, agnóstico de concessionária: um sensor âncora por trecho de rede, a confirmação do síndico e um botão "Estou sem luz" alimentam um agente de IA que descobre a causa da queda, avisa a concessionária (o protocolo vira prova), monta o dossiê do prejuízo de cada prédio, propõe a ação conjunta entre os prédios atingidos e prepara a escada de reclamação.

Frase de fechamento (literal): "Um prédio sozinho não consegue provar nada. Nove prédios com a mesma prova medida conseguem."

## Três fontes de verdade

| Fonte | O que é | O que dá | No evento |
|---|---|---|---|
| Sensor âncora | Um por trecho de rede (transformador ou circuito), em condomínios assinantes e comércios parceiros. Custo estimado de R$100 a R$150 | Hora exata de queda (`last_gasp`) e de volta (`energia_voltou`), tensão em cada heartbeat | Simulado (63 pontos em 7 trechos) e o **notebook do palco** como sensor, via `navigator.getBattery()`. Plano B: botão "Derrubar trafo-lrj-07". Não há sensor real |
| Relato gratuito | Link web, sem app e sem cadastro, com um toque em "Estou sem luz". GPS do navegador ou endereço digitado, **nunca IP**. Um relato por aparelho por ocorrência. Aviso de LGPD | Abrangência em tempo real e voz para quem não paga | Página real (`/semluz`), aberta num celular |
| Dados públicos | ANEEL (interrupções, DEC/FEC), 1746 (chamados de árvore), Alerta Rio (chuva e vento), agenda de manutenção da Light | Prior por trecho e evidências de causa | Snapshot local em `/data` (modo cache) |

O morador **nunca** informa que a luz voltou. A volta vem do sensor âncora do trecho, do fim dos relatos ou da concessionária.

## Confirmação da queda pelo síndico (decidido em 28/11)

Quando o sensor detecta a queda, sai **uma mensagem de WhatsApp por prédio**, para o síndico ou a portaria: "Identificamos queda de energia no seu trecho. Confirma?", com resposta de um toque. A confirmação do síndico tem **peso alto** na detecção (equivale a um sensor do prédio).

- **A mesma mensagem traz o link "Estou sem luz"**, para o síndico repassar no grupo dos moradores, sem custo para nós. O site recebe o volume: quantos apartamentos estão sem luz, quem tem equipamento médico e fotos.
- **Por que só o síndico:** a API oficial do WhatsApp cobra por conversa. Mandar só para o síndico mantém o custo dentro da assinatura; mandar para todos os moradores multiplicaria o custo por cerca de 30 a 40 por prédio. Não citar preço.
- **Redundância:** se o síndico não responder em alguns minutos, o fluxo segue com o sensor e os relatos do site. A confirmação nunca bloqueia o agente.
- **No MVP:** o link "Estou sem luz" é construído. A mensagem de WhatsApp aparece como **simulação rotulada**, porque a API oficial exige verificação da Meta. Fala do pitch: "Em produção, o síndico recebe isso no WhatsApp."

## Da prova à ação: as quatro entregas do agente

Depois do relatório, o agente segue sozinho até deixar a ação pronta para o síndico decidir:

0. **Por que isso fortalece seu caso:** a causa não é curiosidade. Árvore na rede é fortuito interno da distribuidora (TJRJ, J08), pedidos de poda abertos no 1746, vento medido e quedas repetidas no trecho derrubam a defesa de força maior; falha local e manutenção programada são filtradas e não viram pedido. Detalhe em `13` §3 (0).
1. **Dossiê do prejuízo** (um por prédio e por queda): o **medido** (início, volta e duração pelo sensor âncora, trechos e prédios afetados, causa provável com fontes e confiança, protocolo da concessionária, linha do tempo do registro), os **danos preenchidos pelo síndico** (equipamento queimado, bomba, elevador, comida, gerador; valores, notas e fotos; campos em branco, nunca estimados) e o **selo** "registro independente, medido por sensores do bairro".
2. **Casos semelhantes:** 13 decisões **públicas e reais**, lidas na fonte, em `dataset/jurisprudencia.csv` (12 contra concessionárias, com elevador de condomínio, queda prolongada e vegetação na rede, e 1 ação civil pública da Defensoria contra a Light em Copacabana). Limites: só J01 e J13 nomeiam a Light; a maioria dos números de processo é parcial (LegJur); não há STJ verificado; muitos casos são de seguradora. O agente só aponta semelhança (causa, dano, duração); não prevê resultado. Se a amostra sumir, a área vira um placeholder "exemplo".
3. **Ação conjunta:** "8 outros prédios tiveram a mesma queda. Quer agir junto?" (reforço opcional, depois do pedido do próprio prédio) Cada síndico entra com um toque, e o agente consolida o **dossiê conjunto** (mesma prova medida, danos somados por prédio).
4. **Escada de reclamação:** pedido de ressarcimento de danos elétricos à distribuidora → ouvidoria → ANEEL e Procon → encaminhamento a advogado ou associação parceira, com o dossiê conjunto. O agente prepara cada pedido; o síndico envia. Os prazos da REN ANEEL 1.000/2021 vêm de resumos do IDEC e da AGR-GO (`dataset/jurisprudencia.md`), valem só para o grupo B (baixa tensão), e o texto oficial não foi conferido: a tela cita a fonte do resumo.

**Quem decide agir é o síndico.** O produto organiza a prova e nunca dá parecer jurídico nem capta cliente (regras da OAB).

## Duas frentes, ligadas por aprendizado

| Frente | O que faz | No build? |
|---|---|---|
| **Remediação e prova** | Detecta a queda, separa falha da rede de falha do prédio, diagnostica a causa entre 8 categorias, escreve o relatório, avisa a concessionária (mock, só destinatária) e a Comlurb, escala o aviso se não houver resposta, guarda a prova e termina no dossiê, nos casos semelhantes, na ação conjunta e na escada de reclamação | **Sim, é a demo** |
| **Prevenção** | Mapa de risco, poda priorizada antes do temporal, alerta de desgaste pela tensão, modelador de bateria do prédio | **Não.** Só no README e nos slides, como visão |

O ciclo: cada causa confirmada soma +1 na contagem daquela causa no trecho (Dirichlet), e a próxima queda parecida já começa mais perto da causa certa. É isso que liga as duas frentes. No build, o ciclo aparece na confirmação pelo síndico ou pela concessionária e no painel "O agente aprendeu".

## O agente: híbrido, o LLM não chuta número

- **Motor de causa** (Samuel): regras duras R1 a R5, depois Naive Bayes com prior por trecho (ANEEL + 1746 + Laplace), depois contagens Dirichlet. Detalhe em `05-motor-de-causa.md`.
- **LLM** (Claude Sonnet 5.5 com tool use; prompt do Ichiro): escolhe as fontes, monta os sinais, chama `calcular_probabilidades`, decide pelo limiar de 50% e escreve o relatório citando só evidências que vieram de ferramentas. Detalhe em `06-prompt-do-agente.md`.
- **No front:** "Força da prova" e os motivos em linguagem de caso, sem % nem fórmulas, com "Ver metodologia".
- **Na tela, "Força da prova" no lugar da porcentagem:** Forte (3 ou 4 provas), Média (2) ou Fraca (0 ou 1), contando falha na rede da rua, quedas repetidas no trecho, vento abaixo de temporal (só com régua com fonte) e poda pedida no 1746. A confiança do motor (ex.: 85%) fica no back, no contrato e na metodologia.
- **Confirmação da causa em 3 níveis:** Provável, Confirmada no local (síndico ou foto), Confirmada pela concessionária.

## As 8 categorias de causa

`arvore`, `raio`, `poste_caido`, `desgaste`, `sobrecarga`, `agua_camara`, `manutencao_programada` (só pela regra R2) e `desconhecida`.

## Regra de árvores (aprovada)

O pedido à Comlurb segue uma escada, e a remoção nunca é a primeira opção: (1) desobstrução da rede, quando há galho sobre a fiação; (2) poda de afastamento, o padrão; (3) poda de limpeza; (4) avaliação técnica de remoção, só com evidência de árvore morta, doente, inclinada ou caída (a remoção depende da Fundação Parques e Jardins). No vendaval da demo o pedido é "desobstrução da rede + poda de afastamento", **sem remoção**. Frase do pitch: "protegemos a rede e a arborização".

## Cobertura honesta por causa

| Causa | Cobertura | Na demo |
|---|---|---|
| Árvore e galhos (rede aérea) | Coberta | Sim, é o cenário |
| Desgaste | Coberta (regras de tensão) | Só como categoria; alerta preventivo é visão |
| Raio e temporal | Resiliência: não dá para prevenir | Categoria do motor |
| Poste caído | Coberta, com pedido de foto | Segunda hipótese no relatório |
| Sobrecarga, água na câmara (subterrânea) | Parcial, confiança baixa | Categoria do motor |
| Manutenção programada | Coberta pela agenda da Light | Passo 1 do agente |
| Furto de cabos, ligação clandestina | Fora: só detecta e registra | Não |

## Posicionamento e quem paga (resumo; detalhe em `10-mercado-e-estrategia.md`)

- "Registro independente", agnóstico de concessionária: Light, Enel ou qualquer distribuidora. A concessionária é **destinatária** da reclamação, não cliente.
- Quem paga: o **condomínio**, desde o dia 1, via **administradoras** (a Masset é uma apresentação possível, não uma parceria), que ganham um argumento de serviço para a carteira inteira. Comodato do sensor, piloto grátis de 3 meses, seguradoras como canal (prova de hora e duração para sinistro), parcerias com advogados e associações (modelo depois do evento, dentro das regras da OAB).
- Vender para a Light está fora. Outras concessionárias, com menos controle regulatório, são roadmap, não moat.
- Sem "fase 1" e "fase 2" no pitch.
