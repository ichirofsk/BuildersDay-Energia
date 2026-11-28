# 13 · Pivô (28/11, 11h50): da concessionária para a prova e a ação conjunta

**Este arquivo prevalece sobre qualquer outro `.md` de `docs/` onde houver conflito**, abaixo só das regras oficiais do evento (`readmefirst.md` §2). Decidido pelo Ichiro em 28/11, às 11h50.

## 1. O que mudou, em uma frase

**O cliente é o condomínio e a administradora, não a concessionária.** O sensor, a detecção, a causa e o relatório continuam, e viram a **camada de prova**. O fluxo agêntico agora termina em quatro entregas para o condomínio: o dossiê do prejuízo, os casos semelhantes, a ação conjunta entre prédios e a escada de reclamação.

## 2. Por quê

- Vender para a Light é improvável: ela tem controle regulatório próprio e nenhum motivo para pagar por um registro que a cobra.
- O prejuízo da falta de luz cai no condomínio e no morador (bomba, elevador, portão, eletrodomésticos queimados, comida perdida), e quase nunca é ressarcido, porque falta prova e falta fôlego.
- **Um prédio sozinho é fraco. Vários prédios do mesmo trecho, com a mesma prova medida, são fortes.** É aí que o agente gera valor: cruzar a queda medida pelo sensor com os prédios atingidos e com casos parecidos que já aconteceram.

## 3. O fluxo agêntico novo

```
sensor + síndico + relatos  →  detecção e causa (igual)  →  relatório (igual)
        →  (1) dossiê do prejuízo
        →  (2) casos semelhantes
        →  (3) ação conjunta entre prédios
        →  (4) escada de reclamação: administrativo → advogado ou associação parceira
```

O agente decide os passos: quais prédios entram na ação conjunta, quais casos são parecidos, em que degrau da escada o caso está e o que falta de prova. **Quem decide agir é o síndico.** O produto nunca dá conselho jurídico nem capta cliente para si (regras da OAB); ele organiza a prova, e o advogado decide o formato.

### (0) Por que a causa importa: "por que isso fortalece seu caso"

Para o síndico, saber por que a luz caiu só vale se ajudar o caso. E ajuda, em duas direções. A tela principal do síndico é **"seu caso"**, e a causa aparece ali com o título "Por que isso fortalece seu caso".

1. **Derruba a defesa de força maior.** A distribuidora costuma alegar caso fortuito ou força maior (temporal, árvore). O motor transforma a causa em evidência contra essa defesa:
   - **Vegetação na rede é fortuito interno**, risco da atividade da distribuidora, segundo o TJRJ (J08 em `dataset/jurisprudencia.csv`, 05/12/2024, contra a Ampla). Causa `arvore` vira argumento a favor do condomínio, não contra.
   - **Pedidos de poda no 1746 perto do trecho, abertos antes da queda**, mostram que o risco era conhecido (contar só o que o recorte do 1746 trouxer, com data e distância).
   - **Vento medido** pelo Alerta Rio na hora da queda, para comparar com o "temporal" alegado. O produto mostra a medida e a fonte; não diz "não foi temporal" sem uma régua com fonte.
   - **Quedas repetidas no mesmo trecho**, medidas pelo sensor, que apontam falha de manutenção (o histórico de instabilidades foi usado como prova em J03).
   - **Laudo independente:** J12 é desfavorável porque um laudo unilateral não provou o nexo. O registro medido por sensores do bairro, com hash e horário, é o que falta nesse caso.
2. **Filtra o que não tem pedido.** Falha local (um prédio só, regra R3) é problema interno do prédio: o agente avisa o zelador e **não** abre dossiê contra a distribuidora. Manutenção programada (R2) dentro da janela anunciada também não abre. Assim o agente não gasta o síndico com caso fraco.

O agente nunca escreve que o condomínio "vai ganhar" nem dá parecer: ele lista as evidências, cada uma com fonte, e os casos públicos onde um argumento parecido apareceu.

### (1) Dossiê do prejuízo

Um documento por prédio e por queda, gerado pelo agente a partir do relatório:
- **Medido:** início, volta e duração (sensor âncora), trechos e prédios afetados, causa provável com as fontes e a confiança, protocolo enviado à concessionária, linha do tempo do registro independente.
- **Preenchido pelo síndico:** danos (equipamento queimado, bomba, elevador, comida, contratação de gerador), valores, notas fiscais e fotos. Campos em branco, nunca estimados pelo agente; vazio, a tela diz "Ainda não informado", nunca R$ 0.
- **Selo:** "registro independente, medido por sensores do bairro". O hash e o horário de cada evento ficam no registro só de acréscimo.

