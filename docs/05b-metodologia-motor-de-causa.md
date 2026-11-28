# 05b · Metodologia do motor de causa (cópia integral do doc, 28/11)

2026-11-28 · @Evandro Ichiro Fuse Sakai

> Cópia do doc https://claude.ai/artifact/MH65ZcJkhKfnob12UFp17A, feita na revisão final. A única mudança é `foto_morador` na seção 9, com a regra de auditoria. Resumo para quem tem pressa: `05-motor-de-causa.md`.

O motor de causa estima a probabilidade de cada causa de uma queda de energia combinando regras determinísticas, um classificador Naive Bayes com prior por trecho e um LLM que só orquestra e explica. Nenhum número é inventado pelo LLM: cada porcentagem sai de uma fórmula, de uma tabela publicada neste documento e de dados públicos com procedência. Sem treino de modelo: o aprendizado é contagem bayesiana.

**Convenção deste documento:** todo valor marcado **[estimativa inicial]** foi escrito à mão a partir de heurísticas e será substituído pelo valor calibrado no backtest (seção 7). Valores sem a marca vêm de dados ou de definição.

## 1. Arquitetura em 3 camadas

Cada camada faz só o que sabe fazer bem: as regras resolvem os casos óbvios sem custo, o Bayes põe número no que é incerto, e o LLM decide o que buscar e traduz as contas para quem lê.

| Camada | O que faz | Quando decide | Saída |
| --- | --- | --- | --- |
| 1. Regras duras | Testa condições determinísticas na ordem R1 a R5 | Quando uma regra dispara; o incidente não segue para o Bayes | Classificação fechada, `confianca: null`, regra citada |
| 2. Naive Bayes | Calcula a posterior das 7 causas da rede a partir do prior do trecho e dos sinais | Sempre que nenhuma regra disparou | Posterior por causa, confiança reportada, contribuição de cada sinal |
| 3. LLM | Escolhe as fontes, chama as ferramentas, monta os sinais, chama o motor, explica e escreve o relatório | Nunca decide o número | JSON do contrato /ocorrencias e texto |

### Regras duras

| Regra | Condição | Resultado |
| --- | --- | --- |
| R1 Sinal perdido | Ponto sem heartbeat e sem `last_gasp` | Falha do sensor ou da comunicação, não queda. Não abre ocorrência; avisa o condomínio |
| R2 Manutenção programada | Queda dentro de uma janela da agenda da concessionária para a rua ou o trecho | `manutencao_programada`; não aciona como falha |
| R3 Um prédio só | Um prédio caiu e os outros pontos do mesmo trecho seguem energizados | `tipo_falha: local` |
| R4 Ponto único | O prédio é o único ponto do trecho e não há relatos | `tipo_falha: indeterminada` |
| R5 Relato isolado | Só relatos, que não convergem nem batem com sensor ou clima | Registra, não abre incidente |

Se nenhuma regra dispara, a falha é da rede e o Bayes disputa as 7 categorias: `arvore`, `raio`, `poste_caido`, `desgaste`, `sobrecarga`, `agua_camara` e `desconhecida`. A oitava categoria do contrato, `manutencao_programada`, só sai da R2.

### Fluxo de decisão

1. O agrupador entrega o incidente.
2. O LLM busca o estado do trecho e a agenda de manutenção, e o motor testa R1 a R5.
3. Se nenhuma regra disparou, o LLM busca clima, 1746 e histórico, monta os sinais e chama `calcular_probabilidades`.
4. Se a causa mais provável tem 50% ou mais, o agente gera o relatório e aciona a concessionária (e a Comlurb, se for árvore).
5. Abaixo de 50%, a falha da rede é reportada à concessionária com "causa em investigação", e o agente pede foto e busca as fontes que faltaram. Depois recalcula.
6. Quando a energia volta e a causa é confirmada, a contagem do trecho é atualizada (seção 3).

O limiar de 50% marca o ponto em que a causa mais provável tem mais chance de estar certa do que todas as outras somadas. A falha da rede sempre é reportada, porque a queda independe da causa. O que espera a investigação é só o pedido à Comlurb.

### Tipo de pedido de árvore

Quando a causa é árvore, o pedido à Comlurb segue uma escada, e a remoção nunca é a primeira opção. O princípio, que também é a frase do pitch: "protegemos a rede e a arborização".

| Tipo de pedido | Quando | O que pede |
| --- | --- | --- |
| desobstrucao_rede | Galho ou árvore já sobre a fiação durante a queda | Retirar só o que está na rede, para religar |
| poda_afastamento (padrão) | Galho próximo à fiação, vento previsto ou quedas recorrentes por árvore no trecho | Afastar a copa da rede, preservando a árvore |
| poda_limpeza | Galhos secos ou quebrados na copa | Retirar os galhos mortos |
| avaliacao_remocao | Só com evidência de árvore morta, doente, inclinada ou caída: foto do síndico ou chamado 1746 de risco | Avaliação técnica. A remoção depende da Fundação Parques e Jardins |

