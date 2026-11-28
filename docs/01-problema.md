# 01 · Problema

> **PIVÔ (28/11, 11h50) — prevalece sobre este arquivo onde houver conflito:** o cliente é o condomínio e a administradora; o sensor, a causa e o relatório viram a camada de prova, e o fluxo agêntico termina em dossiê do prejuízo, casos semelhantes, ação conjunta entre prédios e escada de reclamação. O centro de operações da concessionária saiu do build. Leia `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** qualquer Claude que vá escrever o README, os textos de tela, o relatório do agente ou o pitch. Ele diz qual dor resolvemos, para quem, com quais números e o que **não** pode ser dito.

## Em uma frase

A falta de luz é crônica na Zona Sul do Rio. Quem mora lá não sabe o que aconteceu, quanto vai durar nem como provar o prejuízo, e hoje a síndica descobre tudo pelo grupo do WhatsApp.

## As quatro dores (vêm do PRD e estão no slide do síndico)

| Dor | O que acontece hoje | O que o produto entrega |
|---|---|---|
| Sem informação | Não existe feed público de quedas nem API da concessionária. A abrangência se descobre no WhatsApp | Mapa ao vivo com sensores âncora e relatos |
| Sem diagnóstico | Ninguém cruza a queda com vento, chuva e chamados de árvore | Agente com motor de causa: causa provável, confiança e evidências |
| Sem prova | O síndico não tem registro confiável de início, duração e impacto | Registro independente, só de acréscimo, que serve para ressarcimento |
| Essencial parado | Bomba d'água, elevador e portão param | Gravidade e autonomia da bateria no relatório. O dimensionamento da bateria é visão (fora do build) |

## Recorte: Laranjeiras, rede aérea

O MVP começa em **Laranjeiras**, que tem rede aérea. Lá, árvore, vento e chuva explicam boa parte das quedas (O Globo, 15/10/2025). O tio do Ichiro é síndico num prédio de Laranjeiras e é o usuário real. O prédio é administrado pela Masset, mas ainda não há conversa nem parceria com ela.

O tipo de rede muda as causas prováveis. Esse mapeamento vem de conhecimento geral e está a confirmar:

| Tipo de rede | Bairros | Causas mais prováveis |
|---|---|---|
| Aérea | Laranjeiras, Cosme Velho, Gávea, Jardim Botânico, Humaitá, Santa Teresa | Árvore e galhos na fiação, vento, chuva forte, raio |
| Subterrânea em boa parte | Copacabana, Ipanema, Leblon | Sobrecarga no calor, água e falhas em câmaras |
| Qualquer uma | Toda a Zona Sul | Desgaste, manutenção programada, furto de cabos (fora do escopo) |

## Números com fonte (reconferir antes de publicar)

| Número | Fonte | Uso |
|---|---|---|
| Apagão de mais de 45 h em Copacabana e Leme, jan/2026; multa judicial de R$200 mil por dia à Light | cenarioenergia.com.br, 06/01/2026 | Gancho do pitch e README |
| Vendaval de 29/07/2026: 1,1 milhão de clientes sem luz e 346 árvores derrubadas; a ANEEL fiscalizou a Light | Agência Brasil e gov.br/aneel | Gancho, backtest, README |
| 29/07/2026: **0,0 mm de chuva** em todas as estações e **vento máximo de 60,4 km/h no Vidigal** | Alerta Rio (snapshot baixado em 28/11) | Evidência real da demo |
| R$1,12 bilhão em compensações por falta de luz no Brasil em 2024 (27,3 milhões de compensações) | Cenário Energia, abr/2025, com dados da ANEEL | "Por que agora" |
| DEC de 10,24 h e FEC de 4,89 no Brasil em 2024 | Canal Solar, com dados da ANEEL | Contexto |
| Multa da ANEEL de R$28,3 mi à Light por 39.930 interrupções acima de 24 h | Canal Solar | Resposta à banca |
| DEC da Light em 12 meses: 6,53 h, contra limite de 6,80 h | Cenário Energia, mai/2026 | A Light opera colada no teto |
| Quedas repetidas em Laranjeiras, out/2025 | O Globo, 15/10/2025 | Caso do backtest |

Do síndico de Laranjeiras: **a entrevista ainda não foi registrada nos docs** (roteiro em https://claude.ai/artifact/G97SQkHDUhchDpqHx9cNJy). O Ichiro vai fazer a entrevista. Até lá, os cartões do slide ficam com "preencher após entrevista" e nada sobre ele entra no README; nunca estimar a frase ou os números.

## O que não dizer

- **Não citar o INMET.** Ele ficou fora do ar na coleta; vento e chuva vêm do Alerta Rio.
- Não dizer "fase 1" e "fase 2" no pitch.
- Não prometer previsão de volta da energia. Só repassamos previsão oficial (concessionária ou agenda de manutenção).
- Não apresentar número do cenário simulado (18 pontos, 9 prédios, 85%, chamado 1746 a 300 m) como dado real.
- Não dizer que prevenimos todas as causas. Raio e temporal são resiliência; furto de cabos está fora.

## Personas (hipóteses a validar)

| Persona | Papel | Dor principal |
|---|---|---|
| Síndica Marta | Compradora (prédio de 40 a 80 unidades) | Ligações de moradores, bomba parada, nenhuma prova |
| Zelador João | Operador | Não sabe se é da rua ou do prédio |
| Dona Lia | Moradora com equipamento médico elétrico | Risco à saúde; vira prioridade no relatório (só uma contagem, com consentimento) |
| Seu Carlos | Morador sem assinatura (camada gratuita) | Sem saber por quê nem até quando; reclamação sozinha não pesa |
| Operador da concessionária | Recebe a ocorrência (proposta, mockada) | Descobre a abrangência tarde |
| Comlurb | Recebe pedido de desobstrução ou poda | Chamados vagos e duplicados |