### (2) Casos semelhantes

- Base **pequena, coletada à mão**, de decisões **públicas e reais** sobre dano por falta de energia no Rio (por exemplo, consultadas no site do tribunal e copiadas uma a uma, com o número do processo e o link). **Nada de scraping** (regra do evento). **Nunca inventar decisão.**
- Cada caso tem: número do processo, tribunal, data, resumo de uma linha, tipo de dano, resultado e link.
- Na tela, o rótulo é "Amostra de casos públicos, coletada à mão; não é aconselhamento jurídico".
- **Amostra pronta (28/11, 12h):** 13 decisões públicas lidas na fonte, em `dataset/jurisprudencia.csv`, com os limites em `dataset/jurisprudencia.md` (números do LegJur mascarados, só J01 e J13 nomeiam a Light, muitos casos são de seguradora, sem STJ verificado). No dia, o recorte vai para `/data`, e é ele que `buscar_casos_semelhantes` lê.
- Se a amostra sumir, a área aparece como placeholder rotulado "exemplo", sem número de processo nem resultado.
- O agente só aponta semelhança (mesmo tipo de causa, mesmo tipo de dano, duração parecida); não prevê resultado.

### (3) Ação conjunta

- **Na tela, o caso do prédio sozinho vem primeiro** ("Seu pedido de ressarcimento", com a escada), depois os casos semelhantes, e a ação conjunta fica no fim como **reforço opcional**. No build ela continua P0 e não sai no corte.
- O agente agrupa os prédios atingidos pela mesma queda (mesmo incidente e mesmos trechos; o trecho fica no back, o síndico vê "mesmo trecho da rede") e oferece: **"8 outros prédios tiveram a mesma queda. Quer agir junto?"**
- Cada síndico entra com um toque. O agente consolida os dossiês num **dossiê conjunto** (mesma prova medida, danos somados por prédio).
- No cenário da demo, os prédios são os 9 do trafo-lrj-07 e do trafo-lrj-08, e os nomes são simulados.

### (4) Escada de reclamação

1. **Administrativo, primeiro:** pedido de ressarcimento de danos elétricos à distribuidora; depois a ouvidoria da distribuidora; depois ANEEL e Procon. O agente prepara cada pedido com o dossiê, e o síndico envia. Os prazos vêm da REN ANEEL 1.000/2021. Um resumo, lido no IDEC e na AGR-GO, está em `dataset/jurisprudencia.md` (pedido em até 5 anos, rito simplificado em até 90 dias; vistoria em 10 dias, 1 dia útil para perecível; resposta em 15 dias; pagamento em 20 dias; só grupo B). **O texto oficial não foi conferido:** na tela, citar "segundo resumo do IDEC" ou conferir o artigo antes. Consertar o equipamento antes da vistoria pode derrubar o pedido.
2. **Judicial, por fora do produto:** se o administrativo não resolver, o caso é **encaminhado a um advogado ou associação parceira**, com o dossiê conjunto. O produto não escolhe o tipo de ação nem orienta juridicamente.

Os prazos de 30 min e 2 h do escalonamento operacional (cobrança à concessionária) continuam valendo para o **aviso** da queda, como parte da trilha de prova.

## 4. O que sai do build e o que entra

| Sai (fica como roadmap ou some da demo) | Entra no build |
|---|---|
| Centro de operações da concessionária: fila priorizada, SLA visual, "Despachar equipe", KPIs, mapa de calor, trechos recorrentes, saúde dos sensores (P2) | **Tela Dossiê** (medido + campos do síndico + selo) |
| "Aceitar", "Despachar" e "Fechar com causa real" como fluxo principal | **Tela Ação conjunta** (prédios do mesmo incidente, entrar com um toque, dossiê conjunto) |
| | **Casos semelhantes** (amostra coletada à mão, ou placeholder "exemplo") |
| | **Escada de reclamação** no relatório (degrau atual, pedido pronto, "encaminhar a advogado parceiro") |

**Fica, como trilha de prova:** o envio da ocorrência à concessionária (`POST /ocorrencias`, mock rotulado) e o protocolo. A concessionária vira **destinatário** da reclamação, não cliente. O painel da concessionária pode continuar como uma lista simples de ocorrências recebidas, se já estiver pronto; não se gasta mais tempo nele.

## 5. Contrato (proposta v1.3, aditiva; validar com o Samuel)