O motor não escolhe o tipo de pedido: ele só diz se a causa é árvore. Quem escolhe é o agente, por essa regra, e a evidência que justificou o tipo entra no pedido e na prova.

## 2. Notação e fórmulas

A posterior de cada causa é o prior do trecho vezes a verossimilhança dos sinais, normalizada para somar 1.

| Símbolo | Significado |
| --- | --- |
| t | Trecho de rede (transformador ou circuito), identificado por `trecho_id` |
| c | Causa, uma das K = 7 categorias da rede |
| s = (s₁, …, s₈) | Vetor de sinais binários do incidente; cada sᵢ vale 1, 0 ou sem_dado |
| πₜ(c) | Prior base do trecho, vindo dos dados públicos (seção 3) |
| nₜ(c) | Causas confirmadas no trecho t (contagem) |
| k | Força do prior, em "quedas equivalentes" |
| θᵢc | Verossimilhança P(sᵢ = 1 \| c), da tabela da seção 4 |
| β | Expoente de temperatura, calibrado no backtest |
| τ | Teto de confiança sem confirmação direta |

**Prior preditivo do trecho** (Dirichlet-multinomial, seção 3):

```latex
P_t(c) = \frac{k\,\pi_t(c) + n_t(c)}{k + \sum_{c'} n_t(c')}
```

**Verossimilhança de cada sinal** (Bernoulli):

```latex
P(s_i \mid c) = \theta_{ic}^{\,s_i}\,(1-\theta_{ic})^{\,1-s_i}
```

**Posterior** (Naive Bayes com temperatura), em que O é o conjunto de sinais observados:

```latex
P(c \mid s) = \frac{P_t(c)\,\left[\prod_{i \in O} P(s_i \mid c)\right]^{\beta}}{\sum_{c'} P_t(c')\,\left[\prod_{i \in O} P(s_i \mid c')\right]^{\beta}}
```

**Confiança reportada**, para c* = argmax P(c | s):

```latex
\mathrm{conf} = \begin{cases} \min\{P(c^* \mid s),\ \tau\} & \text{sem confirmação direta} \\ P(c^* \mid s) & \text{com foto ou causa da concessionária} \end{cases}
```

Três propriedades que importam para a auditoria:

- **Sinal sem dado sai do produto.** Isso é a marginalização exata no Naive Bayes, porque a soma de P(sᵢ | c) sobre sᵢ ∈ {0, 1} é 1. Uma fonte fora do ar não vira evidência contra nenhuma causa.
- **Cada sinal tem um peso legível.** Em escala logarítmica, a posterior é o log do prior mais a soma das contribuições log P(sᵢ | c). A razão de verossimilhança entre duas causas, θᵢc / θᵢc', diz quantas vezes um sinal favorece uma sobre a outra. É isso que o LLM explica.
- **Valores iniciais:** β = 1 e τ = 0,85 **[estimativa inicial]**. β < 1 corrige a superconfiança do Naive Bayes (seção 8) e é ajustado no backtest; o teto τ existe enquanto β não está calibrado.

## 3. Prior por trecho: de onde vem cada número

O prior de um trecho sai de três bases públicas já baixadas (pasta `Legacy/dataset`) e das confirmações do próprio produto, em quatro passos.

### Passo A. Conjunto ANEEL e tipo de rede

Cada trecho é ligado a um conjunto elétrico da Light (`LIGHT SESA` nos dados da ANEEL). Os nomes dos conjuntos já trazem o tipo de rede, por exemplo 15022 HUMAITA AEREO e 15059 HUMAITA SUBTERRANEO, e é daqui que sai `tipo_rede`.

- Não existe conjunto "Laranjeiras". Os candidatos são 15078 SAMARITANO AEREO URBANO e 15022 HUMAITA AEREO, um palpite pela geografia **a confirmar**.
- 15012 COPACABANA e 14992 LEBLON não têm sufixo de tipo de rede, e o tipo deles fica **a confirmar**.

### Passo B. Frequência de causas no conjunto, com Laplace

A base de Interrupções de Energia Elétrica da ANEEL (2024 a 2026) tem uma linha por interrupção, com conjunto, início, fim, causa e consumidores. Mapeamos o campo de causa da ANEEL para as 7 categorias com o dicionário de dados em PDF (vegetação para `arvore`, descarga atmosférica para `raio`, abalroamento para `poste_caido`, falha de equipamento para `desgaste`, sobrecarga para `sobrecarga`, inundação para `agua_camara`, causa indeterminada e as demais para `desconhecida`). Os nomes exatos dos códigos estão **a conferir no dicionário**. Interrupções programadas ficam fora, porque a R2 já trata delas.

