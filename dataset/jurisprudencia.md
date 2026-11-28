# jurisprudencia.csv — casos reais para "casos semelhantes"

Levantado em 28/11/2026 por busca web normal e leitura página a página (sem scraping, regra do evento). Cada linha foi lida na fonte linkada. Nada foi parafraseado de memória; o que a fonte não diz ficou em branco.

**Não é parecer jurídico.** O produto mostra estes casos como referência pública e encaminha para advogado ou associação parceira (OAB).

## O que tem

15 decisões. 14 acórdãos/sentenças com consumidor ou seguradora contra concessionária (10 de seguradora, coluna `tags`), e 1 liminar coletiva.

| id | tribunal | data | tema | valor |
|---|---|---|---|---|
| J01 | TJRJ | 12/06/2025 | Light condenada: elevador de condomínio queimado por sobrecarga | não informado |
| J02 | TJRJ | 13/11/2025 | Cond. Residencial Normandie, sobretensão no elevador | R$ 12.241,26 |
| J03 | TJRJ | 02/04/2025 | Elevador; laudo usa histórico de instabilidades recorrentes | R$ 9.035,59 |
| J04 | TJRJ | 13/05/2025 | Elevador, oscilação | R$ 14.400,00 |
| J05 | TJRJ | 18/11/2025 | Cond. Edifício Alca IV, elevador | R$ 3.240,00 |
| J06 | TJRJ | 11/03/2026 | Elevador; laudo não impugnado basta | não informado |
| J07 | TJRJ | 26/05/2026 | ~5 dias sem luz, incêndio em transformador/poste | dano moral R$ 7.000 |
| J08 | TJRJ | 05/12/2024 | Ampla: **vegetação na rede é fortuito interno** | não visível |
| J09 | TJRJ | (not. 2017) | Bar 5 h sem luz: lucro/dano material | R$ 5.000 + R$ 17.729,12 |
| J10 | TJGO | 22/01/2024 | **Condomínio como autor**, elevador após negativa administrativa | R$ 38.196,00 |
| J11 | TJRJ | 27/08/2025 | Ampla: elevadores de condomínios, perícia | não informado |
| J12 | TJRJ | 27/11/2025 | **Desfavorável**: laudo unilateral não prova nexo | — |
| J13 | TJRJ | 01/2026 | **ACP da Defensoria contra a Light** (Copacabana/Leme, 48 h+) | multa R$ 200 mil/dia |
| J14 | TJRJ | 16/09/2025 | Seguradora: **dispensa pedido administrativo prévio** | não informado |
| J15 | STJ | 19/02/2025 | Tema 1282: seguradora não herda foro nem inversão do ônus do consumidor | — |

Colunas: `id, tribunal, orgao_julgador, relator, processo, numero_completo, data_julgamento, tipo_decisao, autor, reu_concessionaria, condominio, categoria, causa_relatada, tese, resultado, favoravel_consumidor, valor_brl, valor_detalhe, fonte_url, fonte_tipo, verificado_em, observacao`.

`categoria`: `surto_eletrico_elevador`, `interrupcao_prolongada_rede_aerea`, `arvore_vegetacao_rede`, `interrupcao_prolongada_lucro`, `acao_coletiva`.

## Limites (ler antes de usar no pitch)

- **Números mascarados.** O LegJur mostra a ementa de graça mas esconde os 7 primeiros dígitos do processo (`XXXXXXX-12.2024.8.19.0001`). Câmara, relator, data e valor batem com a ementa. Só J09 e J10 têm número completo. Para completar, busque por relator + data na consulta do TJRJ (o site do TJRJ bloqueou leitura automatizada daqui).
- **Ré nem sempre nomeada.** Só J01 e J13 citam a Light com todas as letras; J08 e J11 são Ampla (Enel RJ); J09 abrevia "L. Serviços de Eletricidade". Os demais dizem só "concessionária". Não afirmar que foi a Light.
- **Muitos casos são de seguradora** (ação regressiva após pagar o condomínio). Servem como prova de que o dano no elevador do prédio é indenizável, e o condomínio pode cobrar direto (J10).
- **STJ:** só o Tema 1282 (J15), conferido em 3 fontes secundárias concordantes; a íntegra do acórdão não foi lida. Nenhum STJ sobre queda prolongada foi verificado.
- Contexto, não decisão: Nova Iguaçu ajuizou ACP contra a Light pedindo R$ 1 milhão de dano moral coletivo após o temporal de 07/11/2026 (Correio da Manhã, 16/11/2026). Ainda sem decisão noticiada.