Nada da v1.1 e v1.2 muda. Entram, como proposta:
- `GET /dossies/{ocorrencia_id}?predio_id=...`: o dossiê medido de um prédio.
- `PATCH /dossies/{ocorrencia_id}`: o síndico preenche `danos[]` `{tipo, descricao, valor_estimado_pelo_sindico, comprovante_url}`.
- `GET /acao-conjunta/{incidente_id}`: `predios[]` `{predio_id, nome_simulado, aderiu}`, `dossie_conjunto_url`.
- `POST /acao-conjunta/{incidente_id}/adesao`: `{predio_id}`.
- `GET /casos-semelhantes?categoria=...&dano=...`: `casos[]` `{processo, tribunal, data, resumo, tipo_dano, resultado, link, exemplo: true|false}`.
- Mensagem nova no WebSocket: `acao_conjunta_atualizada`.

Registrar no changelog de `boaspraticas.md` §4.1 quando o Samuel validar.

## 6. Ferramentas do agente (ideias para o prompt escrito no dia)

Além das 17 ferramentas anteriores (o `06` reescrito, em 28/11 12h15, organiza as 21 pelos 6 passos da missão do caso): `montar_dossie` (gera o dossiê do prédio a partir do relatório), `buscar_casos_semelhantes` (lê a amostra em `/data`, só casos reais coletados; devolve `exemplo: true` se a base estiver vazia), `propor_acao_conjunta` (agrupa os prédios do incidente), `preparar_pedido_ressarcimento` (prepara o pedido administrativo à distribuidora, a ouvidoria, ANEEL ou Procon, conforme o degrau). `preparar_escalonamento` continua para ANEEL e Procon. Nenhuma ferramenta escreve parecer jurídico.

## 7. Negócio

- **Quem paga:** o condomínio, via administradora (assinatura, mesma regra de preço por R$/m²). A administradora ganha um argumento de serviço para a carteira inteira.
- **Parcerias:** advogados e associações de consumidores recebem casos com prova organizada; o modelo de remuneração com eles segue as regras da OAB e fica para depois do evento.
- **Roadmap, não moat:** com a base de quedas medidas, chegar a outras concessionárias com menos controle regulatório. Fala do pitch: "isso é roadmap; hoje defendemos o que já fazemos: a prova e a ação conjunta".
- Seguradoras continuam como canal possível (prova de hora e duração para sinistro).
- **Seguradora e direito de regresso (modelo possível, roadmap, não moat; verificado em 28/11):** quem paga o sinistro pode cobrar da distribuidora (Lei 15.040/2024 art. 94, em vigor desde dez/2025; Súmula 188 do STF), mas precisa provar o nexo causal, porque não herda a inversão do ônus do CDC (STJ Tema 1282, J15). Por isso a prova independente vale para ela: (1) dossiê B2B para instruir o regresso; (2) canal de venda junto do seguro condominial. Limites: laudo unilateral já foi derrubado (J12), consertar antes da vistoria pode prejudicar o pedido, o regresso vai só até o valor pago, e J14 (sem pedido administrativo prévio) é decisão isolada. Detalhe em `dataset/jurisprudencia.md`. Sem número de receita e sem parecer jurídico.
- **Tese de valor (Plácido, 28/11, 13h): hoje a distribuidora é juiz e parte.** Quando falta luz e algo queima, quem diz se houve perturbação na rede é o sistema da própria distribuidora, e o condomínio depende da parte contrária para provar o próprio prejuízo. O registro do sensor é a prova **do condomínio**, e é isso que ele sente desde a primeira mensagem: está amparado, com mais segurança de receber.
- **Ação conjunta só entre assinantes (decidido em 28/11, 13h).** Cobrir os prédios vizinhos é questão de venda, não de fluxo: a administradora traz a carteira inteira, então os prédios da mesma região entram juntos. Na visão, todos os prédios da área afetada são clientes e participam da ação conjunta.
- **Roadmap do sensor (só documentar):** o surto que queima elevador e bomba costuma vir no religamento. Em produção, o sensor aumenta a frequência de medição da tensão nos minutos depois da volta, que é o dado que sustenta um pedido por equipamento queimado. Não entra no build.

## 8. Pitch (6 min)

Frase nova do produto: **"Um prédio sozinho não consegue provar nada. Nove prédios com a mesma prova medida conseguem."** O roteiro está em `11-pitch-e-banca.md`.

## 9. Riscos e como responder

- *"Isso é advocacia?"* Não. O produto mede, organiza e prepara pedidos administrativos que o próprio síndico envia. O judicial é do advogado parceiro.
- *"Os casos são reais?"* Só os coletados à mão, com link público. Se a amostra estiver vazia, a tela diz "exemplo".
- *"E a Light?"* Vira destinatária da reclamação. Vender para concessionárias com menos controle regulatório é roadmap.