Com N_g(c) interrupções da causa c no conjunto g e N_g no total:

```latex
\pi_g(c) = \frac{N_g(c) + 1}{N_g + K}, \qquad K = 7
```

O +1 é a suavização de Laplace: nenhuma causa fica com probabilidade zero só porque não apareceu nos três anos. Se um conjunto tem poucas interrupções (menos de 30, **[estimativa inicial]**), usamos as contagens somadas de todos os conjuntos da Zona Sul com o mesmo tipo de rede.

### Passo C. Ajuste local pelos chamados de árvore do 1746

O arquivo do 1746 tem 13.358 chamados de poda e de queda ou remoção de árvore em 18 bairros da Zona Sul, de 2024 a 2026, com latitude e longitude. Ele diz onde há mais árvore problemática dentro do conjunto, que é uma área grande. Para o trecho t, com aₜ chamados num raio de 200 m em 24 meses e ā a média dos trechos do mesmo bairro:

```latex
r_t = \frac{a_t + 1}{\bar a + 1}, \qquad \pi_t(\text{arvore}) \propto \pi_g(\text{arvore}) \cdot \operatorname{clip}(r_t,\ 0{,}5,\ 2)^{\gamma}
```

Depois renormaliza para somar 1. O expoente γ = 0,5 e o raio de 200 m são **[estimativa inicial]**. O γ fica abaixo de 1 porque as interrupções da ANEEL já contam a vegetação, e o 1746 não deve ser contado duas vezes. O clip limita o efeito porque o 1746 mede quanto o bairro reclama, não só quantas árvores existem.

### Passo D. Aprendizado com as confirmações (Dirichlet-multinomial)

Tratamos a distribuição de causas do trecho, pₜ, como desconhecida, com prior Dirichlet de parâmetros α = k·πₜ. Cada causa confirmada é uma observação multinomial. A Dirichlet é conjugada da multinomial, então a posterior continua Dirichlet e o aprendizado vira soma:

```latex
p_t \sim \mathrm{Dir}(k\,\pi_t) \;\;\Rightarrow\;\; p_t \mid n_t \sim \mathrm{Dir}(k\,\pi_t + n_t), \qquad P_t(c) = \mathbb{E}[p_t(c) \mid n_t] = \frac{k\,\pi_t(c) + n_t(c)}{k + N_t}
```

- **Atualização:** a cada causa confirmada, nₜ(c) += w, com w = 1 para foto ou causa registrada pela concessionária e w = 0,5 para o síndico sem foto **[estimativa inicial]**. Nada mais muda. Não há treino.
- **Leitura de k:** k = 10 **[estimativa inicial]** significa que o prior pesa como 10 quedas observadas. Depois de 10 confirmações no trecho, o histórico próprio e os dados públicos pesam igual.
- **Ligação com Laplace:** Laplace é o caso particular da Dirichlet com α = 1 para todas as causas. Usamos o Laplace no conjunto (passo B), onde há muitos dados, e uma Dirichlet informada no trecho, onde há poucos.

### Prior base até os dados serem processados

Até o passo B rodar sobre a base da ANEEL, o motor usa esta tabela **[estimativa inicial]**, escrita a partir das causas mais comuns por tipo de rede descritas no PRD.

| Causa | Rede aérea | Rede subterrânea |
| --- | --- | --- |
| arvore | 0,30 | 0,02 |
| raio | 0,10 | 0,02 |
| poste_caido | 0,10 | 0,02 |
| desgaste | 0,25 | 0,25 |
| sobrecarga | 0,05 | 0,30 |
| agua_camara | 0,01 | 0,20 |
| desconhecida | 0,19 | 0,19 |

## 4. Sinais e verossimilhanças

Oito sinais binários alimentam o Bayes. O tipo de rede não é sinal: ele já entra no prior (seção 3), e contá-lo de novo dobraria o seu peso.

### Discretização

Todos os limiares são **[estimativa inicial]**. A coluna "Por que este corte" diz de onde veio o ponto de partida.

