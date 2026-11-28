# 00 · Escopo completo do produto: o que a banca vê, e onde

> **PIVÔ (28/11, 11h50), já incorporado nesta tabela:** o cliente é o condomínio e a administradora; o sensor, a causa e o relatório viram a camada de prova, e o fluxo agêntico termina em dossiê do prejuízo, casos semelhantes, ação conjunta entre prédios e escada de reclamação. O centro de operações da concessionária saiu do build. Leia `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** todos, e qualquer Claude que escreva README, slide, vídeo ou fala. Ele garante que **o produto completo aparece inteiro**, e não só o que dá para programar em 6h30.

Cada funcionalidade aparece amanhã numa de três camadas:

- **Construído:** código funcionando no repositório e na demo.
- **Mostrado:** aparece para a banca no protótipo visual, no README, no vídeo ou num slide, sem código por trás (ou com dado simulado, rotulado).
- **Documentado:** está especificado nesta pasta e no README como roadmap.

O build é o núcleo, e o resto do produto não some: ele é mostrado e documentado, com o mesmo cuidado. Frase do pitch, depois da demo: **"O que vocês viram funcionando é o núcleo. Aqui está o produto completo."** Em seguida vem o slide do mapa do produto (a tabela abaixo, resumida).

## Mapa do produto completo

| Frente | Funcionalidade | Camada amanhã | Onde a banca vê | Spec |
|---|---|---|---|---|
| Remediação | Detecção por sensor âncora (heartbeat, `last_gasp`, `energia_voltou`) | **Construído** | Demo ao vivo, mapa, vídeo | `04`, `07` §3 |
| Remediação | Notebook do palco como sensor real (carregador) | **Construído** (1º corte; plano B: botão) | Demo ao vivo | `07` §6.4 |
| Remediação | Agrupador: falha da rede vs. falha do prédio | **Construído** | Relatório ("falha de rede"), passo 2 do agente | `04`, `05` |
| Remediação | Motor de causa (R1–R5, Naive Bayes, prior por trecho) com 8 categorias | **Construído** | "Força da prova" (Forte, Média ou Fraca, pela contagem de 4 provas), "Por quê" (a % fica no back e na metodologia), "Ver metodologia" | `05`, `05b` |
| Remediação | Agente LLM com 21 ferramentas e uma missão em 6 passos: (1) confirma que existe caso (rua ou prédio; interno para), (2) prova a causa ("por que isso fortalece seu caso"), (3) escolhe os casos reais, (4) monta o dossiê e o pedido de ressarcimento, (5) propõe a ação conjunta, (6) conduz a escada até o advogado parceiro | **Construído** | Painel "Como o agente chegou lá", Provas, Seu caso | `06` |
| Remediação | Relatório de ocorrência (gravidade, autonomia, equipamento médico, ação) | **Construído** | Tela Relatório, vídeo, README | `07` §4 |
| Remediação | Aviso à concessionária (`POST /ocorrencias`, que devolve o protocolo) e pedido à Comlurb (desobstrução e poda), como **trilha de prova** | **Construído** (mocks rotulados) | Linha "Acionamentos" do relatório, protocolo no dossiê | `04`, `13` §4 |
| Remediação | Escalonamento do **aviso** em dois degraus: reiterar a cobrança em 30 min; ANEEL e Procon em 2 h, até +2 h em crise. Entra na linha do tempo da prova | **Construído** no agente (preparar, não enviar); degrau 2 pelo botão rotulado "Avançar até o prazo (demo)" | Linha "Acionamentos" do relatório, linha do tempo do dossiê, README | `06`, `07` §4 |
| Remediação | Registro independente (prova só de acréscimo, com hash e horário) | **Construído** | Painel "Registro independente", selo do dossiê, README | `06`, `07` §4.7 |
| Prova | Dossiê do prejuízo por prédio (medido + danos preenchidos pelo síndico + selo do registro independente) | **Construído** | Tela Dossiê, demo | `13` §3 |
| Prova | Casos semelhantes (amostra de decisões públicas reais, coletada à mão; ou placeholder "exemplo") | **Construído** com amostra rotulada | Tela Dossiê | `13` §3 |
| Ação | Ação conjunta: prédios do mesmo incidente, adesão com um toque, dossiê conjunto | **Construído** (nomes simulados) | Tela Ação conjunta, pitch | `13` §3 |
| Ação | Escada de reclamação: pedido de ressarcimento à distribuidora → ouvidoria → ANEEL e Procon → advogado ou associação parceira | **Construído** (o agente prepara; o síndico envia; nada jurídico) | Relatório, Dossiê | `13` §3 |
| Add-on Medição | TC (alicate de corrente) nas fases do quadro geral do condomínio e um chip de medição de energia junto do ESP32, para calcular o consumo em kWh; a instalação exige eletricista; registro de consumo para contestar conta e pedir aferição do medidor. Sem certificação INMETRO (evidência de apoio); só áreas comuns | **Documentado** (roadmap, fora do build) | Uma linha no pitch, resposta à banca | `13` §7, `10` |
| Negócio | Parcerias com advogados e associações; outras concessionárias como roadmap | **Mostrado** | Slide de negócio | `13` §7 |
| Síndico | Confirmação da queda por WhatsApp: 1 mensagem por prédio ao síndico ou à portaria ("confirma?", um toque), peso alto; nunca bloqueia o fluxo | **Mostrado** como simulação rotulada (a API oficial exige verificação da Meta); a confirmação na tela é **Construída** | Tela do síndico ou painel, pitch ("em produção, o síndico recebe isso no WhatsApp") | `02`, `04` §6f |
| Morador | Link "Estou sem luz" (um toque, GPS ou endereço, nunca IP, um por aparelho, LGPD), repassado pelo síndico no grupo dos moradores; recebe o volume (apartamentos sem luz, equipamento médico, fotos) | **Construído** | Celular na demo, vídeo | `07` §6 |
| Morador | Resposta ao morador (causa, protocolo, sem previsão inventada), fila offline | **Construído** (P0/P1) | Celular | `07` §6 |
| Aprendizado | Confirmação da causa em 3 níveis (provável, no local, concessionária) | **Construído** (P1) | Selo e caixa de confirmação no relatório e no dossiê | `07` §4.5 |
| Aprendizado | Contagens Dirichlet por trecho ("o agente aprendeu") | **Construído** (P1) | Caixa "O agente aprendeu", placar 23/29 → 24/30 (histórico simulado) | `05` |
| Aprendizado | Backtest sobre casos reais (vendaval 29/07, Copacabana jan/2026, Laranjeiras out/2025) | **Construído** se couber (P1); senão **Mostrado** no README e no slide | Slide "Validação", README | `08` |
| Distribuidora | Centro de operações (fila, SLA, despacho, KPIs, mapa de calor) | **Fora do build** desde o pivô de 28/11. A concessionária é destinatária da reclamação, não cliente. Vender a concessionárias com menos controle regulatório é roadmap | Slide de roadmap, resposta à banca | `13` §4, §7 |
| Distribuidora | API de ocorrências integrada à concessionária (real) | **Documentado** (a do evento é mock rotulado) | README | `04` |
| Prevenção | Mapa de risco do bairro (ANEEL + 1746 + tipo de rede) | **Mostrado** (slide e README) | Slide de prevenção, README "Visão" | `02` |
| Prevenção | Poda priorizada e documentada antes do temporal | **Mostrado** | Slide de prevenção, README | `02` |
| Prevenção | Alerta de desgaste por tensão (`tipo_falha: tensao_irregular`, `status: preventivo`) | **Mostrado**; o contrato já aceita os valores | Slide, README, contrato | `04` |
| Prevenção | Agenda de manutenção programada avisando o prédio com antecedência | **Construído** como regra R2 (não tratar como falha); aviso antecipado **Documentado** | Passo 1 do agente, README | `05`, `06` |
| Resiliência | Modelador de bateria do prédio (kWh = kW essenciais × horas ÷ 0,8; faixa de custo) | **Mostrado** (slide com exemplo de cálculo, rotulado estimativa) | Slide, README | `02`, CLAUDE.md §7 |
| Resiliência | Autonomia restante das cargas essenciais na queda | **Construído** | Faixa de números do relatório (190 min) | `07` §4.3 |
| Sensores | Hardware de produção (ESP32 + ZMPT101B ou PZEM-004T, supercap, R$100–150) | **Mostrado** (README, resposta da banca) | README "Do MVP ao produto" | `04` §9 |
| Sensores | Conectividade LoRaWAN ou NB-IoT/4G para o `last_gasp` | **Documentado** | README | `04` §9 |
| Sensores | Saúde dos sensores (sensor mudo = regra R1), gestão de dispositivos e OTA, token por dispositivo | R1 **Construído**; gestão, OTA e token **Documentados** | README | `04` §9, `05` |
| Plataforma | Stack de produção IoT (MQTT, séries temporais) | **Documentado** | README | `04` §9 |
| Plataforma | Compatibilidade MVP → sensor real pelo mesmo `POST /eventos` | **Construído** (o contrato é o mesmo) | README, fala dos sensores | `04` §8 |
| Subterrânea | Água em câmara: categoria de baixa confiança | **Construído** (categoria do motor) | Barras de causa | `05` |
| Subterrânea | Sensor de nível d'água nas câmaras (com a distribuidora) | **Documentado** | README | `04` §9 |
| Negócio | Seguradoras: prova de hora e duração para sinistro, desconto para prédio com sensor | **Mostrado** (slide de mercado) | Slide TAM/SAM/SOM, banca | `10` |
| Negócio | Compensação automática na fatura (DIC, FIC, DMIC) conferida pelo registro | **Documentado** (resposta de reserva) | Resposta à banca, README | `11` |
| Negócio | Mercado: TAM R$526 mi, SAM R$47 mi, SOM R$1,1 mi (Cenário 2) | **Mostrado** | Slide de mercado, README | `10` |
| Negócio | Canais: administradoras (Masset como apresentação possível), comodato, piloto grátis, seguradoras | **Mostrado** | Slide de negócio | `10`, `13` §7 |
| Cidade | Prefeitura e Defesa Civil: mapa de quedas em temporal, chamados estruturados no 1746 | **Mostrado** (slide de mercado, fala) | Slide, banca | `10` |

## Fora do produto (dito com honestidade)

Parecer jurídico, petição e escolha do tipo de ação: nunca (regras da OAB); o produto organiza a prova e o advogado parceiro decide. Envio real dos pedidos administrativos: o agente prepara, o síndico envia. Furto de cabos e ligação clandestina: o sistema só detecta e registra. Previsão de quedas com modelo treinado: não. "Energia limpa": cortado.

## Como isso aparece em cada entregável

- **README:** a seção "Do MVP ao produto" traz esta tabela, com as três camadas como coluna.
- **Vídeo (opcional, até 60 s):** só o construído (queda → relatório → dossiê → ação conjunta), gravado do deploy, com a legenda "cenário simulado".
- **Pitch (5 finalistas, 18h30, 6 min):** demo do construído e depois um slide do mapa do produto completo, com a frase acima. O pitch tem 6 minutos cravados; prevenção e resiliência ganham um slide próprio.
- **Banca:** cada pergunta do tipo "e X?" tem a camada e o lugar nesta tabela.
