# 10 · Mercado (TAM, SAM, SOM) e estratégia de mercado

> **PIVÔ (28/11, 11h50), já incorporado:** quem paga é o condomínio, via administradora; vender para a Light está fora. Por isso **o slide passa a usar o Cenário 1 (só condomínios)** como base. A receita de distribuidora do Cenário 2 deixa de valer; seguradoras e Prefeitura ficam como upside, e outras concessionárias como roadmap. Parcerias com advogados e associações não entram no TAM (modelo depois do evento, regras da OAB). Resumo em `13-pivo-prova-e-acao-conjunta.md`.

**Para quem é este arquivo:** o Claude do Plácido (slide de negócio, respostas da banca) e quem escrever a seção de negócio do README. Fonte: Estudo de mercado (https://claude.ai/artifact/CaJV1hWuSJbwViftzGTX8B), abas "Tab 1" e "Estratégia de mercado". **Todo TAM, SAM e SOM é estimativa sobre dados com fonte; dizer "estimativa" no palco.**

## Resumo para o slide (depois do pivô, vai o Cenário 1)

| Camada | Cenário 1: só condomínios | Cenário 2: produto completo | Recorte |
|---|---|---|---|
| TAM | **R$393 mi/ano** | R$526 mi/ano | Brasil: 327 mil condomínios, compensações de todas as distribuidoras, seguro residencial, 27 capitais |
| SAM | **R$41 mi/ano** | R$47 mi/ano | Cidade do Rio e área da Light |
| SOM (24 meses) | **R$480 mil/ano** | R$1,1 mi/ano (otimista: R$5,1 mi) | Zona Sul, começando por Laranjeiras: 400 prédios. O Cenário 2 somava um piloto com a Light, uma seguradora e a Prefeitura |
| **Cenário pivô** (condomínios + seguradora + Prefeitura, sem distribuidora) | TAM ≈ R$414 mi · SAM ≈ R$42 mi · SOM ≈ R$824 mil | — | Mesma conta do Cenário 2, sem a linha da distribuidora (estimativa; o Plácido confere antes de citar) |

O Cenário 1 é o número do slide: é o mercado de quem paga. O Cenário 2 só aparece se a banca perguntar pelo roadmap com distribuidoras. **O deck ainda não tem o slide de TAM/SAM/SOM**: entra na preparação do pitch, depois do code freeze.

**Como ler o mercado depois do pivô:** o TAM e o SAM são **condomínios, alcançados pelas administradoras** (uma administradora leva a carteira inteira). As **parcerias com advogados e associações de consumidores** são a segunda ponta: elas recebem casos com prova organizada, e a jurisprudência pública mostra que o caso existe (13 decisões em `dataset/jurisprudencia.csv`, de R$3.240 a R$38.196 de dano material por elevador ou equipamento, e uma ação civil pública da Defensoria contra a Light). **Não há número de receita para essa ponta**: o modelo de remuneração segue as regras da OAB e fica para depois do evento, então ela não entra no TAM. Os valores das decisões são de cada caso, não média nem previsão. Outras concessionárias, com menos controle regulatório, são roadmap.

"Por que agora": as distribuidoras pagaram **R$1,12 bilhão** em compensações por falta de luz em 2024, recorde, em 27,3 milhões de compensações (Cenário Energia, abr/2025).

## Dados com fonte

| Dado | Valor | Fonte |
|---|---|---|
| Condomínios ativos no Brasil | 327.248 | Censo Condominial 2026 (Estado de Minas, Group Software) |
| Apartamentos na cidade do Rio | 1.025.417 (63,7% dos imóveis residenciais) | Cadastro do IPTU 2026, via Diário do Rio |
| Imóveis residenciais na Zona Sul | 259.933; mais de 93% apartamentos em Laranjeiras, Botafogo, Ipanema e Leblon | Diário do Rio |
| Clientes da Light | 4,3 mi de unidades consumidoras | Cenário Energia, dez/2025 |
| Compensações pagas no Brasil | R$1,122 bi em 2024 | Cenário Energia e Canal Solar, com dados da ANEEL |
| DEC/FEC Brasil 2024 | 10,24 h e 4,89 | Canal Solar |
| Multa da ANEEL à Light | R$28,3 mi | Canal Solar |
| DEC da Light em 12 meses | 6,53 h, limite de 6,80 h | Cenário Energia, mai/2026 |
| Prêmios de seguro residencial | R$6,0 bi no Brasil; R$415,1 mi no RJ (2024) | CNseg, via Legismap |
| Penetração do seguro residencial | 17% dos domicílios (12,7 mi, 2021) | FenSeg, via Legismap |

## Premissas (estimativas do time)

| Premissa | Valor | Observação |
|---|---|---|
| Ticket | **Por faixa de consumo da área comum (média de 12 meses da fatura; decidido em 28/11, tarde).** Base: até 6.000 kWh/mês **R$100**; 6.000 a 12.000 kWh/mês **R$130**; acima de 12.000 kWh/mês **R$160**. Adicionais: **+R$20/mês** se a internet do prédio cai junto com a luz (sensor com módulo 4G/NB-IoT e chip M2M; decidido por teste na instalação, desligando o disjuntor da área comum); **+R$30/mês por sensor extra** em condomínio com mais de uma entrada de energia. **Piso R$100, teto R$300**; acima disso, proposta sob consulta. Portaria remota não aumenta o preço, só costuma dispensar o 4G. Geração solar: usar o consumo bruto, se informado, ou o piso. Nenhum peso usa dado de vulnerabilidade de morador | Substitui a regra por R$/m² (que dependia da média de Laranjeiras, um bairro de alto padrão). A conta de luz do condomínio é só a área comum (elevadores, bombas, portão, iluminação, portaria remota), por isso o kWh mede o que está em risco numa queda. Exemplos (estimativas): prédio da entrevista, ~5.000 kWh com nobreak → R$100 (~2% da conta); prédio pequeno, ~1.500 kWh, sem nobreak → R$120; condomínio grande, ~15.000 kWh, 2 blocos, sem nobreak → R$210. O TAM/SAM/SOM continua com R$1.200/ano por condomínio, que agora é o **ticket mínimo** (piso de R$100): a conta de mercado fica conservadora, sem recalcular |
| Sensor do prédio | R$250 de custo inicial (peças e plano 4G: R$100 a R$150; o resto é bateria e caixa) | Um sensor por prédio (decidido em 28/11). O estudo contava venda única de R$150; com R$250, são R$100 mil para 400 prédios. **Decidido (28/11): comodato incluído na assinatura**, e esse valor vira custo nosso |
| Apartamentos por prédio | 30 | Sem contagem pública |
| Adoção em 24 meses | 5% dos prédios da Zona Sul (~400) | Conservador |
| Distribuidora | 10% das compensações evitadas (TAM); R$1 por unidade/ano (SAM, SOM) | Estimativa |
| Seguradora | R$1 por apólice/ano | Estimativa |
| Prefeitura | R$300 mil/ano por capital | Estimativa |


### Custo de atender um prédio (estimativa)

| Item | Por mês |
|---|---|
| Sensor (~R$250 com bateria e caixa) amortizado em 24 meses | ~R$10 |
| Chip M2M, só quando há adicional de 4G | ~R$10 |
| Agente rodando ~3 quedas por mês | poucos reais |
| **Total** | **~R$15 a R$25**, sem contar instalação e suporte |

Contra R$100 a R$300 de receita, a margem por prédio fica confortável; instalação e suporte ficam de fora desta conta e precisam de número antes de citar.

Contas: TAM C1 = 327.248 × R$1.200. SAM C1 = 1.025.417 ÷ 30 ≈ 34.200 prédios × R$1.200. SOM C1 = 259.933 × 93% ÷ 30 ≈ 8.060 prédios × 5% ≈ 400 × R$1.200. Cenário 2 soma distribuidora (112 mi / 4,3 mi / 260 mil), seguradora (12,7 mi / 0,9 mi / 44 mil) e Prefeitura (8,1 mi / 0,3 mi / 300 mil). SOM otimista: a Light fecha a área inteira (4,3 mi de unidades × R$1) → ~R$5,1 mi.

## Estratégia de mercado

**Em uma frase:** vendemos para o condomínio por meio das administradoras, sem custo de entrada. A administradora ganha um argumento de serviço para a carteira inteira (prova, dossiê e ação conjunta), e as seguradoras são um canal possível no roadmap.

| Canal | Papel | Como | Status |
|---|---|---|---|
| Administradoras de condomínio | Principal | Um acordo abre centenas de prédios; comissão ou revenda | O prédio de Laranjeiras é administrado pela **Masset**. Apresentação possível, **não feita; não há parceria**. Carteira a confirmar |
| Venda direta | Secundário | Autogestão ou síndico profissional | Depois do piloto |
| Seguradoras | Canal de venda possível (roadmap) | Desconto no seguro do condomínio com sensor; prova de hora e duração para sinistro | Hipótese, sem conversa, sem número |
| Seguradoras (direito de regresso) | Modelo possível, roadmap, não moat | O seguro condominial costuma cobrir dano elétrico. Quem paga o sinistro pode cobrar da distribuidora (Lei 15.040/2024 art. 94; Súmula 188 do STF), mas precisa provar o nexo causal, porque não herda a inversão do ônus do CDC (STJ Tema 1282, J15 da amostra). Dois ângulos: (1) dossiê e prova B2B para a seguradora instruir o regresso; (2) canal de venda junto do seguro condominial. O condomínio recebe mais rápido e a seguradora recupera o que pagou | Verificado na lei e na amostra (10 de 15 casos são de seguradora); sem conversa, sem número de receita |
| Empresas de portaria remota | Hipótese de canal, sem conversa feita | Atendem dezenas de prédios, costumam ter o roteador no nobreak (o que dispensa o 4G e dá a melhor margem) e a central é a confirmadora natural da queda. O síndico entrevistado avisa a Light e a portaria remota quando a luz cai (`entrevista-sindico.md`, 01:34) | Sem conversa |
| Advogados e associações de consumidores | Parceiros, não clientes | Recebem casos com o dossiê conjunto quando o administrativo não resolve | Modelo de remuneração depois do evento, dentro das regras da OAB; o produto não capta cliente |
| Add-on "Medição" (assinatura) | Roadmap, fora do build de hoje | TC (alicate de corrente) nas fases do quadro geral do condomínio e um chip de medição de energia junto do ESP32, para calcular o consumo em kWh; a instalação exige eletricista. Dá um registro independente de consumo para contestar conta inconsistente e pedir a aferição do medidor à distribuidora. Limites: não tem certificação do INMETRO, então é evidência de apoio e não substitui o medidor da distribuidora em juízo; e cobre só o medidor do condomínio (áreas comuns), não os apartamentos | Ideia aprovada em 28/11; sem preço |
| Outras concessionárias | Roadmap, não moat | Com a base de quedas medidas, concessionárias com menos controle regulatório | Não é o plano de hoje |

**Contornar a assembleia:** (1) comodato do sensor; (2) mensalidade abaixo do limite que o síndico aprova sozinho (limite a confirmar com o síndico); (3) piloto grátis de 3 meses (entra no pitch). Taxa de sucesso sobre o ressarcimento está **fora** (decidido em 28/11): seria risco de captação de causa e de honorário pelas regras da OAB.

**Morador:** o link gratuito vai no grupo do prédio e da rua; cada relato adensa o mapa sem custo de aquisição.

Frase do pitch: "Vendemos via administradoras, sem custo de entrada pro condomínio e com 3 meses de piloto grátis."

## Riscos de mercado

| Risco | Mitigação |
|---|---|
| Assembleia lenta | Ticket abaixo do limite do síndico, piloto grátis, síndico parceiro como referência |
| Hardware | Um sensor por prédio, em comodato (R$250); o produto funciona antes do sensor com dados públicos e relatos |
| Resistência da concessionária | Ela é destinatária, não cliente: o produto vale para o condomínio sem ela, e o caminho é a escada administrativa (ressarcimento, ouvidoria, ANEEL, Procon) |
| "Isso é advocacia?" | Não: o produto mede, organiza e prepara pedidos administrativos que o síndico envia. O judicial é do advogado parceiro |
| Ticket incerto | Validado com um síndico (conta de ~R$5.000/mês, disse que R$100 não seria problema); próximo passo: testar as faixas com a carteira de uma administradora |

## Respostas curtas para a banca

- *De onde vem o TAM?* R$393 mi de 327 mil condomínios × R$1.200/ano. Com seguradoras e Prefeituras, cerca de R$414 mi (estimativa).
- *Qual número é chute?* 30 apartamentos por prédio, ticket de R$100, adoção de 5%, R$1 por apólice e R$300 mil por Prefeitura.
- *E a Light?* Ela é destinatária da reclamação, não cliente. O produto funciona sem ela; a escada vai do pedido de ressarcimento à ouvidoria, à ANEEL e ao Procon, e depois ao advogado parceiro.
- *Masset?* "Um canal possível", nunca "parceira".
- *O sensor mede consumo?* Hoje não. O add-on "Medição" (roadmap) põe um alicate de corrente no quadro geral e calcula kWh, para contestar a conta e pedir aferição do medidor. Não é certificado pelo INMETRO (é evidência de apoio) e cobre só as áreas comuns. Sem preço.
- *E a seguradora?* Quando paga o sinistro, ela pode cobrar da distribuidora (direito de regresso), mas tem de provar o nexo causal (STJ Tema 1282). O dossiê serve para ela também: é um modelo possível, roadmap, sem número. Limites em `dataset/jurisprudencia.md`: laudo unilateral já foi derrubado (J12), consertar antes da vistoria pode prejudicar o pedido, e o regresso vai só até o valor pago. Não é parecer jurídico.