| Sinal | Vale 1 quando | Fonte | Por que este corte |
| --- | --- | --- | --- |
| v vento forte | Vento máximo ≥ 50 km/h nas 2 h antes do corte, na estação mais próxima com anemômetro funcionando | Alerta Rio meteorológicas (VelVento) | 50 km/h é o início do grau 7 da escala Beaufort ("vento forte"); galhos grandes quebram a partir do grau 8, 62 km/h. Conferir se o VelVento do Alerta Rio é média ou rajada: rajada exige limiar maior |
| c chuva forte | Chuva ≥ 15 mm na última hora antes do corte | Alerta Rio pluviométrica mais próxima (Laranjeiras = estação 31) | Fica entre os cortes de chuva moderada e forte usados pelo Alerta Rio (25 mm/h para forte, a conferir). O backtest escolhe entre 15 e 25 |
| p pico de tensão | `tensao_v` acima de 133 V nos 5 min antes do `last_gasp` | Sensor âncora | 133 V é o teto da faixa adequada para 127 V no PRODIST Módulo 8 (a conferir) |
| s simultaneidade | 2 ou mais trechos com `last_gasp` em até 2 min | Agrupador | Mesma janela do agrupador; falha de um equipamento costuma afetar um trecho só |
| q calor e pico | Temperatura ≥ 32 °C e corte entre 18h e 22h | Alerta Rio meteorológicas | Horário de pico de consumo residencial com ar-condicionado ligado |
| a chamado 1746 | Chamado de árvore (queda, remoção ou poda) a até 500 m, aberto entre 6 h antes e 2 h depois do corte | 1746 (data.rio) | Quem vê a árvore caída liga depois da queda, por isso a janela vai além do corte |
| i instabilidade prévia | 3 ou mais oscilações ou microinterrupções, ou tensão fora de 117 a 133 V, na hora anterior em pontos do trecho | Sensor âncora | Sinal clássico de conexão ou equipamento desgastado |
| b tensão baixa | Tensão abaixo de 117 V nos 15 min antes do corte | Sensor âncora | Piso da faixa adequada para 127 V no PRODIST (a conferir); carga alta derruba a tensão |

Sinal cuja fonte falhou vira sem_dado e sai do produto (seção 2). Os sinais p, s, i e b dependem dos sensores âncora e não existem no histórico público; o backtest só calibra v, c, q e a.

### Tabela de verossimilhanças θ = P(sinal = 1 | causa)

Toda a tabela é **[estimativa inicial]**, escrita à mão a partir das assinaturas de causa da Documentação geral.

| Sinal | arvore | raio | poste_caido | desgaste | sobrecarga | agua_camara | desconhecida |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v vento forte | 0,70 | 0,40 | 0,30 | 0,10 | 0,05 | 0,15 | 0,10 |
| c chuva forte | 0,40 | 0,70 | 0,15 | 0,10 | 0,05 | 0,80 | 0,10 |
| p pico de tensão | 0,10 | 0,70 | 0,10 | 0,20 | 0,05 | 0,10 | 0,05 |
| s simultaneidade | 0,50 | 0,40 | 0,30 | 0,10 | 0,30 | 0,20 | 0,10 |
| q calor e pico | 0,10 | 0,20 | 0,10 | 0,20 | 0,70 | 0,05 | 0,10 |
| a chamado 1746 | 0,60 | 0,15 | 0,20 | 0,10 | 0,05 | 0,10 | 0,10 |
| i instabilidade prévia | 0,05 | 0,05 | 0,05 | 0,70 | 0,40 | 0,10 | 0,10 |
| b tensão baixa | 0,05 | 0,05 | 0,05 | 0,30 | 0,70 | 0,05 | 0,05 |

### Justificativa dos valores

Dois princípios valem para a tabela toda:

- **Causa ligada ao sinal:** θ alto, mas abaixo de 0,9, porque toda assinatura falha às vezes (árvore podre cai sem vento; o sensor pode não captar um surto entre dois heartbeats).
- **Causa sem ligação com o sinal:** θ igual à frequência do sinal num dia qualquer, entre 0,05 e 0,10. Assim o sinal não favorece nem penaliza essa causa além do acaso. A frequência real de cada sinal será medida no Alerta Rio e no 1746.

Por sinal:

- **v vento forte.** Árvore 0,70: o vento quebra galhos e derruba árvores, e o vendaval de 29/07/2026 derrubou 346 árvores. Raio 0,40: tempestades trazem rajadas, mas nem todas. Poste caído 0,30: parte dos postes cai por árvore e vento, parte por batida de carro. Água na câmara 0,15: temporais às vezes vêm com vento.
- **c chuva forte.** Água na câmara 0,80: água na câmara quase sempre vem depois de chuva forte ou alagamento. Raio 0,70: raio vem de tempestade convectiva, que chove muito. Árvore 0,40: solo encharcado e copa pesada ajudam a árvore a cair, mas o vendaval de 29/07 derrubou árvores com 0,0 mm de chuva.
- **p pico de tensão.** Raio 0,70: surto antes do desligamento é a assinatura do raio na Documentação geral; fica em 0,70 porque a amostragem do heartbeat perde transientes. Desgaste 0,20: conexão ruim também gera sobretensão.
- **s simultaneidade.** Árvore 0,50: árvore grande atinge mais de um circuito ou desarma o alimentador. Raio 0,40 e sobrecarga 0,30: desarmam o alimentador inteiro. Desgaste 0,10: a falha costuma ser de um equipamento, num trecho só.
- **q calor e pico.** Sobrecarga 0,70: é a própria definição da causa. Raio 0,20: temporal de verão no fim da tarde. Desgaste 0,20: calor acelera a falha de transformador velho.
- **a chamado 1746.** Árvore 0,60: se a árvore caiu na rede, alguém tende a abrir chamado, mas nem sempre a tempo. Poste caído 0,20: árvore derruba poste. Raio 0,15: o mesmo temporal derruba árvores longe da rede.
- **i instabilidade prévia.** Desgaste 0,70: é a assinatura do desgaste. Sobrecarga 0,40: a tensão oscila com carga alta.
- **b tensão baixa.** Sobrecarga 0,70: carga alta derruba a tensão antes do desarme. Desgaste 0,30: equipamento degradado também perde tensão.

