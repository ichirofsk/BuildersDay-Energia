# 12 · README do repositório e vídeo

> **PIVÔ (28/11, 11h50) — prevalece sobre este arquivo onde houver conflito:** o cliente é o condomínio e a administradora; o sensor, a causa e o relatório viram a camada de prova, e o fluxo agêntico termina em dossiê do prejuízo, casos semelhantes, ação conjunta entre prédios e escada de reclamação. O centro de operações da concessionária saiu do build. Leia `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** o Claude do Ichiro (dono do README) e quem gravar o vídeo. As regras oficiais do evento (`readmefirst.md` §2) prevalecem. O README é **obrigatório** e é o que a banca lê antes de testar o deploy. Prazo: entrega pelo formulário **até 17h30** (alvo 17h), com o link do repositório público e o link do deploy. Entregar cedo, depois do checkpoint das 14h; vale a última entrega.

## Estrutura do README (nesta ordem)

1. **Título e uma linha:** "[Nome]: registro independente da qualidade da energia. Começamos por Laranjeiras."
2. **Topo:** o link do deploy em destaque, um GIF curto do fluxo e, se houver, o vídeo (opcional, **até 60 s**).
3. **Time e trilha:** nome do time, os quatro integrantes com o papel de cada um (Ichiro: PO/PM, agente e integração; Plácido: dados, backtest e números; Samuel: back e motor de causa; Luiz: front) e **Trilha 2 (Aberta)**.
4. **Teste em 3 passos para o jurado** (no deploy, sem ajuda):
   1. Abra o link do deploy. Você vê o mapa de Laranjeiras com os sensores.
   2. Clique em **"Derrubar trafo-lrj-07"**. Opcional: abra o link "Estou sem luz" no celular e toque no botão.
   3. Veja o agente trabalhar ao vivo (painel "Como o agente chegou lá") e o resultado nas abas **Relatório** (causa, anel de 85%, "Por quê") e **Concessionária (simulação)** (ocorrência na fila, SLA). Para repetir, clique em **"Reiniciar"**.
   Dizer o que é esperado em cada passo e quanto tempo leva. Se várias pessoas testarem ao mesmo tempo, explicar a fila de disparos.
5. **O usuário, com nome:** o síndico de Laranjeiras (nome só com autorização dele), **como resolve hoje** e **quanto custa** hoje, com os dados da entrevista. Se a entrevista não tiver número, dizer o que ele relatou, sem estimar.
6. **Problema com números** (Plácido): os números de `01-problema.md`, cada um com link para a fonte. Nada sem fonte.
7. **Resumo da solução:** as três fontes de verdade, o agente híbrido (motor calcula, LLM orquestra), as duas frentes, com a prevenção marcada como visão.
8. **Arquitetura** (obrigatória):
   - diagrama do fluxo de `04` §2 e a stack do deploy;
   - **o agente:** o que ele decide sozinho (quais fontes consultar, a ordem, quando acionar a Comlurb, quando cobrar de novo e quando preparar ANEEL e Procon) e as 17 ferramentas;
   - **onde o humano decide:** o síndico envia a reclamação à ANEEL e ao Procon (o agente só prepara), o síndico ou a concessionária confirmam a causa, a central aceita e despacha;
   - **como a IA foi usada para construir:** cada pessoa trabalhou com o Claude Code a partir da especificação em `docs/`, com o `CLAUDE.md` na raiz; commits pequenos ao longo do dia; o system prompt foi escrito no dia.
9. **O que veio pronto** (obrigatório): os `.md` de `docs/` (especificação, pesquisa, telas no papel), o `CLAUDE.md`, os exemplos de contrato e os dados brutos de `Legacy/dataset/` (ANEEL, Alerta Rio, 1746, Light, data.rio). Dizer que **nenhum código, prompt, dado tratado ou protótipo** feito antes entrou no repositório: o HTML do protótipo e os tiles recoloridos ficaram de fora, o `06` serviu só de ideia, e todo recorte de `/data` foi feito no dia.
10. **Capturas** das 4 telas: mapa durante a queda, relatório com o anel, painel da concessionária, "Estou sem luz" (Luiz).
11. **Real vs. simulado** (Plácido), em tabela:
    - Real e público: ANEEL (interrupções, DEC/FEC), 1746, Alerta Rio (vento de 60,4 km/h no Vidigal e 0,0 mm de chuva em 29/07/2026), lista pública de manutenção programada da Light, mapa OpenStreetMap.
    - Simulado: os 63 pontos e 7 trechos, a queda, o chamado 1746 a 300 m (salvo se conferido no arquivo real), o protocolo, o histórico de confirmações, a API da concessionária e a da Comlurb.
    - Ao vivo: o agente (LLM e motor de causa) a cada queda; nada é resposta gravada.
    - Visão (não construído): prevenção (mapa de risco, poda priorizada, alerta de desgaste, modelador de bateria), sensor físico, LoRa/4G, integração real.
12. **Metodologia do motor de causa:** resumo de `05` e link para `docs/05b-metodologia-motor-de-causa.md`, com as fórmulas. É para onde aponta o "Ver metodologia" do front.
13. **Backtest:** o resultado do vendaval, se houver, ou "próximo passo" com o plano. Nunca inventar acerto.
14. **Do MVP ao produto:** a tabela de `00-escopo-completo.md` (Construído, Mostrado ou Documentado), por que o MVP já é compatível com o sensor real (o mesmo `POST /eventos`) e a stack de produção de `04` §9, como proposta.
15. **Mercado em uma linha** (TAM R$526 mi, SAM R$47 mi, SOM R$1,1 mi, estimativas) e o modelo de preço (proporcional ao m² do bairro, R$100/mês em Laranjeiras, sensor em comodato).
16. **Rodar local** (secundário): o comando, as variáveis de `.env.example` e a porta. O deploy é a entrega; local é só para quem quiser ver o código rodando.
17. **Links:** `docs/readmefirst.md` e os demais `.md` de `docs/`. Não usar links do claude.ai, porque são privados e a banca não abre.

## Vídeo (opcional, até 60 s)

Grava: Ichiro. Opera: Luiz. Entre 15h30 e 16h30, **gravado do deploy**, depois de 1 ensaio. Resolução 1920 × 1080.

| Tempo | Tela | Narração (curta) |
|---|---|---|
| 0–6 s | Mapa de Laranjeiras com energia | "Laranjeiras, rede aérea. Cada losango é um sensor de R$100 num trecho." |
| 6–14 s | Tirar o carregador (ou o botão); 18 pontos âmbar | "Caiu. Os sensores avisam na hora." |
| 14–20 s | Celular: "Estou sem luz" | "Qualquer morador avisa com um toque." |
| 20–38 s | Passos do agente, anel de 85%, "Por quê" | "O agente escolhe as fontes: agenda, trechos juntos, vento, 1746. Árvore na rede, 85%, com as fontes." |
| 38–50 s | Painel da concessionária (simulação) e Comlurb | "A ocorrência chega com evidência. A Comlurb recebe desobstrução e poda." |
| 50–60 s | Fechamento | "Um sensor de R$100 por trecho e um botão pra cada morador. Começamos por Laranjeiras." |

Legenda fixa no canto: "Cenário simulado · agente ao vivo · clima real do Alerta Rio, 29/07/2026". No pitch, se o vídeo for usado como reserva, dizer que é gravação.

## Checklist antes da entrega (17h30)

- [ ] Deploy público no ar; alguém de fora do time seguiu o teste em 3 passos sozinho, de outra rede (4G).
- [ ] O agente roda ao vivo; nenhum resultado fixo no código aparece como ao vivo.
- [ ] README com time, Trilha 2, usuário com nome (com autorização), arquitetura com "como a IA foi usada para construir" e "O que veio pronto".
- [ ] Nenhum segredo no repositório (`.env` fora; `.env.example` dentro); chave só no servidor.
- [ ] Nenhum HTML do protótipo, tile recolorido ou dado tratado antes do evento no repositório.
- [ ] Nenhuma menção ao INMET; nenhum "remoção de árvore" como ação; nenhum "fase 1/2".
- [ ] Todo número com fonte; todo simulado rotulado.
- [ ] Links e imagens do README funcionando (Luiz).
- [ ] Números e fontes conferidos (Plácido).
- [ ] Tag `v1.0` no commit do freeze (16h30).
- [ ] Formulário enviado com o link do repositório público e o do deploy (alvo 17h).
