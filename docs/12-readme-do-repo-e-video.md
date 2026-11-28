# 12 · README do repositório e vídeo

> **PIVÔ (28/11, 11h50), já incorporado:** o README conta a história do condomínio: prova medida → dossiê → ação conjunta → escada de reclamação. O centro de operações da concessionária não aparece. Resumo em `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** o Claude do Ichiro (dono do README) e quem gravar o vídeo. As regras oficiais do evento (`readmefirst.md` §2) prevalecem. O README é **obrigatório** e é o que a banca lê antes de testar o deploy. Prazo: entrega pelo formulário **até 17h30** (alvo 17h), com o link do repositório público e o link do deploy. Entregar cedo, depois do checkpoint das 14h; vale a última entrega.

## Estrutura do README (nesta ordem)

1. **Título e uma linha:** "BREU: a prova da falta de luz, para o condomínio. Um prédio sozinho não consegue provar nada; nove prédios com a mesma prova medida conseguem."
2. **Topo:** o link do deploy em destaque, um GIF curto do fluxo e, se houver, o vídeo (opcional, **até 60 s**).
3. **Time e trilha:** nome do time, os quatro integrantes com o papel de cada um (Ichiro: PO/PM, agente e integração; Plácido: dados, backtest e números; Samuel: back e motor de causa; Luiz: front) e **Trilha 2 (Aberta)**.
4. **Teste em 3 passos para o jurado** (no deploy, sem ajuda):
   1. Abra o link do deploy. Você vê o mapa de Laranjeiras com os sensores.
   2. Clique em **"Derrubar trafo-lrj-07"**. Opcional: abra o link "Estou sem luz" no celular e toque no botão.
   3. Veja o agente trabalhar ao vivo (painel "Como o agente chegou lá") e o resultado na aba **Relatório** (causa, "Força da prova", "Por quê", protocolo). Clique em **"Montar dossiê de ressarcimento"**: na aba **Seu caso**, preencha um prejuízo, clique em **"Gerar pedido"** e em **"Entrar na ação conjunta"** (9 prédios da mesma queda), e veja os casos semelhantes reais, com link. Para repetir, clique em **"Reiniciar"**.
   Dizer o que é esperado em cada passo e quanto tempo leva. Se várias pessoas testarem ao mesmo tempo, explicar a fila de disparos.
5. **O usuário, com nome:** o síndico de Laranjeiras (nome só com autorização dele), **como resolve hoje** e **quanto custa** hoje, com os dados da entrevista. Se a entrevista não tiver número, dizer o que ele relatou, sem estimar.
6. **Problema com números** (Plácido): os números de `01-problema.md`, cada um com link para a fonte. Nada sem fonte.
7. **Resumo da solução:** o cliente (condomínio, via administradora), as três fontes de verdade, o agente híbrido (motor calcula, LLM orquestra), as quatro entregas (dossiê, casos semelhantes, ação conjunta, escada de reclamação) e a prevenção marcada como visão. Uma linha: "não é aconselhamento jurídico; o produto organiza a prova e o síndico decide".
8. **Arquitetura** (obrigatória):
   - diagrama do fluxo de `04` §2 e a stack do deploy;
   - **o agente:** o que ele decide sozinho (quais fontes consultar, a ordem, quando acionar a Comlurb, quando cobrar de novo, quais prédios entram na ação conjunta, quais casos são parecidos, em que degrau da escada o caso está e o que falta de prova) e as ferramentas (as 17 de `06` mais `montar_dossie`, `buscar_casos_semelhantes`, `propor_acao_conjunta` e `preparar_pedido_ressarcimento`);
   - **onde o humano decide:** o síndico preenche os danos, entra (ou não) na ação conjunta e envia cada pedido (o agente só prepara); o síndico ou a concessionária confirmam a causa; o advogado ou a associação parceira decide o judicial;
   - **como a IA foi usada para construir:** cada pessoa trabalhou com o Claude Code a partir da especificação em `docs/`, com o `CLAUDE.md` na raiz; commits pequenos ao longo do dia; o system prompt foi escrito no dia.
9. **O que veio pronto** (obrigatório): os `.md` de `docs/` (especificação, pesquisa, telas no papel), o `CLAUDE.md`, os exemplos de contrato e os dados brutos de `dataset/` (ANEEL, Alerta Rio, 1746, Light, data.rio). A amostra de jurisprudência (`dataset/jurisprudencia.csv`) foi levantada à mão no dia 28/11, a partir das fontes públicas linkadas. Dizer que **nenhum código, prompt, dado tratado ou protótipo** feito antes entrou no repositório: o HTML do protótipo e os tiles recoloridos ficaram de fora, o `06` serviu só de ideia, e todo recorte de `/data` foi feito no dia.
10. **Capturas** das 4 telas: mapa durante a queda, provas com a "Força da prova", aba Seu caso (dossiê e ação conjunta), "Estou sem luz" (Luiz).
11. **Real vs. simulado** (Plácido), em tabela:
    - Real e público: casos semelhantes (13 decisões públicas lidas na fonte, com link), ANEEL (atributos e indicadores dos conjuntos), 1746, Alerta Rio (vento de 60,4 km/h no Vidigal e 0,0 mm de chuva em 29/07/2026), lista pública de manutenção programada da Light, mapa OpenStreetMap.
    - Simulado: os 63 pontos e 7 trechos, a queda, o chamado 1746 a 300 m (salvo se conferido no arquivo real), o protocolo, o histórico de confirmações, a API da concessionária e a da Comlurb, os nomes dos prédios, as adesões dos outros síndicos e os prejuízos de exemplo.
    - Ao vivo: o agente (LLM e motor de causa) a cada queda; nada é resposta gravada.
    - Visão (não construído): prevenção (mapa de risco, poda priorizada, alerta de desgaste, modelador de bateria), sensor físico, LoRa/4G, integração real, envio real dos pedidos, rede de advogados e associações parceiras, outras concessionárias.
12. **Metodologia do motor de causa:** resumo de `05` e link para `docs/05b-metodologia-motor-de-causa.md`, com as fórmulas. É para onde aponta o "Ver metodologia" do front.
13. **Backtest:** o resultado do vendaval, se houver, ou "próximo passo" com o plano. Nunca inventar acerto.
14. **Do MVP ao produto:** a tabela de `00-escopo-completo.md` (Construído, Mostrado ou Documentado), por que o MVP já é compatível com o sensor real (o mesmo `POST /eventos`) e a stack de produção de `04` §9, como proposta.
15. **Mercado em uma linha** (Cenário 1, só condomínios: TAM R$393 mi, SAM R$41 mi, SOM R$480 mil, estimativas; ver `10`) e o modelo de preço (de R$100 a R$300/mês pela faixa de consumo da área comum e estrutura de internet; R$100 no prédio entrevistado; sensor em comodato).
16. **Rodar local** (secundário): o comando, as variáveis de `.env.example` e a porta. O deploy é a entrega; local é só para quem quiser ver o código rodando.
17. **Links:** `docs/readmefirst.md` e os demais `.md` de `docs/`. Não usar links do claude.ai, porque são privados e a banca não abre.

## Vídeo (opcional, até 60 s)

Grava: Ichiro. Opera: Luiz. Entre 15h30 e 16h30, **gravado do deploy**, depois de 1 ensaio. Resolução 1920 × 1080.

| Tempo | Tela | Narração (curta) |
|---|---|---|
| 0–6 s | Mapa de Laranjeiras com energia | "Laranjeiras, rede aérea. Cada losango é um sensor de R$100 num trecho." |
| 6–14 s | Tirar o carregador (ou o botão); 18 pontos âmbar | "Caiu. Os sensores avisam na hora." |
| 14–20 s | Celular: "Estou sem luz" | "Qualquer morador avisa com um toque." |
| 20–38 s | Passos do agente, "Força da prova", "Por quê" | "O agente escolhe as fontes: agenda, trechos juntos, vento, 1746. Árvore na rede, prova forte, com as fontes." |
| 38–52 s | Aba Ressarcimento: dossiê, "Entrar na ação conjunta" (4 de 9), casos reais | "Vira o dossiê do prejuízo. Nove prédios da mesma queda, a mesma prova medida." |
| 52–60 s | Fechamento | "Um prédio sozinho não consegue provar nada. Nove prédios conseguem." |

Legenda fixa no canto: "Cenário simulado · agente ao vivo · clima real do Alerta Rio, 29/07/2026". No pitch, se o vídeo for usado como reserva, dizer que é gravação.

## Checklist antes da entrega (17h30)

- [ ] Deploy público no ar; alguém de fora do time seguiu o teste em 3 passos sozinho, de outra rede (4G).
- [ ] O agente roda ao vivo; nenhum resultado fixo no código aparece como ao vivo.
- [ ] README com time, Trilha 2, usuário com nome (com autorização), arquitetura com "como a IA foi usada para construir" e "O que veio pronto".
- [ ] Nenhum segredo no repositório (`.env` fora; `.env.example` dentro); chave só no servidor.
- [ ] Nenhum HTML do protótipo, tile recolorido ou dado tratado antes do evento no repositório.
- [ ] Nenhuma menção ao INMET; nenhum "remoção de árvore" como ação; nenhum "fase 1/2".
- [ ] Nenhum texto dá conselho jurídico ou prevê resultado; todo caso semelhante tem link para a fonte pública.
- [ ] Todo número com fonte; todo simulado rotulado.
- [ ] Links e imagens do README funcionando (Luiz).
- [ ] Números e fontes conferidos (Plácido).
- [ ] Tag `v1.0` no commit do freeze (16h30).
- [ ] Formulário enviado com o link do repositório público e o do deploy (alvo 17h).