**Como ler a tabela:** a razão entre duas colunas é o fator de Bayes do sinal. Vento forte, por exemplo, é 0,70 / 0,30 ≈ 2,3 vezes mais provável com árvore do que com poste caído, e 0,70 / 0,10 = 7 vezes mais do que com desgaste.

## 5. Exemplo trabalhado: vendaval de 29/07/2026

No cenário da demo, o motor dá árvore com 97,6% de posterior, reportada como 85% pelo teto, e aciona a concessionária e a Comlurb.

**O que é dado real e o que é simulado.** Do snapshot real do Alerta Rio: não choveu (0,0 mm em todas as estações meteorológicas) e o vento máximo foi de 60,4 km/h no Vidigal, a estação mais próxima da Zona Sul com anemômetro funcionando (o Jardim Botânico estava sem dado). Do cenário simulado: o trecho `trafo-lrj-07` em rede aérea, a queda simultânea de dois trechos, o chamado 1746 a 300 m, a densidade de chamados do trecho e as 3 confirmações anteriores. O chamado 1746 do dia deve ser conferido no arquivo real antes da demo.

### Passo 1. Regras duras

Nenhuma dispara: sem manutenção programada para Laranjeiras no dia, 9 prédios caíram, e todos os pontos têm `last_gasp`. O incidente vai para o Bayes.

### Passo 2. Prior do trecho

1. Prior base de rede aérea (tabela da seção 3).
2. Ajuste 1746: o trecho tem o dobro da média de chamados de árvore do bairro, rₜ = 2, então árvore é multiplicada por 2^0,5 ≈ 1,414 e tudo é renormalizado (soma antes de normalizar: 1,124).
3. Dirichlet com k = 10 e histórico do trecho: 2 quedas confirmadas por árvore e 1 por desgaste, Nₜ = 3.

| Causa | Base aérea | πₜ após 1746 | α = 10·πₜ + nₜ | Pₜ(c) = α / 13 |
| --- | --- | --- | --- | --- |
| arvore | 0,30 | 0,377 | 3,774 + 2 = 5,774 | 0,444 |
| raio | 0,10 | 0,089 | 0,889 | 0,068 |
| poste_caido | 0,10 | 0,089 | 0,889 | 0,068 |
| desgaste | 0,25 | 0,222 | 2,224 + 1 = 3,224 | 0,248 |
| sobrecarga | 0,05 | 0,044 | 0,445 | 0,034 |
| agua_camara | 0,01 | 0,009 | 0,089 | 0,007 |
| desconhecida | 0,19 | 0,169 | 1,690 | 0,130 |

### Passo 3. Sinais

v = 1 (60,4 km/h ≥ 50), c = 0 (0,0 mm), p = 0, s = 1 (dois trechos em 40 s), q = 0 (julho, 14h), a = 1, i = 0, b = 0.

### Passo 4. Verossimilhança e posterior

Para árvore, multiplicando θ quando o sinal vale 1 e 1 − θ quando vale 0, na ordem v, c, p, s, q, a, i, b:

```latex
L(\text{arvore}) = 0{,}70 \times 0{,}60 \times 0{,}90 \times 0{,}50 \times 0{,}90 \times 0{,}60 \times 0{,}95 \times 0{,}95 = 0{,}0921
```

| Causa | Pₜ(c) | L(c) | Pₜ(c) × L(c) | Posterior |
| --- | --- | --- | --- | --- |
| arvore | 0,444 | 0,09211 | 0,04091 | 97,6% |
| poste_caido | 0,068 | 0,01118 | 0,00077 | 1,8% |
| raio | 0,068 | 0,00156 | 0,00011 | 0,3% |
| desconhecida | 0,130 | 0,00066 | 0,00009 | 0,2% |
| desgaste | 0,248 | 0,00012 | 0,00003 | 0,1% |
| agua_camara | 0,007 | 0,00044 | 0,00000 | 0,0% |
| sobrecarga | 0,034 | 0,00004 | 0,00000 | 0,0% |

