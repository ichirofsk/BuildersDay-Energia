# 02 · Solução

> **PIVÔ (28/11, 11h50) — prevalece sobre este arquivo onde houver conflito:** o cliente é o condomínio e a administradora; o sensor, a causa e o relatório viram a camada de prova, e o fluxo agêntico termina em dossiê do prejuízo, casos semelhantes, ação conjunta entre prédios e escada de reclamação. O centro de operações da concessionária saiu do build. Leia `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** quem precisa explicar o produto (README, pitch, textos de tela) ou entender por que cada peça existe antes de construí-la.

## Em uma frase

Um **registro independente da qualidade da energia**, agnóstico de concessionária: um sensor âncora por trecho de rede e um botão "Estou sem luz" para cada morador alimentam um agente de IA que descobre a causa da queda, aciona quem resolve e guarda a prova.

Frase de fechamento (literal): "Um sensor de R$100 por trecho e um botão pra cada morador transformam o bairro num mapa de energia em tempo real. Começamos por Laranjeiras."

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

## Duas frentes, ligadas por aprendizado

| Frente | O que faz | No build? |
|---|---|---|
| **Remediação** | Detecta a queda, separa falha da rede de falha do prédio, diagnostica a causa entre 8 categorias, escreve o relatório, aciona a concessionária (API proposta, mockada) e a Comlurb, escala para ANEEL e Procon se não houver resposta, e guarda a prova | **Sim, é a demo** |
| **Prevenção** | Mapa de risco, poda priorizada antes do temporal, alerta de desgaste pela tensão, modelador de bateria do prédio | **Não.** Só no README e nos slides, como visão |

O ciclo: cada causa confirmada soma +1 na contagem daquela causa no trecho (Dirichlet), e a próxima queda parecida já começa mais perto da causa certa. É isso que liga as duas frentes. No build, o ciclo aparece na confirmação pelo síndico ou pela concessionária e no painel "O agente aprendeu".

## O agente: híbrido, o LLM não chuta número

- **Motor de causa** (Samuel): regras duras R1 a R5, depois Naive Bayes com prior por trecho (ANEEL + 1746 + Laplace), depois contagens Dirichlet. Detalhe em `05-motor-de-causa.md`.
- **LLM** (Claude Sonnet 5.5 com tool use; prompt do Ichiro): escolhe as fontes, monta os sinais, chama `calcular_probabilidades`, decide pelo limiar de 50% e escreve o relatório citando só evidências que vieram de ferramentas. Detalhe em `06-prompt-do-agente.md`.
- **No front:** 3 motivos curtos e barras de probabilidade, sem fórmulas, com "Ver metodologia".
- **Confirmação da causa em 3 níveis:** Provável (85%), Confirmada no local (síndico ou foto), Confirmada pela concessionária.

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

- "Registro independente", agnóstico de concessionária: Light, Enel ou qualquer distribuidora.
- Quem paga: o **condomínio**, desde o dia 1, via **administradoras** (a Masset é uma apresentação possível, não uma parceria). Comodato do sensor, piloto grátis de 3 meses, seguradoras como canal. A concessionária entra depois, pelos dados.
- Sem "fase 1" e "fase 2" no pitch.
