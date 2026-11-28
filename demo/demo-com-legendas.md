# Demo com legendas

Este documento mostra cada tela do BREU, uma por vez, e o que ela faz. O deploy está em https://buildersday-energia.onrender.com/app.

> Como os prints foram feitos: capturados no site no ar (https://buildersday-energia.onrender.com), com o agente rodando ao vivo, em 28/11/2026 entre 17h26 e 17h30 (horário de Brasília). A queda foi disparada pelo controle da demo e a ocorrência foi montada pelo agente. Sensores, prédios, valores e a API da distribuidora são simulados. Clima e casos semelhantes são dados públicos reais.

## 1. Mapa de Laranjeiras, tudo normal
![Mapa normal](prints/01-mapa-normal.jpg)
São 63 sensores simulados em 7 trechos de rede de Laranjeiras. O losango é o sensor âncora de cada trecho. Azul quer dizer "com energia". No canto superior direito, o seletor "Ver como" troca entre o síndico, a administradora e a seguradora (roadmap).

## 2. A queda acontece
![Mapa com a queda](prints/02-mapa-queda.jpg)
Um clique em "Derrubar trafo-lrj-07" (controle da demo) faz os trechos 07 e 08 caírem juntos: 18 pontos em 9 prédios ficam âmbar, e o chamado de poda no 1746 aparece no mapa. O sistema fecha a área afetada, classifica como falha de rede (não do prédio), aciona a distribuidora e a Comlurb e devolve o protocolo.

## 3. Provas
![Provas](prints/03-provas.jpg)
O agente classificou a queda como árvore na rede aérea, com gravidade alta. A "Força da prova" aparece "Forte": 3 das 4 provas batem (falha da rede da rua e não do prédio, com 9 prédios caindo juntos; quedas repetidas no trafo-lrj-07; pedido de poda ignorado no 1746, a 413 m). O vento ficou abaixo do limiar de temporal, então essa prova fica em aberto. Ao lado estão a ação recomendada, que prioriza os 4 moradores com equipamento médico, e os acionamentos com o protocolo da distribuidora. Mais abaixo vem o "Por quê", com a fonte de cada dado.

## 4. Seu caso (síndico)
![Seu caso](prints/04-seu-caso.jpg)
A tela principal do síndico abre com "O agente juntou as provas e montou o pedido. Falta você: confira os prejuízos e envie." Ela mostra a queda medida, os prédios que caíram juntos, o prejuízo declarado e o status do pedido. Também diz por que a causa fortalece o caso, ou seja, quais defesas da distribuidora ela derruba. No topo ficam o levantamento de danos, o botão "Pedir relatório · R$ 27,90" e o link "ver exemplo". Mais abaixo vêm o dossiê, o pedido de ressarcimento, os casos semelhantes reais e a ação conjunta.

## 5. Levantamento de danos dos moradores
![Levantamento de danos](prints/05-levantamento-de-danos.jpg)
O síndico gera um link com prazo pro grupo do prédio, cada apartamento informa o que perdeu, e o síndico revisa e consolida no dossiê. Esse fluxo só existe quando o síndico roda o formulário.

## 6. Pedir relatório (R$ 27,90)
![Pedir relatório](prints/06-pedir-relatorio.jpg)
O relatório avulso tem preço fixo por relatório e nunca é uma porcentagem da indenização (regra da OAB). O checkout é simulado: nenhum valor é cobrado e nenhum dado de pagamento é pedido. Quem assina, de R$ 100 a R$ 160 por mês, com sensor em comodato e piloto grátis de 3 meses, acompanha todos os casos do prédio.

## 7. Relatório de exemplo
![Relatório de exemplo](prints/07-relatorio-exemplo.jpg)
É o que o síndico recebe, pronto pra imprimir ou salvar em PDF: o que os sensores mediram, o protocolo, a causa com as evidências, os prejuízos, a linha do tempo com hash de cada evento e o pedido de ressarcimento com a escada administrativa. Fica aberto em `/relatorio/exemplo`, com dados de cenário do vendaval de 29/07/2026.

## 8. Administradora
![Administradora](prints/08-administradora.jpg)
A carteira mostra todos os condomínios, com quedas e horas sem luz nos últimos 90 dias, o prejuízo somado, os pedidos abertos e o status de cada um. O prédio do caso ao vivo aparece marcado "AO VIVO"; os outros são dados de demonstração.

## 9. Seguradora (roadmap)
![Seguradora](prints/09-seguradora.jpg)
É uma hipótese de negócio e não foi construída. Depois de pagar o sinistro, a seguradora pode cobrar da distribuidora (art. 94 da Lei 15.040/2024; Súmula 188 do STF), mas precisa provar o nexo entre a falha e o dano. O dossiê do BREU entrega essa prova organizada. O exemplo é ilustrativo.

## 10. Estou sem luz (celular)
![Estou sem luz](prints/10-estou-sem-luz.jpg)
É um link web, sem app e sem cadastro: o morador toca uma vez, usando o GPS do navegador ou o endereço digitado (nunca o IP). O relato entra no mapa como "ponto humano" e reforça a abrangência da queda.