## Uso no agente

- Mostrar 2–3 casos por categoria da causa detectada, com `tese` + `valor_detalhe` + link.
- J12 é o argumento de venda: sem prova técnica independente, o pedido cai. É o papel do sensor.
- J03 sustenta a narrativa da queda crônica: o histórico de instabilidades foi usado como prova.

## Ressarcimento administrativo ANEEL (REN 1.000/2021)

Fontes lidas: IDEC ([direitos em apagões](https://idec.org.br/consultas/dicas-e-direitos/saiba-quais-so-os-seus-direitos-em-caso-de-apages-eletricos)) e AGR-GO ([folheto](https://goias.gov.br/agr/wp-content/uploads/sites/43/2024/04/Ressarcimento-danos-eletricos-3.pdf)). São resumos; o texto oficial ([ANEEL](https://www2.aneel.gov.br/cedoc/ren20211000.pdf)) não abriu daqui, então os números dos artigos não foram conferidos.

| etapa | prazo |
|---|---|
| Pedir ressarcimento | até 5 anos da data provável do dano; até 90 dias = rito simplificado (sem nota fiscal) |
| Vistoria/retirada do equipamento | 10 dias corridos; 1 dia útil se alimento perecível/medicamento |
| Resposta | 15 dias (pedido em até 90 dias); 30 dias nos demais (AGR-GO) |
| Pagamento | 20 dias (IDEC: da resposta; AGR-GO: do deferimento) |
| Negativa | distribuidora informa motivo e direito de recorrer à agência/ANEEL |

- Vale para unidades do **grupo B** (abaixo de 2,3 kV), segundo a AGR-GO. Condomínio em média tensão (grupo A) fica fora do rito administrativo e vai direto ao judicial (ver J11).
- Consertar antes da vistoria pode derrubar o pedido: J12 cita o art. 611, §3º, II da REN 1.000/2021.

## Seguradora e direito de regresso (verificado em 28/11/2026)

**Vale.** A seguradora que paga o sinistro elétrico do condomínio pode cobrar da distribuidora. 10 dos 15 casos do CSV são exatamente isso (`tags` = `seguradora`), quase todos de elevador de condomínio.

Base legal:
- **Lei 15.040/2024 (Marco Legal dos Seguros), art. 94**: "A seguradora sub-roga-se nos direitos do segurado pelas indenizações pagas nos seguros de dano." O art. 133 revoga os arts. 757 a 802 do Código Civil, inclusive o **art. 786**, e o art. 134 dá vigência 1 ano após a publicação (DOU 10/12/2024). Hoje se cita o art. 94, não o 786. Fonte: [planalto](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/l15040.htm).
- **Súmula 188 do STF** (1963): "O segurador tem ação regressiva contra o causador do dano, pelo que efetivamente pagou, até ao limite previsto no contrato de seguro." Fonte: [STF](https://portal.stf.jus.br/jurisprudencia/sumariosumulas.asp?base=30&sumula=3510).

Ressalvas:
- **CDC pela metade (J15, J04):** a seguradora herda o direito material (responsabilidade objetiva da distribuidora), mas não o foro do consumidor nem a inversão do ônus da prova. **Ela precisa provar o nexo**, o que valoriza a prova independente.
- **Laudo unilateral pode cair (J12)**, e consertar antes da vistoria pode derrubar o pedido (art. 611, §3º, II da REN 1.000/2021, citado em J12).
- **Pedido administrativo prévio:** J14 diz que é desnecessário. É um julgado; não afirmamos que é posição pacífica.
- Limite: o regresso vai só até o que a seguradora efetivamente pagou (Súmula 188).
- Não é parecer jurídico.

Modelo de negócio possível (roadmap, não o moat): dossiê/prova B2B para a seguradora instruir o regresso, e canal de venda via seguro condominial.