A soma da coluna Pₜ(c) × L(c) é 0,04191, e cada posterior é a linha dividida por ela.

### Passo 5. Confiança e decisão

Sem foto nem causa da concessionária, a confiança reportada é min(97,6%, 85%) = 85%. Como passa de 50%, o agente gera o relatório e aciona a concessionária e a Comlurb.

Os fatores de Bayes de árvore contra poste caído, a segunda causa, mostram o que pesou: o chamado 1746 vale 3,0 (0,60 / 0,20), o vento vale 2,3 (0,70 / 0,30) e a simultaneidade vale 1,7 (0,50 / 0,30). A ausência de chuva pesa levemente contra árvore, 0,71 (0,60 / 0,85).

### Sensibilidade: o que muda a conclusão

| Variação do cenário | Posterior de árvore | Decisão |
| --- | --- | --- |
| Cenário base | 97,6% | Aciona (conf. 85%) |
| Sem chamado 1746 perto | 85,2% | Aciona (conf. 85%) |
| Vento sem dado (estação fora do ar) | 93,6% | Aciona (conf. 85%) |
| Vento abaixo de 50 km/h na estação perto | 85,3% | Aciona (conf. 85%) |
| Vento abaixo de 50 e sem chamado 1746 | 39,4% (poste 24,0%, desconhecida 23,3%) | Investiga: pede foto, sem Comlurb |
| Com β = 0,5 (temperatura) | 89,2% | Aciona (conf. 85%) |

A penúltima linha é o caso que justifica o limiar: só com o prior e a simultaneidade, o motor não sabe separar árvore de poste caído e pede mais evidência em vez de chutar. O exemplo antigo do prompt tinha chuva de 22 mm/h, o que não aconteceu em 29/07; ele foi corrigido.

## 6. Como chega no front

O síndico e a banca veem três linhas e um link; as contas completas ficam a um clique, para quem quiser auditar.

**Nível 1, o cartão do incidente (Luiz):**

- Causa provável: **Árvore sobre a rede, 85%**, com uma barra por causa: Árvore 85% · Poste caído 2% · Outras 1%.
- Por quê: "Vento de 60 km/h no Alerta Rio · chamado de árvore no 1746 a 300 m · dois trechos caíram juntos". São os 3 motivos de maior fator de Bayes, cada um com a fonte.
- Selo: "Estimativa. Confirmada quando o síndico mandar foto ou a concessionária fechar a ocorrência."
- Link: "Ver as contas".

**Nível 2, "Ver as contas":** o prior do trecho e de onde veio (conjunto ANEEL, densidade 1746, histórico), a lista de sinais com 1, 0 ou sem dado, a tabela de posteriores do passo 4 e a nota do teto de 85%. É a resposta de `calcular_probabilidades`, sem reescrever.

**Nível 3, este documento:** link no README do repositório, para a banca.

Regras de exibição:

- O cartão mostra a confiança reportada (85%), nunca a posterior crua (97,6%), que aparece só no nível 2 com o teto explicado.
- Abaixo de 50%, o cartão diz "Causa em investigação" e mostra as duas mais prováveis lado a lado.
- Causas com menos de 1% somam em "Outras".
- Sinal sem dado aparece como "sem dado", em cinza, e nunca como "não".

## 7. Plano de calibração no backtest

O backtest troca cada **[estimativa inicial]** por um valor medido, usando as interrupções da ANEEL de 2024 a 2026 como gabarito, e mede se as porcentagens do motor são honestas.

### Base de teste

1. **Eventos rotulados:** as interrupções não programadas da Light nos conjuntos da Zona Sul (base de Interrupções da ANEEL), com a causa mapeada para as 7 categorias.
2. **Sinais de cada evento:** v e q das estações meteorológicas do Alerta Rio, c da pluviométrica mais próxima, a do arquivo do 1746, s pela contagem de interrupções do mesmo conjunto em 2 min. Os sinais p, i e b não existem no histórico e ficam sem_dado.
3. **Divisão temporal:** calibrar em 2024 e 2025, testar em 2026. Nunca misturar os anos, para não vazar o futuro.
4. **Casos narrados:** vendaval de 29/07/2026, Copacabana e Leme em jan/2026, Laranjeiras em out/2025. Eles entram na demo e no README, mas a métrica vem da base inteira.

### Como cada parâmetro é estimado

- **Verossimilhanças θ (v, c, q, a):** contagem com Laplace no conjunto de calibração, θᵢc = (nᵢc + 1) / (n_c + 2), em que nᵢc é o número de eventos da causa c com o sinal i ligado.
- **Limiares:** para cada sinal, testar uma grade (vento 40, 50, 60 km/h; chuva 10, 15, 25 mm/h) e ficar com o de menor log-loss.
- **γ, k e β:** busca em grade minimizando o log-loss no conjunto de calibração.
- **Teto τ:** sai do motor quando β estiver calibrado e a curva de confiabilidade estiver na diagonal.

### Métricas

Para N eventos, K causas, pₙc a probabilidade dada pelo motor e yₙc = 1 se c foi a causa real:

```latex
\text{Brier} = \frac{1}{N} \sum_{n=1}^{N} \sum_{c=1}^{K} \left(p_{nc} - y_{nc}\right)^2 \qquad \text{LogLoss} = -\frac{1}{N} \sum_{n=1}^{N} \ln p_{n, y_n}
```

- **Brier score:** erro quadrático médio das probabilidades, de 0 (perfeito) a 2. Pune igualmente errar para mais e para menos.
- **Log-loss:** pune muito uma probabilidade baixa na causa certa. É a métrica que escolhe os parâmetros.
- **Curva de confiabilidade:** agrupar os eventos pela confiança da causa mais provável em faixas de 10% e, em cada faixa, comparar a confiança média com a taxa de acerto. Um motor honesto fica na diagonal: das vezes em que diz 80%, acerta 80%. O resumo num número é o erro de calibração esperado (ECE), a média ponderada da distância à diagonal.
- **Acerto top-1:** fração de eventos em que a causa mais provável é a real. É a métrica do PRD e a mais fácil de explicar no pitch.

### Linhas de base

O motor só vale a pena se bater as duas: (1) só o prior, sem sinais, e (2) a causa mais frequente do conjunto, sempre. Se não bater o prior sozinho, os sinais não estão ajudando e a tabela de verossimilhanças precisa ser revista.

O que dá para fazer no dia: o caso do vendaval com os dados reais (seção 5). A calibração completa depende de processar os ZIPs da ANEEL, que somam mais de 1 GB, e fica como próximo passo se não couber nas 6h30 do build.

## 8. Limitações e roadmap

O motor é simples de propósito, para ser auditável e caber no hackathon. Estas são as fraquezas conhecidas e o que as corrige.

| Limitação | Efeito | Mitigação agora | Correção no roadmap |
| --- | --- | --- | --- |
| Dependência entre sinais: vento, chamado 1746 e simultaneidade andam juntos num vendaval, e o Naive Bayes os trata como independentes | Conta a mesma evidência mais de uma vez; a posterior sai otimista (97,6% no exemplo) | Teto τ = 85% e temperatura β calibrada | Rede bayesiana com as dependências explícitas |
| Pouca amostra por trecho: um trecho tem poucas quedas por ano | O histórico próprio pesa pouco por muito tempo | Prior forte (k = 10) vindo do conjunto ANEEL | Prior espacial entre trechos vizinhos |
| Viés de confirmação: o síndico tende a confirmar a causa que o relatório sugeriu | O motor aprende a própria opinião | Peso w = 0,5 sem foto; pergunta aberta ("o que causou?") antes de mostrar a causa estimada | Confirmação pela concessionária no fechamento da ocorrência |
| Viés de seleção: só quedas confirmadas entram na contagem | Causas fáceis de confirmar (árvore, com foto) ganham peso | Registrar também as não confirmadas, como "sem confirmação" | Corrigir pela taxa de confirmação de cada causa |
| Gabarito da ANEEL é declarado pela própria distribuidora | Causa "indeterminada" ou mal classificada contamina o prior e o backtest | Tratar a causa da ANEEL como rótulo ruidoso; relatar o acerto por causa | Cruzar com notícias e com as confirmações do produto |
| Estação de vento longe: em 29/07, a referência da Zona Sul foi o Vidigal | O vento medido pode não ser o do trecho | Citar a estação e a distância em toda evidência | Anemômetro nos sensores âncora ou nos prédios parceiros |
| O 1746 mede reclamação, não árvore | Bairros que reclamam mais parecem mais arriscados | Clip de rₜ em [0,5; 2] e γ = 0,5 | Inventário arbóreo, quando houver |
| Sinais dos sensores sem histórico | p, i e b não são calibrados no backtest | Valores da tabela ficam como estimativa e o relatório diz isso | Calibrar com as quedas dos primeiros prédios |

### Roadmap do motor

1. **Prior espacial entre vizinhos.** O prior de um trecho puxa para a média dos trechos vizinhos, ponderada pela distância, com peso λ a calibrar: αₜ = k·(λπₜ + (1 − λ)·Σ wₜᵤπᵤ). Um trecho novo herda o risco da rua.
2. **Decaimento temporal.** Confirmações antigas pesam menos, com meia-vida h (inicial 12 meses): nₜ(c) = Σ 2^(−Δt/h). Uma árvore removida ou um transformador trocado deixa de puxar o trecho para sempre.
3. **Rede bayesiana.** Trocar a independência por um grafo causal pequeno, por exemplo vento → árvore cai → chamado 1746 e queda simultânea, chuva → alagamento → água na câmara. Resolve a dependência entre sinais sem perder a explicação.

## 9. Interface do motor e contrato v1.1 (proposta para o Samuel validar às 11h)

### calcular_probabilidades

**Entrada:**

| Campo | Tipo | Descrição |
| --- | --- | --- |
| `trecho_id` | texto | Trecho principal do incidente; o motor busca o prior, o conjunto ANEEL e o histórico dele |
| `sinais` | objeto | As 8 chaves `vento_forte`, `chuva_forte`, `pico_tensao`, `simultaneidade`, `calor_pico`, `chamado_1746`, `instabilidade_previa`, `tensao_baixa`. Cada uma com `valor` (1, 0 ou `sem_dado`), `medida` (ex.: "60,4 km/h"), `fonte` (ex.: "Alerta Rio, estação Vidigal") e `horario` |
| `contexto` | objeto | `trechos_afetados`, `predios_afetados`, `inicio`, `manutencao_programada` (sim ou não), `ponto_unico_no_trecho` (sim ou não), `relatos_convergentes` (sim ou não), `confirmacao_direta` (sim ou não), `modo` (ao_vivo ou cache) |

**Saída:**

| Campo | Descrição |
| --- | --- |
| `regra_aplicada` | R1 a R5 se uma regra dura decidiu, senão null. Quando não é null, os campos de probabilidade vêm null |
| `probabilidades` | Lista de `{causa, prob}` com as 7 causas, da maior para a menor, somando 1 |
| `causa_mais_provavel` e `confianca_reportada` | A causa do topo e a confiança com teto |
| `decisao` | `acionar` (topo ≥ 0,50) ou `investigar` |
| `motivos` | Os 3 sinais de maior fator de Bayes da causa do topo contra a segunda, cada um `{sinal, medida, fonte, fator}` |
| `priors_usados` | `{conjunto_aneel, tipo_rede, pi_base, r_1746, n_confirmadas, prior_final}` |
| `parametros` | `{k, gamma, beta, tau, versao_tabela}`, para a prova registrar com qual versão o cálculo foi feito |

### POST /ocorrencias v1.1

Mantém todos os campos da v1 e acrescenta:

| Campo | Tipo | Descrição |
| --- | --- | --- |
| `tipo_falha` | texto | Novo valor `indeterminada`, além de `rede`, `local` e `tensao_irregular` |
| `status` | texto | Novo valor `escalada`, além de `aberta`, `preventivo`, `em_atendimento` e `resolvida` |
| `causa_provavel.confianca` | número ou null | null quando uma regra dura decidiu |
| `motivos` | lista | Os `motivos` do motor: `{sinal, medida, fonte, fator}` |
| `hipoteses_alternativas` | lista | `{causa, prob}` das duas causas seguintes |
| `motor` | objeto | `{regra_aplicada, probabilidades, priors_usados, parametros}` |
| `causa_confirmada` | texto ou null | Uma das 8 categorias, preenchida no fechamento |
| `confirmado_por` | texto ou null | `sindico` (w = 0,5), `foto_sindico` (w = 1), `foto_morador` (w = 0,5 por foto aprovada na auditoria, 0 se reprovada; a causa vira "confirmada no local" com 2 fotos convergentes ou 1 que bate com os sensores; ver a auditoria abaixo da tabela) ou `concessionaria` (w = 1) |
| `evidencia_url` | texto ou null | Link da foto ou do protocolo de fechamento |
| `confirmado_em` | data-hora ou null | Quando a confirmação chegou |

**Auditoria da foto do morador (decidido em 28/11):** a foto só conta se a localização e a hora (EXIF, ou a captura feita pela própria página) ficarem a até **300 m e 1 h** do incidente. Além disso: tirada pela câmera no momento, e não enviada da galeria; uma foto por aparelho por ocorrência; hash, horário e posição gravados no registro independente. Cada foto aprovada entra com `confirmado_por = foto_morador` e **w = 0,5**, com o selo "foto do morador · em auditoria". A causa passa a **"confirmada no local"** com **2 fotos convergentes** (mesma causa) ou **1 foto que bate com os sensores** (trecho e horário do `last_gasp`); a concessionária ao fechar a ocorrência também confirma. Foto reprovada fica registrada com w = 0 e não muda a contagem do trecho.

A confirmação chega por `PATCH /ocorrencias/{id}` com os quatro campos de confirmação, e é esse PATCH que soma w em nₜ(c) no trecho.

