# 07 · Front: especificação da demo (protótipo.md revisado)

> **PIVÔ (28/11, 11h50) — prevalece sobre este arquivo onde houver conflito:** o cliente é o condomínio e a administradora; o sensor, a causa e o relatório viram a camada de prova, e o fluxo agêntico termina em dossiê do prejuízo, casos semelhantes, ação conjunta entre prédios e escada de reclamação. O centro de operações da concessionária saiu do build. Leia `13-pivo-prova-e-acao-conjunta.md`.

> **Revisão Legacy (28/11, 11h30).** Cópia revisada de `front/protótipo.md` (versão de 28/11 às 11h17, com o centro de operações, o escalonamento em dois degraus e a confirmação do síndico por WhatsApp) e prevalece sobre ela. As regras oficiais do evento (`readmefirst.md` §2) prevalecem sobre as duas. O que mudou em relação ao original:
> 1. **"Ver metodologia"** abre `docs/05b-metodologia-motor-de-causa.md` no GitHub do repositório, não o link do claude.ai, que é privado.
> 2. **Foto do morador** confirma com `confirmado_por = foto_morador`, não "foto_sindico ou equivalente". Auditoria (`05b` §9): localização e hora a até 300 m e 1 h do incidente, peso 0,5; selo "foto do morador · em auditoria" até a causa ser "confirmada no local" (2 fotos convergentes, ou 1 que bate com os sensores) ou validada pela concessionária.
> 3. **Abaixo de 50%** a confiança vem `null`: a linha de exemplo da concessionária mostra "—" no lugar de 0,41.
> 4. **Tiles (regra oficial):** os tiles recoloridos e a receita de recolorir foram feitos antes do evento e **não entram no repositório**. O mapa usa os tiles do OpenStreetMap direto (`tile.openstreetmap.org`), com a atribuição "© OpenStreetMap" visível; um filtro CSS escrito no dia pode escurecer a camada. Onde este arquivo fala em tiles locais ou em "offline", leia "tiles OSM online". O deploy público é a entrega; offline é só reserva do palco.
> 5. **Nada é resultado fixo apresentado como ao vivo:** os textos de passo, a causa e os números vêm da resposta real do agente e do motor no deploy; os valores daqui são os esperados no cenário, não strings para fixar na tela. O botão "Avançar até o prazo (demo)" é controle de demonstração e fica rotulado assim.
> 6. **"DEC estimado evitado"** é estimativa e aparece rotulado. A conta usa 40 unidades por prédio e o estudo de mercado (`10`) usa 30 apartamentos; o Plácido escolhe um valor e alinha os dois.
> 7. **Nome:** `[Nome]` numa constante única; o time decide.
> 8. Lacunas de contrato: `docs/04-arquitetura-e-contratos.md` §6 (inclui a confirmação do síndico, §6f, proposta v1.2); para corrigir o contrato, `docs/boaspraticas.md` §4.1.
> 9. Dados de 29/07 conferidos nos arquivos brutos em 28/11: vento de 60,4 km/h no Vidigal às 16h45 e 0,0 mm de chuva em Laranjeiras.
> 10. O link do protótipo HTML abaixo é privado e fica fora do repositório; é só referência visual, nunca fonte de código.

> **Leia isto primeiro, agente de código.**
> 1. **Este arquivo é especificação, não código.** O regulamento do Builders Day proíbe código escrito antes do evento. Escreva o front **do zero**, no sábado 28/11/2026, a partir das 10h, seguindo este documento. **Não copie, cole nem adapte o HTML do protótipo** (https://claude.ai/artifact/4RHToKu31XWbLzb3eMJS2y). Ele é só a referência visual: abra para comparar o resultado, e nunca como fonte de código.
> 2. Reproduza **exatamente** o que está descrito aqui: tokens, medidas, textos literais, estados e animações. Quando este arquivo e o protótipo divergirem, vale este arquivo.
> 3. Os textos de tela estão entre aspas e em português. Copie letra por letra, com acentos.
> 4. Dados de cenário marcados como "simulado" precisam aparecer rotulados como simulados na tela.
> 5. Não adicione telas, funções nem campos fora daqui (o escopo está congelado; veja o CLAUDE.md).

Dono: Luiz (front). Integração e contratos: Ichiro. Back: Samuel.
Stack: React + Leaflet com OpenStreetMap. Tempo real via WebSocket, com SSE como plano B.
Fontes: CLAUDE.md do repo, `docs/04-arquitetura-e-contratos.md`, `docs/05b-metodologia-motor-de-causa.md` (seção 9 = contrato v1.1).

---

## 0. Ordem de implementação por prioridade

A ordem casa com os checkpoints e com a ordem de corte do CLAUDE.md (seção 2) e do roteiro. Termine cada bloco antes de abrir o próximo.

**P0: o núcleo da demo (nunca cortar). Pronto "feio", com mocks, no checkpoint das 12h30.**
1. Casca: tokens, fontes, cabeçalho com as 4 abas por hash (`#mapa`, `#rel`, `#conc`, `#mob`) e a barra "Controle da demo" (seção 2).
2. Mock local a partir de `/contracts` (o front não espera o back) e o cliente de tempo real: WebSocket, com `GET /estado` como plano B.
3. Mapa ao vivo (tela 1): Leaflet com tiles locais, pontos e âncoras por status, polígono, KPIs, cronômetro e eventos ao vivo.
4. Relatório (tela 2): cabeçalho, faixa de números, causa com anel, barras e "Por quê", ação recomendada, acionamentos e registro independente.
5. Concessionária (tela 3), versão mínima: fila com a ocorrência nova no topo, detalhe com causa, evidências e ação, e os botões "Aceitar" e "Fechar com causa real" com `PATCH` (seção 5, itens P0).
6. "Estou sem luz" (tela 4): estados Inicial, Localizando, GPS negado e Enviado, com o `POST /relatos` e o aviso de LGPD.
7. Momento da queda (seção 3.5): blecaute, tremor, banner, ondas e pulso dos âncoras. É barato (CSS) e é o ponto alto da demo.

**Checkpoint 14h** (critério do roteiro): o relato aparece no mapa e a ocorrência aparece no painel da concessionária. É aqui que o time decide os cortes.

**P1: só depois das 14h, com o P0 verde.**
8. Raciocínio do agente ao vivo (os 6 passos da seção 4.6) e a caixa de confirmação do síndico, com o `PATCH` e o selo "Confirmada".
9. Estados "Já relatado" e "Sem internet" do celular, a pergunta de causa e o mini mapa. A mensagem simulada ao síndico (seção 3.7) entra aqui.
10. Centro de operações completo (seção 5, itens P1): KPIs do dia, prioridade na fila, cronômetro de escalonamento (SLA), "Despachar equipe", linha do tempo e o mapa das ocorrências.
11. Painel "Aprendizado do agente", animações de entrada e o ajuste fino para o telão.
12. Página do notebook-sensor (seção 6.4). No CLAUDE.md ela é P0, mas é o **primeiro corte** do roteiro, então só entra com o núcleo pronto.

**P2: só se sobrar tempo antes das 16h.**
13. "Trechos com queda recorrente" e "Saúde dos sensores" no centro de operações, o KPI "Sensores" e a linha de saúde dos sensores no mapa do condomínio (seção 3.6).

**Code freeze às 16h.**

**Ordem de corte se atrasar** (o primeiro sai primeiro):
0. Tudo o que é P2: trechos com queda recorrente, saúde dos sensores (no centro de operações e no mapa) e o KPI "Sensores".
1. Página do notebook-sensor (corte 1 do roteiro). O botão "Derrubar trafo-lrj-07" manda o mesmo evento.
2. Painel "Aprendizado do agente".
3. Pergunta de causa no celular e mini mapa.
4. Animações de entrada.
4b. Do centro de operações: o mapa das ocorrências, depois os KPIs do dia, depois "Despachar equipe". O cronômetro de escalonamento é o último a sair, porque conta a história do registro independente.
5. Comlurb (corte 3 do roteiro): saem a linha "Comlurb" dos acionamentos e o evento "Comlurb: …", e a ação recomendada fica só com a concessionária. O chamado 1746 continua no mapa e no "Por quê", porque é evidência.

O backtest (corte 2 do roteiro) não tem tela no front. **Nunca corte**: queda no mapa → relatório → concessionária, e a página "Estou sem luz".

---

## 0.1 Escopo do produto: o que é construído, o que é simulado e o que é visão

O produto é um **registro independente da qualidade da energia**, agnóstico de concessionária, começando por Laranjeiras. Ele tem duas frentes ligadas por aprendizado: prevenção e remediação (CLAUDE.md, seção 1). No hackathon só a remediação vira software; a prevenção aparece como visão no README e no slide.

| Peça do produto | Quem usa | Onde aparece na demo | Prioridade | Real ou simulado |
|---|---|---|---|---|
| Detecção da queda por sensores âncora (1 por trecho) | sistema | mapa ao vivo, eventos | P0 | sensores simulados; notebook-sensor no palco (P1) |
| Relato "Estou sem luz" (link, GPS ou endereço, LGPD) | morador | tela 4 | P0 | real no front, dados de cenário |
| Confirmação da queda pelo síndico ou portaria (1 mensagem de WhatsApp por prédio, com o link "Estou sem luz" para o grupo dos moradores) | síndico, portaria | tela 1 (celular simulado) | P1 | **simulado**: hoje só o link é real; a API oficial do WhatsApp depende da verificação da Meta |
| Agrupamento rede × local e diagnóstico da causa (regras R1–R5 + Naive Bayes, teto de 85%) | agente | relatório, "Por quê", barras | P0 | motor real; clima real (Alerta Rio, 29/07/2026); 1746 simulado |
| Relatório da ocorrência (abrangência, gravidade, autonomia, ação) | síndico, concessionária | tela 2 | P0 | dados de cenário |
| Acionamento da concessionária (`POST /ocorrencias`) | agente | tela 3 | P0 | API proposta, mockada |
| Pedido à Comlurb (desobstrução e poda) | agente | acionamentos, linha do tempo | P0 (corte 3) | mock |
| Centro de operações da distribuidora (fila priorizada, SLA, despacho, KPIs) | concessionária | tela 3 | P1 | simulação rotulada |
| Prazos de resposta: reenvio aos 30 min com aviso ao síndico; escalada para ANEEL e Procon aos 2 h (+2 h em crise; prepara, não envia) | agente, síndico | tela 3, relatório | P1 | texto preparado, nada é enviado |
| Confirmação da causa (síndico com foto, ou concessionária) e aprendizado por trecho | síndico, concessionária | telas 2 e 3 | P1 | histórico simulado |
| Saúde dos sensores | condomínio, concessionária | mapa e tela 3 | P2 | simulado |
| Trechos com queda recorrente (das causas confirmadas) | concessionária | tela 3 | P2 | histórico simulado |
| Mapa de risco, poda priorizada, alerta de desgaste, modelador de bateria | condomínio, concessionária | **só README e slide** | visão | não entra no build |
| Integração real com concessionária ou Comlurb, hardware, 4G ou LoRa, login, cobrança, app | — | não aparece | fora | — |

Regras que valem para todas as telas: tudo o que é mock ou simulado aparece rotulado; nenhum número entra sem fonte ou sem o rótulo "estimativa" ou "simulado"; nada usa IP para localizar; o INMET não é citado.

---

## 1. Tokens de design

### 1.1 Cores (tema único escuro; a tela da concessionária tem tema claro próprio, na seção 5)

| Token | Hex | Uso exclusivo |
|---|---|---|
| `--ink` | `#0B0F17` | Fundo da página |
| `--ink2` | `#121A27` | Fundo de linhas internas (itens de lista, trilhos de barra) |
| `--card` | `#18212F` | Base de painel (o painel usa gradiente, ver 1.4) |
| `--line` | `#2A3649` | Bordas e divisórias |
| `--paper` | `#F2EEE4` | Texto principal |
| `--soft` | `#A9B4C2` | Texto secundário e rótulos |
| `--softd` | `#6E7A8C` | Texto terciário e pendente (nunca abaixo de 13 px) |
| `--amber` | `#FFB627` | **Somente:** sem energia, probabilidade da causa, botão primário, passo do agente em andamento |
| `--cyan` | `#4CC9F0` | Energia ok, sensores, fontes de dados, registro independente |
| `--green` | `#5BD68A` | Causa confirmada no local, aprendizado |
| `--green2` | `#1E9E5A` | Causa confirmada pela concessionária |
| `--red` | `#FF6B57` | Gravidade alta, equipamento médico, erro |
| Mapa (fundo) | `#0E1420` | Fundo do mapa |

Regra de cor (crítica para a banca): **âmbar = o que está sem energia ou o que importa agora**. Não use âmbar para enfeite, status neutro ou título. A ação recomendada usa só uma borda esquerda âmbar, nunca um bloco âmbar sólido.

### 1.2 Tipografia (Google Fonts)

- Títulos e números: **Space Grotesk** 500/700, letter-spacing −0,02em, line-height 1,1.
- Texto: **Inter** 400/500/600/700.
- Dados, IDs, horários e nomes de ferramenta: **JetBrains Mono** 400/700.

Escala (projetada em telão; **nada abaixo de 13 px**):

| Papel | Tamanho / peso |
|---|---|
| Título de tela (relatório) | clamp(30px, 4vw, 46px), Space Grotesk 700, −0,03em |
| Título do mapa | 28px Space Grotesk 700 |
| Número grande (faixa do relatório, KPIs) | 34–36px Space Grotesk 700; cronômetro em JetBrains Mono 700 30px |
| Nome da causa | 34px Space Grotesk 700 |
| Texto da ação recomendada | 21px Space Grotesk 600, line-height 1,3 |
| Corpo | 16px Inter, line-height 1,5 |
| Texto de item de lista | 15px |
| Cabeçalho de painel | 14px Inter 600, cor `--soft`, com ícone de 16 px |
| Rótulos, chips e legendas | 13px |

### 1.3 Espaçamento e forma

- Escala: 4, 8, 12, 16, 18, 24 px. O gap entre painéis é 16 px. O padding do painel é 16 px × 18 px.
- Raios: painel 16 px, mapa 20 px, item interno 10–12 px, chip 999 px, botão 8 px.
- Gutter lateral da página: `max(2vw, 16px)`. Largura total fluida.

### 1.4 Profundidade

- Painel: fundo `linear-gradient(180deg, #1A2433, #161E2B)`, borda 1 px `--line` e sombra `0 1px 0 rgba(255,255,255,.04) inset, 0 12px 32px -12px rgba(0,0,0,.6)`.
- Brilho âmbar ("glow"), só no painel de incidente: `0 0 0 1px rgba(255,182,39,.5), 0 0 40px -6px rgba(255,182,39,.45)`.
- Fundo da página: `radial-gradient(1200px 600px at 70% -10%, #16213A 0, transparent 60%)` sobre `--ink`.

### 1.5 Ícones

Use ícones de traço (Lucide ou equivalente): traço 2, cantos arredondados, 16 px, `currentColor`. Mapeamento: mapa → `map`; relatório → `file-text`; concessionária → `building`; celular → `smartphone`; incidente → `zap`; eventos → `activity`; registro → `shield-check`; raciocínio → `git-branch`; abrangência → `users`; aprendizado → `trending-up`; acionamentos → `send`; foto → `camera`; confirmar → `check`; recusar → `x`; religar → `power`; derrubar → `zap`; "Por quê" → `gauge`. Sem emoji.

### 1.6 Movimento

- Troca de aba: os painéis da tela entram com `opacity 0 → 1` e `translateY 10px → 0` em 500 ms `cubic-bezier(.2,.7,.2,1)`, com atraso de 60 ms entre o 1º, o 2º e o 3º painel. Isso toca só na troca de aba, nunca a cada atualização de dados.
- Botões: hover com `translateY(-1px)`. O primário ganha o glow âmbar.
- Foco: `outline 2px --amber`, offset 2 px, em todo elemento clicável.
- `prefers-reduced-motion: reduce` desliga todas as animações.

---

## 2. Casca (comum às 4 telas)

### 2.1 Cabeçalho (sticky no topo)

- Fundo `rgba(11,15,23,.8)` com `backdrop-filter: blur(12px)` e borda inferior `--line`. Uma linha só.
- Esquerda: um quadrado âmbar de 14 px (raio 4) que "respira" (o glow pulsa a cada 3 s), depois "[Nome]" em Space Grotesk 700 19px e o subtítulo "Registro independente da qualidade da energia · Laranjeiras" em 13px `--soft`. **O nome do produto ainda é `[Nome]`**; deixe numa constante única.
- Centro: as abas como controle segmentado (fundo `--ink2`, borda `--line`, raio 12, padding 4). Cada aba tem ícone + texto, 14px 600:
  - "Mapa ao vivo", "Relatório", "Concessionária (simulação)" e "Estou sem luz".
  - Aba ativa: fundo `--card`, ícone âmbar e sombra leve.
  - Badge de novidade: círculo âmbar de 18 px com "1" em 11px `--ink`. Aparece em "Relatório" e em "Concessionária" quando a ocorrência é enviada e some ao abrir a aba.
- Direita: o relógio da demo em JetBrains Mono 13px `--soft`, formato `HH:MM:SS`.

### 2.2 Barra "Controle da demo" (flutuante)

- Posição fixa no canto inferior direito (16 px das bordas). **Ela fica fora do cabeçalho**, porque o `backdrop-filter` do cabeçalho prenderia o `position: fixed`.
- Fundo `rgba(18,26,39,.92)` com blur, borda `--line`, raio 14 e sombra forte.
- Conteúdo: "Controle da demo" e "(relógio 20× após a queda)" em `--softd`, seguidos dos botões:
  - **"Derrubar trafo-lrj-07"**: primário âmbar, ícone `zap`. Desabilita depois de usado.
  - **"Religar trecho"**: fantasma, ícone `power`. Fica desabilitado até a ocorrência ser enviada.
  - **"Reiniciar"**: fantasma. Volta tudo ao estado inicial.
- Abaixo de 600 px, a barra ocupa a largura toda, sem o texto entre parênteses. A página tem `padding-bottom: 96px` para a barra não cobrir conteúdo.
- Os botões chamam o simulador do Samuel ("derrubar trecho X" = mesmo evento `last_gasp` do sensor). No modo mock, eles disparam o roteiro da seção 7.

---

## 3. Tela 1 — Mapa ao vivo (`#mapa`)

**O que a banca vê em 3 segundos:** um bairro escuro com uma mancha âmbar onde caiu, e um cronômetro "Sem energia há".

### 3.1 Layout

- Grid de 2 colunas: `minmax(0,1fr) 360px`, gap 16, padding vertical 16. Abaixo de 1000 px, uma coluna (mapa em cima).
- O mapa tem altura `max(560px, 100vh − 170px)` acima de 1000 px de largura (no telão ele ocupa a tela), 560 px entre 600 e 1000 px, e 600 px abaixo de 600 px (para caber chips e legenda). Raio 20.

### 3.2 Mapa (Leaflet, mapa real de Laranjeiras)

- Leaflet 1.9.4. O CSS do Leaflet tem de estar carregado, ou os tiles se desalinham.
- O `div` do mapa ocupa o cartão inteiro (`position:absolute; inset:0; z-index:0`), com fundo `#0E1420`. O blecaute, o banner, o título, os chips e a legenda são overlays **fora** do Leaflet, por cima dele. Nenhuma regra CSS genérica do tipo `.mapbox svg {…}` pode existir, porque ela quebra o SVG interno do Leaflet.
- Opções: `zoomSnap: .25`, `minZoom: 15.5`, `maxZoom: 18`, `scrollWheelZoom: false` (a página rola normalmente), arrasto ligado. `maxBounds` `[[-22.9206,-43.2090],[-22.9582,-43.1682]]` com `maxBoundsViscosity: 1`.
- Controle de zoom embaixo à direita, botões de 34 px, fundo `rgba(24,33,47,.92)`, texto `--paper`, borda `--line`, raio 10. Escondido abaixo de 600 px (pinça funciona).
- Enquadramento: `fitBounds` nos centros dos 7 trechos com `pad(.08)`, `paddingTopLeft [16, 96]` e `paddingBottomRight [16, 64]`. Abaixo de 600 px de largura do cartão, enquadre só os trechos 05, 07, 08 e 09 mais o chamado 1746, com `pad(.04)`, `paddingTopLeft [16, 140]` e `paddingBottomRight [16, 110]`. Garanta que a vista nunca passe dos tiles: depois do `fitBounds`, se o zoom ficar abaixo de `getBoundsZoom(maxBounds, true)` (arredondado para cima em passos de .25), suba para ele. **Não use `setMinZoom` fracionário nem `tileLayer.redraw()`**: no Leaflet 1.9.4 os dois deixam o zoom dos tiles fracionário e o mapa fica sem tiles. Para recarregar a camada, remova e adicione de novo. Quando o incidente abre, centralize o mapa no centroide da área afetada com `panTo` animado (1,2 s), uma vez por incidente; no "Reiniciar", volte ao enquadramento inicial. Refaça o enquadramento quando a largura do cartão mudar mais de 40 px (`ResizeObserver` + `invalidateSize`), e chame `invalidateSize` ao voltar para a aba do mapa.
- Atribuição embaixo à direita, sempre visível: "Leaflet | © OpenStreetMap contributors" (link para openstreetmap.org/copyright). Estilo: 10,5 px, texto `--softd`, links `--soft`, fundo `rgba(11,15,23,.82)`.

**Base de tiles: como o mapa fica escuro**

O protótipo usa tiles do OpenStreetMap recoloridos para a paleta escura. Os 289 tiles prontos (são dados, não código) estão na pasta do projeto em `front/tiles-laranjeiras/{z}/{x}/{y}.jpg`: copie para `/front/public/tiles/`. Se o time preferir gerar no evento, a receita leva poucos minutos num script curto, no começo do build:
1. Baixe os tiles OSM padrão de z16 (x 24902–24909, y 37056–37063) e z17 (x 49804–49818, y 74113–74127), que são 289 tiles. Use um User-Agent identificável e respeite a política de uso do OSM.
2. Recolora cada tile: converta para luminância, inverta, e mapeie de `#0E1420` (escuro) a `#5A6B85` (claro), preservando um leve tom verde nas áreas de mata. Salve em JPEG com qualidade ~80.
3. Sirva os arquivos de `/front/public/tiles/{z}/{x}/{y}.jpg` e aponte o `L.tileLayer` para eles, com `minNativeZoom: 16` e `maxNativeZoom: 17`.

Assim o mapa **não depende de internet** no evento. Esse é o caminho principal, não o plano B.

- Se der tempo e houver rede, a alternativa online é o OSM padrão (`https://tile.openstreetmap.org/{z}/{x}/{y}.png`) com o filtro CSS `invert(1) hue-rotate(180deg) brightness(.75) saturate(.6)` aplicado só no `.leaflet-tile-pane`.
- **Não use CARTO `dark_all`**: hoje ele devolve "API KEY REQUIRED" sem chave. Stadia "Alidade Smooth Dark" funciona sem chave em `localhost`, mas não em domínio público sem cadastro.
- **Último recurso**, se nem os tiles locais carregarem: o cartão mostra só o fundo `#0E1420` com os marcadores (eles não dependem de tiles), e o texto centralizado "Mapa indisponível offline · mostrando só os dados" em 13 px `--softd`. A demo continua funcionando.
- Opcional: uma imagem estática (os tiles z17 costurados) via `L.imageOverlay` nos mesmos limites serve como fallback de um arquivo só.

**Overlays de topo** (fora do Leaflet):
- À esquerda: o título "Laranjeiras agora" e o subtítulo em 13px `--soft`, que muda por estado:
  - normal: "Todos os trechos com energia · fontes: sensores próprios, relatos e dados públicos"
  - queda: "Queda em 2 trechos desde HH:MM:SS"
  - volta: "Energia voltou às HH:MM:SS · registro fechado"
- No topo à direita: chips de camada (13px, fundo `rgba(18,26,39,.9)`, borda `--line`; o chip ativo tem borda `--soft`):
  - "Sensores" (bolinha ciano), ligado por padrão;
  - "Área afetada" (âmbar), ligado;
  - "Relatos" (branco), ligado.
  Não existe chip nem camada de risco: o mapa de risco é da frente de prevenção, que fica fora do build (CLAUDE.md, seção 2).
  Cada chip liga e desliga um `L.layerGroup` (adicionar ou remover do mapa). Não recrie o mapa.
- Legenda embaixo à esquerda, em 13px (11px abaixo de 600 px): "com energia" (bolinha ciano), "sem energia" (âmbar), "sensor âncora do trecho" (losango), "relato de morador" (bolinha branca) e "chamado 1746 (simulado)" (gota verde).

### 3.3 Marcadores (use `circleMarker` e `divIcon`; sem ícones de imagem)

**Regra de desempenho e animação:** crie cada marcador **uma vez** e depois só troque o estilo (`setStyle`) ou o ícone (`setIcon`) quando o estado do ponto mudar. Não limpe e recrie as camadas a cada evento, porque isso reinicia as animações de pulso e de onda.

| Elemento | Com energia | Sem energia |
|---|---|---|
| Ponto simulado | `circleMarker` raio 3,6 px, sem borda, ciano, opacidade .85 | raio 4,8 px, âmbar, opacidade 1, e `bringToFront()` |
| Sensor âncora (1 por trecho) | `divIcon` 16 × 16: losango de 14 px (quadrado girado 45°), fundo `--ink`, borda 2,5 px ciano; rótulo mono 11px 600 `#C9D2DD` à direita (ex.: "lrj-07"), com sombra de texto `--ink` | borda e rótulo âmbar, fundo `#2A1E05`, e um anel âmbar pulsando atrás (28 px, escala .45 → 1,9, opacidade .95 → 0, 1,6 s, infinito) |
| Relato de morador | `circleMarker` branco de raio 5 px, borda 2 px `--ink` | — |
| "Você" (relato do próprio aparelho) | `divIcon`: círculo branco de 14 px com borda 2,5 px `--ink` e o rótulo "você" em Inter 11px 700 acima | — |
| Estação Alerta Rio Laranjeiras | `divIcon` quadrado de 18 px, raio 5, fundo `--ink`, borda 2 px `--soft`, com "AR" em mono 8px 700. Rótulo centralizado acima em duas linhas, mono 11px: "**Alerta Rio · Laranjeiras**" (`--paper`) e "pluviômetro · posição aprox." (`--soft`). Sempre visível; rótulo escondido abaixo de 600 px | — |
| Chamado 1746 (simulado) | aparece quando o incidente abre. `divIcon` em gota de 18 px (raio `50% 50% 50% 0`, girada −45°), verde `--green`, borda 2 px `--ink`. Rótulo à direita, mono 11px: "chamado 1746 · queda de árvore" em verde e "simulado" em `--soft` | — |

Trechos do cenário: os mesmos IDs do simulador, com coordenadas reais em ruas de Laranjeiras.

| trecho_id | lat, lon (centro) | rua de referência |
|---|---|---|
| trafo-lrj-03 | -22.93122, -43.18108 | R. Gago Coutinho |
| trafo-lrj-04 | -22.93330, -43.18500 | R. Ipiranga |
| trafo-lrj-05 | -22.93567, -43.18591 | R. Soares Cabral |
| trafo-lrj-06 | -22.93094, -43.19014 | R. Pereira da Silva |
| trafo-lrj-07 | -22.93845, -43.19225 | R. das Laranjeiras × General Glicério |
| trafo-lrj-08 | -22.93664, -43.18984 | R. das Laranjeiras × Cardoso Júnior |
| trafo-lrj-09 | -22.93525, -43.19377 | R. Alice |

Outros pontos fixos:

| Elemento | lat, lon | Observação |
|---|---|---|
| Estação Alerta Rio Laranjeiras | -22.93553, -43.18863 | posição aproximada; confira no cadastro de estações do Alerta Rio e corrija se der tempo |
| Chamado 1746 de árvore | -22.93995, -43.19445 | simulado, a ~300 m do trafo-lrj-07 |
| "Você" (relato do aparelho na demo) | -22.93800, -43.19110 | dentro da área afetada |

São 9 pontos por trecho, espalhados num raio de 40 a 150 m, com seed fixa. O 1º ponto é o sensor âncora, no centro do trecho. A queda da demo atinge **trafo-lrj-07 e trafo-lrj-08: 18 pontos, 9 prédios**, os mesmos trechos do Exemplo 1 do prompt do agente. Os dois são vizinhos (~320 m), dentro do raio de agrupamento de 500 m.

### 3.4 Área afetada

- O polígono é o fecho convexo dos pontos sem energia (calculado em `[lon, lat]`), expandido ~35 m para fora a partir do centroide. Use o `abrangencia.poligono` da ocorrência quando ele chegar.
- `L.polygon` num pane próprio acima dos pontos (z-index 420): preenchimento âmbar opacidade .10, contorno âmbar de 1,6 px tracejado `6 5`, `lineJoin: round`.
- Atrás de tudo (pane com z-index 350, abaixo dos marcadores): um brilho radial âmbar de 340 px centrado no centroide (`radial-gradient(closest-side, rgba(255,182,39,.30), transparent)`), como `divIcon`.
- Embaixo do polígono, o rótulo "área afetada · 18 pontos" em mono 12px 700 âmbar, centralizado, com sombra de texto `--ink`.

### 3.5 Momento da queda (o ponto alto da demo)

Disparado pelo primeiro `last_gasp` de um incidente de rede:
1. **Blecaute**: uma camada preta sobre o mapa vai de opacidade 0 → .82 (12%) → .6 (30%) → .8 (38%) → .18 (100%) em 1,6 s. Remova a classe aos 1,8 s para que a animação **não repita** ao trocar de aba.
2. **Tremor** do mapa: translateX −4, 4, −3, 2, 0 px em 450 ms, uma vez.
3. **Banner** central, 84 px abaixo do topo do mapa: fundo âmbar, texto `--ink`, raio 12, glow âmbar. Conteúdo: uma bolinha `--ink` piscando (1 s), "Queda detectada" (Space Grotesk 22px) e "trafo-lrj-07 · trafo-lrj-08 · HH:MM:SS" (mono 13px 700). Ele entra descendo (−24 px → 0, 500 ms, com leve overshoot) e sai aos 5,2 s. Abaixo de 600 px, mostre só "Queda detectada".
4. **Ondas**: 3 anéis âmbar de 2 px saindo do sensor âncora do trafo-lrj-07 (diâmetro 340 px, escala .05 → 1, opacidade .95 → 0, 2,2 s, com atrasos de 0, 0,7 e 1,4 s) durante 2,6 s. Faça como **um único** `divIcon` com 3 `<i>` animados por CSS, adicionado na queda e removido aos 2,6 s (não recrie a cada ponto que apaga).
5. Os pontos apagam em sequência, 150 ms entre um e outro (ciano → âmbar).

### 3.6 Coluna lateral (de cima para baixo)

**a) KPIs** (painel; 3 colunas iguais; número em Space Grotesk 36px 700 e rótulo em 13px `--soft`). Abaixo deles, separada por uma linha `--line`, vai a **linha de saúde dos sensores (P2)** em 13px `--soft`: uma bolinha verde de 8 px com halo, "**63/63 sensores online**" em `--paper` e " · bateria média 92%". Durante a queda, acrescente " · 18 em bateria agora".
1. **"pontos sem energia"**, número âmbar (sempre o primeiro);
2. "avisos de moradores", número `--paper`;
3. "com energia", número ciano.

**b) Incidente**
- Sem incidente: o cabeçalho "Incidente" e o texto "Nenhuma queda agora. Use “Derrubar trafo-lrj-07” para simular o vendaval."
- Com incidente aberto (painel com glow âmbar e gradiente âmbar no topo):
  - Cabeçalho âmbar "Sem energia há" com ícone `zap`.
  - Cronômetro `MM:SS` em JetBrains Mono 700 28px âmbar, atualizado a cada tick.
  - Título em Space Grotesk 20px: "Falha de rede" enquanto o agente analisa, depois "Árvore na rede · 85%", e "Árvore na rede · confirmada" após a confirmação.
  - Linha em 13px `--soft`: "18 pontos · 9 prédios · N relatos · desde HH:MM:SS".
  - **Linha do síndico** (P1, seção 3.7): caixa com borda `--line`, raio 10, padding 8 × 10, 13px; à esquerda o estado, à direita o botão secundário "Ver mensagem" (ícone `smartphone`), que reabre o celular simulado. Estados: "Síndicos avisados por WhatsApp" / "aguardando confirmação, até 5 min; não trava o fluxo"; "✓ Síndico confirmou a queda no local · HH:MM" em verde; "Síndico sem resposta em 5 min" / "o registro segue com sensores e relatos"; "Síndico informou que tem luz · conferindo o ponto". O título é Inter 14px 600, não herda a fonte grande do painel.
  - Linha de status: enquanto analisa, um spinner de 12 px (borda `--line` com topo âmbar) e "Agente: <título do passo em minúsculas>…"; depois "Light e Comlurb acionadas · protocolo <protocolo>".
  - Botão primário "Ver relatório" (ícone `file-text`), que leva a `#rel`.
- Depois de "Religar": o painel perde o âmbar, o cabeçalho fica ciano "Energia voltou · registro fechado" com ícone `power`, e o cronômetro para e fica ciano.

**c) Eventos ao vivo** (altura máxima 260 px com rolagem; mono 13px; cada linha tem `HH:MM:SS` e o texto):
- Linha comum: texto `--paper`. Linha de alerta (`last_gasp` de âncora, incidente aberto, POST, causa confirmada): âmbar. Linha de relato: branca.
- A linha nova entra no topo com um flash de fundo âmbar (.12 → 0, 600 ms). **Só a primeira linha anima.**
- Textos literais por evento:
  - `heartbeat <trecho> · 127 V`
  - `last_gasp <ponto_id>`
  - `last_gasp <trecho> (âncora <ponto_id>)`
  - `incidente aberto · falha de rede · 9 prédios`
  - `relato web · gps`
  - `WhatsApp → síndico ou portaria de 9 prédios: "queda no seu trecho, confirma?" + link para moradores`
  - `síndico confirmou a queda · Cond. Pires de Almeida 120 (peso alto, pessoa no local)` (branca, como relato)
  - `síndico: prédio com luz · sensores seguem como fonte`
  - `síndico sem resposta em 5 min · segue com sensores e relatos`
  - `relato web · você`
  - `agente → <ferramenta>`
  - `POST /ocorrencias → 201 <protocolo>`
  - `Comlurb: pedido de desobstrução e poda enviado`
  - `causa confirmada (local|concessionária) · <causa> · <quem>`
  - `PATCH <ocorrencia_id> → <status>`
  - `energia_voltou <trecho> (âncora <ponto_id>)`
  - `relatório fechado · duração MM:SS · pergunta ao síndico a causa real`


### 3.7 Mensagem ao síndico (celular simulado, P1)

Fluxo do produto: quando os sensores detectam a queda, o sistema manda **uma** mensagem de WhatsApp **por prédio**, ao síndico ou à portaria (não a cada morador). A mesma mensagem traz o link "Estou sem luz" para o síndico encaminhar no grupo dos moradores; o site cuida do volume (quantos apartamentos, equipamento médico, fotos).

- **Peso**: a confirmação do síndico vale muito, porque vem de uma pessoa no prédio. Ela reforça o registro e a causa; **nunca trava** o fluxo.
- **Redundância**: sem resposta em **5 min** (15 s reais na demo, pelo relógio 20×), o fluxo segue só com sensores e relatos. A confirmação ainda pode chegar depois.
- **Hoje só o link é construído.** A mensagem aparece num **celular simulado** com a etiqueta "SIMULAÇÃO". A API oficial do WhatsApp não é viável no evento por causa da verificação da Meta. Não cite preços.

Celular simulado (fixo no canto inferior esquerdo, acima da barra da demo; 320 px; raio 28; fundo `#05080D`, borda `--line`, sombra forte; entra subindo 24 px em 350 ms). Abaixo de 700 px, ocupa a largura com 12 px de margem e `bottom` 128 px.
- Abre sozinho quando o incidente abre (3 s após a queda) e reabre pelo botão "Ver mensagem" do painel de incidente. "×" fecha.
- Topo: etiqueta `simtag` "SIMULAÇÃO · WhatsApp ao síndico".
- Cabeçalho da conversa (fundo `#1A2620`): avatar âmbar "RI", "Registro independente · Laranjeiras" e "para: síndico · Cond. Pires de Almeida 120" (12px `#8696A0`).
- Balões recebidos (fundo `#1E2A24`, texto `#E9EDEF`, 13px, hora à direita em 11px):
  1. "**Queda de energia no seu trecho**" / "Os sensores identificaram queda no trafo-lrj-07 às HH:MM. O Cond. Pires de Almeida 120 está sem luz? Confirme com um toque."
  2. "Para os moradores, encaminhe no grupo do prédio. Cada um avisa com um toque e diz se há equipamento médico em casa:" e o link mono ciano `[nome]/sem-luz/lrj-07`, que abre `#mob` e fecha o celular.
- Botões de resposta (largura total, fundo `#1E2A24`, texto ciano 14px 600): "Sim, estamos sem luz" e "Não, temos luz". Abaixo, em 12px: "Sem resposta em 5 min, o registro segue só com sensores e relatos."
- Depois de "Sim": balão enviado (fundo `#1F4F3A`, à direita, "✓✓") e a resposta "Obrigado. Confirmação registrada com peso alto, porque vem de quem está no prédio. Encaminhe o link acima no grupo dos moradores." Depois de "Não": "Registrado. Os sensores seguem como fonte e vamos conferir o seu ponto."
- Sem resposta em 5 min: a nota vira "Sem resposta em 5 min. O registro seguiu com sensores e relatos; a confirmação ainda pode chegar." e os botões continuam.
- Rodapé (12px `--softd`): "Uma mensagem por prédio (síndico ou portaria), 9 no total. Os moradores entram pelo link."
- A confirmação da **queda** aqui é diferente da confirmação da **causa** (caixa "Síndico, você vê a causa?" do relatório, com foto), que continua igual.

---

## 4. Tela 2 — Relatório de ocorrência (`#rel`)

**O que a banca vê em 3 segundos:** "Queda por árvore na rede aérea", "Sem energia há 04:03" em âmbar, "85%" no anel e a ação recomendada.

### 4.1 Estado vazio

Centralizado: o ícone `file-text` de 40 px em `--softd`, o título "Nenhum relatório ainda" (28px) e o texto "O relatório aparece aqui quando o agente diagnostica uma queda de rede."

### 4.2 Cabeçalho

- Linha 1, em mono 13px `--soft`: `<ocorrencia_id> · início HH:MM:SS`.
- Título: "Analisando queda em Laranjeiras" enquanto o agente roda, e "Queda por árvore na rede aérea" depois do diagnóstico. Se a causa confirmada for outra, vira "Queda por <causa em minúsculas>".
- Linha de chips (13px, 700, pílula):
  1. "Registro independente": ciano, com bolinha ciano e borda `rgba(76,201,240,.4)`.
  2. Status: "Em análise" (texto e borda âmbar), depois "Ocorrência aberta" (neutro) e "Energia voltou" (ciano).
  3. "Gravidade alta" (texto e borda `--red`).
  4. Texto solto em 14px `--soft`: "Falha de rede · Laranjeiras · trafo-lrj-07 e trafo-lrj-08".
- À direita: o botão fantasma "Ver na concessionária" (ícone `building`), desabilitado até a ocorrência ser enviada.

### 4.3 Faixa de números (4 colunas; 2 colunas abaixo de 800 px)

Um bloco único, raio 16, divisórias de 1 px `--line` entre as células. Em cada célula: rótulo em 13px `--soft`, número em 34px 700 e detalhe em 13px `--soft`.

| Rótulo | Número | Detalhe | Campo |
|---|---|---|---|
| "Sem energia há" (depois "Duração da queda") | `MM:SS` em mono 30px **âmbar**, contando (ciano parado após a volta) | "desde HH:MM" | `inicio` (e o fim, ver lacunas) |
| "Prédios afetados" | 9 | "18 pontos de medição" | `abrangencia.predios_afetados`, `abrangencia.pontos_afetados` |
| "Com equipamento médico" | 2, em `--red` | "moradores, com consentimento" | `gravidade.moradores_com_equipamento_medico` |
| "Autonomia das baterias" | "190 min" | "bomba d'água, elevador, portão" | `autonomia_restante_min`, `gravidade.cargas_essenciais_em_bateria` |

Tradução das cargas: `bomba_agua` → "bomba d'água", `elevador` → "elevador", `portao` → "portão".

### 4.4 Grid principal

São 2 colunas `1.35fr 1fr`, gap 16, e uma coluna abaixo de 1000 px. A coluna esquerda é **Causa** e **Raciocínio**. A direita é **Ação**, **Acionamentos**, **Registro** e **Aprendizado**, nessa ordem.

### 4.5 Painel da Causa (esquerda, o coração da tela)

**Topo** (grid `1fr 150px`, alinhado ao centro; empilha abaixo de 600 px):
- Rótulo "Causa" + selo (veja os 3 níveis abaixo).
- O nome da causa em 34px 700: "Calculando…" antes do diagnóstico, depois "Árvore na rede".
- A linha "Categoria `arvore` · uma de 8" em 13px. Se confirmada outra causa, acrescente " · o motor previa `arvore` (85%)".
- **Anel de probabilidade** (coluna de 150 px, centralizado):
  - O anel é um SVG de 132 × 132, raio 60 e traço 12, com trilho `--ink2` e arco âmbar proporcional a `confianca_reportada`, começando no topo, com ponta arredondada.
  - **Dentro do anel vai só o número**, "85%", em Space Grotesk 700 32px, centralizado com folga. **Nenhum outro texto dentro do anel** (esse bug já aconteceu).
  - **Abaixo do anel**, fora do círculo, em 12px `--soft` centralizado: "chance de ser árvore na rede" e, numa segunda linha em `--softd`, "(teto sem confirmação)". Antes do diagnóstico, "—" no anel e "calculando" abaixo.
  - Confirmada: anel cheio verde (`--green`, ou `--green2` se pela concessionária), "✓" verde dentro e, abaixo, "causa confirmada" e "o motor previa 85%" em duas linhas.

**Selo da causa**, em 3 níveis (pílula 12px 700):

| Nível | Texto | Estilo |
|---|---|---|
| Provável | "Provável · 85%" | fundo âmbar 15%, texto âmbar, borda âmbar 50% |
| Confirmada no local | "✓ Confirmada no local" | fundo verde 15%, texto `--green`, borda `--green` |
| Confirmada pela concessionária | "✓✓ Confirmada pela concessionária" | fundo `--green2`, texto branco |

**"Por quê"** (subtítulo em 13px 600 `--soft`): 3 linhas, cada uma num item `--ink2` com raio 10, ícone âmbar de 18 px, título em 14px 700 e fonte em 13px `--soft`. A ordem é a do maior fator de Bayes (vem de `motivos`):
1. ícone `activity`, "Chamado de árvore a 300 m", "1746 (data.rio)";
2. ícone `zap`, "Vento de 60,4 km/h", "Alerta Rio, estação Vidigal";
3. ícone `users`, "Dois trechos caíram juntos", "Sensores âncora, em 40 s".

Enquanto o agente roda, as linhas aparecem conforme cada ferramenta responde: simultaneidade após `consultar_trecho`, vento após `buscar_vento`, 1746 após `buscar_chamados_1746`. Antes disso fica uma linha esmaecida: "Aguardando os sinais" / "Sensores, clima e 1746". **Nunca mostre fórmulas nesta tela.**

**"Causas consideradas"** (depois do diagnóstico): barras horizontais com nome (110 px), trilho de 12 px (`--ink2`, raio 6) e valor mono 12px 700 à direita.
- Árvore na rede 85%, com a barra âmbar.
- Poste caído 2% e Outras 1%, com barras `--softd`.
- Regras da metodologia: a barra do topo mostra a **confiança reportada** (com teto), nunca a posterior crua (97,6%). Causas abaixo de 1% somam em "Outras". A barra tem largura mínima visível de 1,2%. A largura anima em 600 ms.

**Rodapé do painel**: à esquerda, em 13px `--soft`, "Estimativa. Confirmada quando o síndico mandar foto ou a concessionária fechar a ocorrência." (some depois da confirmação); à direita, o link ciano "Ver metodologia" com ícone, abrindo em nova aba o arquivo `docs/05b-metodologia-motor-de-causa.md` no GitHub do repositório (o link do claude.ai é privado).

**"O agente aprendeu"** (só depois de confirmar): caixa com borda `--green` e fundo verde 7%, título verde com ícone `trending-up`, e o texto "+1 em <causa> nas contagens do trafo-lrj-07. A próxima queda parecida neste trecho já começa mais perto da causa certa." Não mostre números de prior aqui. (É a camada 3 do motor: contagens Dirichlet por trecho.)

**Caixa de confirmação** (aparece quando a ocorrência é enviada; borda tracejada `--line`, raio 12):
- Estado pendente:
  - Título "Síndico, você vê a causa?" e o texto "Uma confirmação no local transforma a causa provável em fato registrado."
  - Botões: "Enviar foto" (fantasma, ícone `camera`; depois de anexar vira "Trocar foto" e mostra uma miniatura de 120 × 80, raio 8), "Confirmar: árvore na rede" (fundo `--green`, texto `--ink`, ícone `check`) e "Não foi isso" (fantasma, ícone `x`).
- Depois de "Não foi isso": o título "Qual foi a causa real?" com chips "Poste caído", "Desgaste", "Sobrecarga" e "Desconhecida", e o botão "Voltar". Escolher uma opção confirma essa causa e marca que o motor errou.
- Estado confirmado: borda `--green`, fundo verde 7%, a miniatura (se houver foto) e "Confirmada no local: Árvore na rede" / "<quem> · HH:MM:SS". Com foto, acrescente em mono 11px "evidencia_url: <arquivo>". Se a causa confirmada for diferente da prevista: "O agente errou a causa. O caso entra no aprendizado para recalibrar o trecho."
- A ação envia `PATCH /ocorrencias/{id}` com `causa_confirmada`, `confirmado_por` (`sindico`, `foto_sindico` ou `foto_morador`), `evidencia_url` e `confirmado_em`.

### 4.6 Painel "Como o agente chegou lá"

Uma lista de 6 cartões (`--ink2`, borda `--line`, raio 12, padding 12 × 14). Cada cartão tem 3 colunas: o círculo do passo (30 px), o conteúdo e a pílula de conclusão.
- Círculo: em espera, fundo `--card` e número `--soft` (o cartão todo com opacidade .35); **em andamento**, fundo âmbar com número `--ink`, borda âmbar e sombra pulsando (0 → 4 px âmbar 22%, 1,4 s); feito, fundo ciano com "✓" `--ink` entrando com um "pop" (escala .6 → 1,15 → 1, 350 ms).
- Linha 1: o título em 15px 700 e o nome da ferramenta em mono 12px `--softd`.
- Linha 2: o resultado em 15px `--soft`, seguido de " · <fonte>" em mono 12px ciano. Em espera, o texto é "Aguardando".
- Pílula de conclusão: 11–12px 700, fundo ciano 12% e texto ciano. Só a do passo 5 é âmbar sólida.

| # | Título | Ferramenta | Resultado (literal) | Fonte | Pílula |
|---|---|---|---|---|---|
| 1 | "Conferiu a agenda de manutenção" | `consultar_manutencao_programada` | "Nenhum desligamento programado para Laranjeiras hoje." | Agenda Light | "descarta manutenção" |
| 2 | "Conferiu os trechos" | `consultar_trecho` | "18 pontos em 2 trechos caíram em 40 s, em 9 prédios diferentes. Tensão normal até o corte, sem oscilação antes." | Sensores âncora | "falha de rede" |
| 3 | "Buscou o clima da hora" | `buscar_vento · buscar_chuva` | "Vento máximo de 60,4 km/h no Vidigal nas 2 h antes do corte. Sem chuva: 0,0 mm na estação Laranjeiras." | Alerta Rio · snapshot 29/07/2026 | "vento forte" |
| 4 | "Buscou chamados de árvore" | `buscar_chamados_1746` | "1 chamado de queda de árvore a 300 m do trecho (cenário simulado)." | 1746 | "árvore perto" |
| 5 | "Calculou a causa" | `calcular_probabilidades` | "Nenhuma regra dura (R1 a R5) decidiu. O motor de causa deu árvore na rede com 85% (teto sem confirmação). Poste caído ficou em 2%." | Motor de causa | "árvore · 85%" (âmbar) |
| 6 | "Acionou concessionária e Comlurb" | `enviar_ocorrencia · enviar_pedido_comlurb` | "Ocorrência enviada à Light. Pedido à Comlurb: desobstrução da rede e poda de afastamento." | API mock | "protocolo recebido" |

Os nomes das ferramentas são os do prompt do agente (seção 2). Se o Samuel renomear alguma até as 11h, use o nome novo. Quando um passo chama duas ferramentas, mostre as duas separadas por " · ".

O texto de cada passo vem da resposta real da ferramenta. Os valores acima são os do cenário do vendaval. Embaixo da lista, depois do diagnóstico, em 13px `--soft`: "Descartadas: ~~manutenção programada~~ (sem aviso na agenda) · ~~falha local~~ (9 prédios caíram juntos) · ~~sobrecarga~~ (sem tensão baixa antes do corte)".

Abaixo de 600 px, o cartão vira 2 colunas: a pílula desce para baixo do título e o nome da ferramenta vai para uma linha própria.

### 4.7 Coluna direita

**a) Ação recomendada**: painel com **borda esquerda âmbar de 4 px** (não é bloco âmbar), cabeçalho âmbar "Ação recomendada" com ícone `zap` e o texto em 21px Space Grotesk 600, vindo de `acao_recomendada`. Antes do diagnóstico: "Aguardando o diagnóstico".
  - Texto do cenário do vendaval: "Equipe aos trechos trafo-lrj-07 e trafo-lrj-08. Comlurb: desobstrução da rede e poda de afastamento. Priorizar os prédios com equipamento médico." Mantenha curto: no máximo 3 linhas em 1440 px.
  - Abaixo, em 13px `--soft`: "Sem remoção da árvore: ela só entra com avaliação técnica (árvore morta, inclinada ou caída)."
  - **Regra de árvores** (aprovada; vale para o texto do agente e para o pedido à Comlurb). A ordem dos pedidos é: (1) desobstrução da rede, quando há galho sobre a fiação durante a queda; (2) poda de afastamento, o padrão; (3) poda de limpeza; (4) avaliação técnica de remoção, só com evidência (árvore morta, inclinada ou caída). No vendaval o pedido é "desobstrução da rede + poda de afastamento", **sem remoção**. A tela nunca escreve "remoção de árvore" como ação.

**b) Acionamentos**: 3 linhas `--ink2` em 15px, com o rótulo à esquerda e o status em mono 12px 700 ciano à direita:
- "Light · API proposta": `<protocolo>`, ou "pendente";
- "Comlurb · desobstrução e poda": "pedido enviado", ou "pendente";
- "ANEEL e Procon" (13px `--soft`): "reenvio em 30 min · escala em 2 h" antes do reenvio; "demanda reenviada · escala em 2 h (+2 h de crise)" depois dele; "reclamação pronta" em vermelho quando escalada; "não precisou" quando aceita.

**c) Registro independente**: painel com contorno ciano 25%, cabeçalho ciano com ícone `shield-check` e o texto "Medido pelos sensores do bairro, não pela concessionária. Vale como prova para ressarcimento." em 14px `--soft`. Depois vem uma linha do tempo (grid `70px 1fr`, divisórias `--line`, 13px) com a hora em mono 12px 700 ciano (verde nos eventos de confirmação), ordenada por hora:
- "Queda medida por 2 sensores âncora (trafo-lrj-07, trafo-lrj-08)"
- "Incidente aberto: 18 pontos, 9 prédios · síndicos avisados por WhatsApp (simulado)"
- "Síndico confirmou a queda no local (peso alto: pessoa no prédio)" com hora verde, ou "Síndico sem resposta em 5 min: o registro seguiu com sensores e relatos"
- "Ocorrência entregue à Light · <protocolo>" (pendente: "—" e "Ocorrência ainda não enviada", em `--softd`)
- "Causa confirmada no local: <Causa> · <quem> · com foto" (e "pela concessionária")
- "Energia voltou, medida pelos sensores âncora" (pendente: "Volta: aguardando os sensores âncora")
- pendente até confirmar: "Causa: aguardando confirmação no local ou da concessionária"

**d) Aprendizado do agente** (aparece após o envio; P1, cortável):
- O placar "23/29" em Space Grotesk 40px, que vira "24/30" após confirmar uma árvore (ou "23/30" se a causa for outra), com a legenda à direita "causas confirmadas que ele acertou".
- Uma barra verde de 8 px proporcional ao placar.
- O texto: "Quando a causa for confirmada, este caso entra na conta e recalibra o trecho. Histórico simulado." Depois de confirmar, "Acerto registrado. O caso soma +1 nas contagens do trafo-lrj-07 e ajusta a próxima estimativa." (ou "Erro registrado. …").

**Rodapé**, em 12px `--softd`: "Relatório gerado pelo agente. Cenário simulado: sensores, quedas, protocolo e histórico. Vento e chuva vêm do Alerta Rio em 29/07/2026."

---

## 5. Tela 3 — Centro de operações da distribuidora (`#conc`)

**O que a banca vê em 3 segundos:** a ocorrência do vendaval no topo da fila, em vermelho "Crítica", com um cronômetro correndo até o escalonamento para ANEEL e Procon.

**É outro visual de propósito: claro e utilitário, de sistema interno de uma concessionária.** O rótulo "SIMULAÇÃO · API MOCKADA" e a faixa de obra ficam sempre visíveis. Todos os números desta tela são simulados e coerentes com o cenário (trechos 07 e 08, 18 pontos, 9 prédios, 2 moradores com equipamento médico, 190 min de autonomia, 85%, 11 relatos).

Prioridades dentro da tela: **P0** = fila simples, detalhe com causa, evidências e ação, "Aceitar" e "Fechar com causa real". **P1** = prioridade e ordenação da fila, KPIs do dia, SLA com escalonamento, "Despachar equipe", linha do tempo, mapa das ocorrências. **P2** = trechos com queda recorrente, saúde dos sensores e KPI "Sensores".

### 5.1 Tokens próprios

| Elemento | Valor |
|---|---|
| Fundo da tela | `#E9ECEF` |
| Superfícies | `#FFFFFF`, borda `#CDD3DA`, raio 8, sombra `0 8px 24px -14px rgba(27,35,48,.25)` |
| Linhas internas | `#E3E7EB` e `#F1F3F5` |
| Texto | `#1B2330`; secundário `#5A6472`; terciário `#3A4553` |
| Prioridade crítica | `#B42318` (chip com texto branco; borda esquerda do cartão) |
| Prioridade alta | fundo `#FDE7C8`, texto `#7A3E00`, borda `#B45309` |
| Prioridade média | fundo `#DCEBF7`, texto `#0B4A6F`, borda `#1D6FA5` |
| Status | "Aberta" `#FFE2A3`/`#6B4300`; "Em atendimento" `#D6ECFA`/`#0B4A6F`; "Resolvida" `#DDE8DD`/`#2C5530`; "Escalada" `#FFD9D3`/`#7A1F12`. Pílula 12px 700, raio 4 |
| SLA | normal: trilho `#E9ECEF`, barra `#1D6FA5`; menos de 10 min: fundo `#FFF6E0`, borda `#F0C36A`, barra `#B45309`; vencido: fundo `#FDE8E6`, borda `#F2B8B0`, barra e número `#B42318`/`#9A1C12`; aceito: fundo `#EAF5EC`, borda `#B9DDC0`, texto `#1E7A45` |
| Fonte | Inter; JetBrains Mono para protocolo, horários, rotas e o cronômetro. Nenhum texto abaixo de 13 px, exceto o selo "P2" (11px) |
| Botões | primário: fundo `#1B2330`, texto branco; secundário: fundo branco, borda `#1B2330`; raio 6; 13px 600; desabilitado com opacidade .4 |

### 5.2 Estrutura (de cima para baixo)

1. **Faixa de obra**: 8 px de altura, listras diagonais de 14 px alternando `#FFB627` e `#1B2330`.
2. **Cabeçalho branco**: ícone `building` de 20 px, "Centro de Operações · Distribuidora" (Inter 20px 700) e a linha "Recebe `POST /ocorrencias` da API proposta. Lista via `GET /ocorrencias`." em 13px. À direita, o selo "SIMULAÇÃO · API MOCKADA" (fundo `#1B2330`, texto âmbar, mono 12px 700, raio 6).
3. **KPIs do dia (P1)**: 5 cartões em linha (2 colunas abaixo de 1000 px). Rótulo 13px 600 `#5A6472`, número Inter 28px 700, subtítulo 13px.

| Cartão | Antes da ocorrência | Depois do `POST` | Regra |
|---|---|---|---|
| "Ocorrências hoje" | 2 · "nenhuma aberta" | 3 · "1 aberta agora" | anteriores do dia + a nova |
| "Tempo médio de resposta" | 15 min | 15 min; após "Aceitar", a média inclui o aceite desta (ex.: 10 min) | média de (POST → aceite); subtítulo "do POST ao aceite · meta 30 min" |
| "Prédios sem energia agora" | 0 · "nenhum trecho fora" | **9** em `#B45309` · "18 pontos · 2 c/ equip. médico" | volta a 0 quando a energia volta |
| "DEC estimado evitado" | 67 cons·h | 217 cons·h | estimativa: aviso 25 min antes do 1º chamado × 40 unidades por prédio (9 × 40 × 25/60 = 150, mais 67 da manhã). Subtítulo com essa conta |
| "Sensores" (P2, selo "P2") | 63/63 verde · "online · bateria média 92%" | "online · 18 em bateria" | conta dos pontos do mapa |

4. **Grid de 3 colunas** acima de 1560 px: `370px minmax(0,1fr) 330px`, gap 16. Entre 1000 e 1560 px: `350px minmax(0,1fr)`, e a coluna da direita desce para uma linha com 3 cartões lado a lado. Abaixo de 1000 px: uma coluna.

**a) Fila priorizada (esquerda).** Cabeçalho "Fila priorizada" (15px 700) e, à direita, "equip. médico → prédios → autonomia" (13px).
- Mostra só as ocorrências ativas (aberta, em atendimento, escalada), **ordenadas por**: moradores com equipamento médico (desc), depois prédios afetados (desc), depois autonomia restante (asc). As fechadas vão para "Fechadas hoje (N)", um `<details>` recolhido no fim.
- Prioridade do cartão: "Crítica" se houver morador com equipamento médico; "Alta" com 5 ou mais prédios; senão "Média".
- Cartão (botão inteiro clicável; borda esquerda de 4 px na cor da prioridade; selecionado com fundo `#FFF6E0` e borda `#F0C36A`; o novo entra com flash `#FFE2A3` de 1,8 s):
  - linha 1, em grid `auto 1fr auto`: chip de prioridade, protocolo em mono 13px 700 (corta com reticências), pílula de status;
  - linha 2: "HH:MM · <rua> · <trecho(s)>";
  - etiquetas (fundo `#F1F3F5`, 13px): "2 c/ equip. médico" (fundo `#FDE8E6`, texto `#9A1C12`, 700), "9 prédios · 18 pontos", "autonomia 190 min", "arvore 0,85";
  - linha de SLA (só na ocorrência viva): barra de 5 px e o texto "reenvio em MM:SS" (etapa a), "reenviada · escala em H:MM:SS" (etapa b), "escalada · ANEEL e Procon", "aceita em MM:SS" ou "fechada". Nas anteriores, uma nota em 13px.
- Ocorrências anteriores de hoje (simuladas, sempre presentes):

| Protocolo | Hora | Local | Trecho | Causa | Prédios · pontos | Autonomia | Status | Nota | Resposta |
|---|---|---|---|---|---|---|---|---|---|
| LIGHT-20261128-4452 | 11:20 | R. Pereira da Silva | trafo-lrj-06 | desconhecida — | 4 · 8 | 75 min | Em atendimento | "energia voltou às 11:58 · causa em investigação" | 12 min |
| LIGHT-20261128-4439 | 08:15 | R. Gago Coutinho | trafo-lrj-03 | desgaste ✓ 0,62 | 2 · 5 | — | Resolvida | "fechada pela concessionária às 09:40" | 18 min |

  Falha local (um prédio só) **não** entra nesta fila: ela vai para o condomínio, não para a distribuidora.

**b) Detalhe da ocorrência (centro).** Vazio: "Aguardando ocorrências" e "Quando o agente enviar uma ocorrência por `POST /ocorrencias`, ela entra na fila já priorizada. As da fila de hoje são exemplos simulados."
- Cabeçalho: "<ocorrencia_id> · recebido HH:MM" em mono 13px `#5A6472`; título "LIGHT-20261128-4471 · R. Pires de Almeida" (Inter 20px 700); chips "Prioridade crítica", status e "rede · trafo-lrj-07 e trafo-lrj-08".
- **Faixa de escalonamento (SLA, P1)**: caixa com título 14px 700, subtítulo 13px, cronômetro em mono 30px 700 à direita e barra de 8 px que esvazia.
  - **Regra de prazos** (contados a partir do `recebido_em` do 201):
    1. **30 min sem aceite**: o agente **reenvia** a demanda (`enviar_ocorrencia`) e avisa o síndico (`notificar_condominio`). **Não escala ainda.** É o `{{PRAZO_RESPOSTA_MIN}}` do prompt do agente.
    2. **2 h sem aceite**: status vira **"escalada"** e a reclamação para ANEEL e Procon fica pronta (`preparar_escalonamento`; preparada, não enviada).
    3. **Crise**: com mais de 20% dos trechos fora **ou** alerta de temporal do Alerta Rio, somam-se **até 2 h** ao prazo da etapa 2. O vendaval da demo conta como crise: 2 de 7 trechos fora (29%). Logo, a escalada da demo é em 4 h.
  - Demo: o relógio anda 20× depois da queda, então os 30 min do reenvio passam **ao vivo em 90 s**. As 3 h 30 restantes não são esperadas: o apresentador narra, ou aperta "Avançar até o prazo (demo)" (botão 13px secundário, à direita das etapas, visível só na etapa b), que leva o relógio a `recebido_em` + 4 h e dispara a escalada.
  - Etapa a (0 a 30 min): título "Prazo de resposta da distribuidora" · subtítulo "30 min (90 s na demo). Sem aceite, o agente reenvia a demanda e avisa o síndico" · cronômetro `MM:SS` · barra esvaziando em 30 min.
  - Ao passar 30 min: eventos `30 min sem aceite · agente → enviar_ocorrencia (reenvio)` e `agente → notificar_condominio (síndico)`; na linha do tempo do registro, "30 min sem aceite: demanda reenviada e síndico avisado".
  - Etapa b (30 min a 4 h): tema de atenção; título "Demanda reenviada · escalonamento para ANEEL e Procon" · subtítulo "2 h, mais 2 h de crise: o vendaval derrubou 2 de 7 trechos (29%, acima de 20%)" · cronômetro `H:MM:SS` (começa em 3:30:00) · barra esvaziando até as 4 h.
  - Abaixo da faixa, 3 pílulas de etapa (13px, raio 999, borda `#E3E7EB`): "30 min · reenvio à distribuidora e aviso ao síndico", "2 h · escalada para ANEEL e Procon", "+2 h em crise (vendaval: 2 de 7 trechos fora)". A etapa atual tem borda azul `#1D6FA5` e texto 600; as cumpridas ficam com fundo `#F1F3F5` e riscadas.
  - Às 4 h sem aceite: status vira **"escalada"** (`PATCH status=escalada`), eventos `4 h sem resposta · PATCH <id> → escalada` e `agente → preparar_escalonamento (ANEEL, Procon)`. Aparece acima da faixa o alerta vermelho "Sem resposta em 4 h (2 h + 2 h de crise)" / "O registro independente preparou a reclamação para ANEEL e Procon com a linha do tempo medida. Ela não é enviada sem o síndico." A faixa mostra "Escalada para ANEEL e Procon" · "aceite ainda possível; a reclamação fica pronta" · "0:00:00". Na linha do tempo, "4 h sem resposta · reclamação preparada para ANEEL e Procon (não enviada)".
  - Aceita: tema verde, "Aceita pela central" · "prazo cumprido, o escalonamento foi cancelado" · "aceita em MM:SS". No relatório, "ANEEL e Procon" mostra "não precisou".
  - Fechada: "Ocorrência fechada" · "sem pendências".
- **Ações**: "Aceitar" (primário; habilitado em aberta ou escalada) → `PATCH status=em_atendimento`; "Despachar equipe" (P1) → também aceita se ainda não foi, registra "Equipe LRJ-12 despachada · chegada estimada HH:MM (simulado)" (agora + 25 min simulados) e vira "Equipe despachada" desabilitado; select com as 8 categorias + "Fechar com causa real" → `PATCH status=resolvida` com `causa_confirmada`, `confirmado_por=concessionaria`, `confirmado_em`. Depois de fechada: "Fechada com causa real: <causa>" em verde, e o relatório passa para o selo "✓✓ Confirmada pela concessionária".
- **Corpo em 2 colunas** (1 abaixo de 1000 px), caixas com borda `#E3E7EB`, raio 8, título em 13px 700 caixa alta `#5A6472`:
  - esquerda: **Causa provável** ("Árvore na rede" 20px 700 e "85%" em mono `#7A3E00`; barras Árvore 85% (`#B45309`), Poste caído 2%, Outras 1%; os 3 motivos com a fonte à direita: "Chamado de árvore a 300 m · 1746 · simulado", "Vento de 60,4 km/h · Alerta Rio · Vidigal", "Dois trechos juntos em 40 s · sensores âncora"; nota "Estimativa do motor de causa, com teto de 85% sem confirmação." ou "Confirmada: síndico com foto"). Depois, **Evidências**: as 4 evidências da ocorrência com a fonte à direita, e "N relatos de moradores na área · Estou sem luz" (N ao vivo; 11 no fim do cenário).
  - direita: **Ação recomendada** (borda esquerda de 4 px `#B45309`, fundo `#FFFBF2`): o texto de `acao_recomendada` em 14px 600 e, abaixo em 13px, "Ordem para árvore: desobstrução da rede, poda de afastamento, poda de limpeza. Remoção só com avaliação técnica (árvore morta, inclinada ou caída)." Depois **Abrangência e gravidade** (Início, Prédios "9 · 18 pontos", Equip. médico "2 moradores" em `#9A1C12`, Autonomia "190 min (bomba, elevador, portão)"). Depois **Linha do tempo** (hora em mono 13px azul; verde para volta e confirmação; vermelho para escalonamento), ordenada por hora: queda medida, `POST` recebido, pedido à Comlurb, aceite, despacho, escalonamento, energia voltou, causa confirmada.
- Rodapé em mono 13px `#5A6472`: "PATCH /ocorrencias/{id} → status · causa_confirmada · confirmado_por".
- Ao clicar numa ocorrência anterior, o detalhe mostra só cabeçalho, causa, abrangência, "aceita em N min" e "Ocorrência anterior de hoje, simulada, para dar contexto à fila."

**c) Coluna da direita.**
- **Ocorrências no mapa (P1)**: Leaflet **sem interação** (sem arrasto, zoom ou teclado), 230 px de altura, raio 6, com os mesmos tiles locais da tela 1 e a atribuição "© OpenStreetMap". Enquadre os 7 trechos (`pad .12`) e aplique a mesma trava de zoom da seção 3.2. Um `circleMarker` por trecho (raio 5, borda `--ink`): cinza `#9AA5B1` sem ocorrência, âmbar e raio 7 nos trechos com ocorrência aberta, ciano no trafo-lrj-06 (em atendimento). Sobre a ocorrência aberta, uma "mancha de calor" com 3 círculos âmbar concêntricos (330, 220 e 120 m; opacidade .16, .22 e .30) no ponto médio de 07 e 08; ela some quando a energia volta. Legenda: aberta, em atendimento, sem ocorrência. Crie o mapa só quando a aba estiver visível e chame `invalidateSize` ao abrir a aba.
- **Trechos com queda recorrente (P2, selo "P2")**: tabela de 3 colunas (trecho em mono, "N quedas", causa dominante em negrito e a sugestão em `#5A6472`):
  - lrj-07 · 5 quedas · árvore · "poda de afastamento preventiva";
  - lrj-08 · 4 quedas · árvore · "poda de afastamento preventiva";
  - lrj-06 · 3 quedas · desconhecida · "inspeção do trecho";
  - lrj-03 · 2 quedas · desgaste · "revisão de conexões".
  Nota: "Últimos 90 dias, com as causas confirmadas. Insumo para a manutenção preventiva. Histórico simulado." Isto não é o mapa de risco (que é visão): é só a contagem das quedas já registradas.
- **Saúde dos sensores (P2, selo "P2")**: "63/63" em 28px 700 verde e "online · último heartbeat há 10 s"; lista de 2 colunas: "Em bateria agora" (nenhum, ou 18 durante a queda), "Bateria média" 92%, "Bateria mais baixa" "lrj-019 · 31% (trocar)", "Sinal fraco" "4 sensores". Nota "Sensores simulados."

### 5.3 Estados e transições (resumo)

| Estado | Fila | Detalhe | KPIs |
|---|---|---|---|
| Antes da queda | 1 ativa (4452) + 1 fechada | "Aguardando ocorrências" | 2 · 15 min · 0 · 67 · 63/63 |
| `POST` recebido | 4471 no topo, Crítica, Aberta, "reenvio em 30:00" | SLA correndo | 3 · 15 min · 9 · 217 · 18 em bateria |
| 90 s sem aceite (30 min simulados) | 4471 Aberta, "reenviada · escala em 3:30:00" | faixa em atenção, etapa 2 ativa, botão "Avançar até o prazo (demo)" | iguais |
| "Avançar até o prazo (demo)" (4 h simulados) | 4471 Escalada | alerta vermelho + "Escalada" | iguais |
| "Aceitar" ou "Despachar" | 4471 Em atendimento, "aceita em MM:SS" | faixa verde | tempo médio recalculado |
| "Religar trecho" | nota "energia voltou às HH:MM" | linha do tempo ganha a volta; mancha some | prédios sem energia = 0 |
| "Fechar com causa real" | 4471 vai para "Fechadas hoje" | "Fechada com causa real" | — |

---

## 6. Tela 4 — "Estou sem luz" (`#mob`)

Esta é a página pública de verdade (link web, sem app e sem cadastro). Na demo, ela aparece dentro de um frame de celular, ao lado de um texto explicativo. **No build, faça a página real com rota própria (ex.: `/semluz`)**, mobile-first, com 360 px de largura útil, e faça o frame só na tela de apresentação.

### 6.1 Moldura de apresentação

- Celular de 360 × 740 px (330 × 680 abaixo de 600 px), raio 44, fundo `#05070B`, padding 12, sombra em camadas (`0 0 0 2px #2A3649, 0 0 0 9px #0B0F17, 0 0 0 10px #2A3649` + sombra longa).
- A tela interna tem raio 34: a barra de status "14:06" / "4G ▮▮▮" e uma barra de URL "semluz.[nome].app/laranjeiras".
- Ao lado (máximo de 420 px): o título "Página “Estou sem luz”", o texto "Link web, sem app e sem cadastro. O morador recebe pelo grupo do prédio e toca uma vez." e os chips de estado (só na demo): "Inicial", "Localizando", "GPS negado", "Enviado", "Já relatado" e "Sem internet".
- Depois vem a lista numerada que explica cada estado e a nota "Não existe botão “voltou”: a volta vem do sensor âncora, do fim dos relatos ou da concessionária."

### 6.2 Estados (padding 22 px; gap 14; textos literais)

**Cartão de área** (topo de vários estados; 13px, raio 12):
- Normal: "Laranjeiras" / "Nenhuma queda registrada agora pelos sensores."
- Queda (borda âmbar e fundo âmbar 10%; título âmbar): "Queda em Laranjeiras desde HH:MM" / "18 pontos sem energia · N vizinhos já avisaram"
- Volta: título ciano "A energia voltou às HH:MM" / "Queda de MM:SS registrada pelos sensores."

1. **Inicial**:
   - O cartão de área, o título "Faltou luz aí?" (Space Grotesk 26px 700) e o subtítulo "Um toque avisa o bairro e ajuda a provar a queda. Sem cadastro, sem app."
   - **Botão redondo** de 220 px: fundo âmbar, texto "Estou<br>sem luz" (Space Grotesk 700 28px, `--ink`), glow âmbar e 2 anéis âmbar pulsando (escala 1 → 1,45, opacidade .8 → 0, 2,4 s, defasados em 1,2 s). Hover com escala 1,03; ao pressionar, .97.
   - Embaixo, em 11–12px: "Usamos a localização do aparelho só para marcar a área sem energia. Não pedimos nome nem telefone." + o link "Como usamos seus dados (LGPD)".
2. **Localizando**:
   - O título "Enviando seu aviso" e uma lista de progresso de 3 itens com círculo de 26 px: "Localizando pelo GPS do aparelho", "Enviando o relato" e "Cruzando com os sensores".
   - Cada item vai de espera (cinza) para em andamento (spinner âmbar) e depois feito (círculo ciano com ✓).
   - Embaixo, o botão secundário "Prefiro digitar o endereço".
   - Usa `navigator.geolocation.getCurrentPosition` (timeout de 8 s). **Nunca usa IP.**
3. **GPS negado** (ou timeout):
   - O título "Onde você está?", o texto "Sem GPS, o endereço basta: rua e número." e o campo "Endereço" (16px, borda `--line`, raio 10, `autocomplete=street-address`).
   - Sugestões de rua de Laranjeiras embaixo do campo.
   - A nota "Nunca usamos o endereço de internet (IP) para localizar você." e o botão âmbar de largura total "Enviar aviso".
4. **Enviado**:
   - O título "✓ Aviso recebido" (círculo ciano) e a linha "Você e mais N vizinhos avisaram nesta área." (ou "Você é o primeiro aviso nesta área.").
   - **Mini mapa** de 120 px de altura, sem interação: um recorte estático dos mesmos tiles escuros (z17) em volta da área afetada, com o polígono âmbar, os pontos e "você" por cima (SVG com projeção Web Mercator, ou um Leaflet sem controles nem arrasto). Ele **não encolhe** (flex: none).
   - Os cartões de resposta:
     - "Causa": "**Árvore na rede** · provável, 85%", que vira "confirmada no local" ou "confirmada pela concessionária";
     - "Concessionária": "**Avisada às HH:MM** · <protocolo>";
     - "Previsão de volta": "**Ainda não informada**". Nunca invente previsão.
     - Sem ocorrência ainda: "O que sabemos" / "**Estamos verificando a área** com os sensores do bairro." Após a volta: "Situação" / "**Energia voltou às HH:MM** · queda de MM:SS".
   - **Pergunta opcional** (só com ocorrência aberta e energia fora):
     - O título "Você vê a causa? (opcional)" e os chips "Árvore na fiação", "Poste caído" e "Não sei" (o selecionado fica âmbar).
     - Com árvore ou poste escolhidos: o botão "Anexar foto" (vira "✓ Foto anexada" + miniatura de 90 × 60) e o botão "Enviar".
     - Depois de enviar: "Obrigado" + "Sua foto foi enviada ao síndico e ao agente e confirma a causa." (com foto) ou "Registramos sua resposta. Sem foto, ela conta como pista, não como confirmação."
     - **Só uma resposta com foto confirma a causa** (`confirmado_por=foto_morador`, com auditoria: 300 m e 1 h, peso 0,5; ver `05b` §9).
   - O bloco "O que acontece agora":
     1. "O agente junta seu aviso aos sensores do bairro."
     2. "A concessionária recebe a ocorrência com as evidências."
     3. "A queda fica registrada. Guarde este link como prova para ressarcimento."
   - No rodapé: "Não precisa avisar quando a luz voltar: os sensores registram."
5. **Já relatado** (1 relato por `dispositivo_id` por ocorrência; cookie): o cartão de área, "✓ Você já avisou", "Seu aviso das HH:MM já conta para esta queda. Vale um por aparelho." e o cartão "Situação": "Em análise pelo agente", "Light e Comlurb acionadas" ou "Energia voltou".
6. **Sem internet** (erro de rede no POST):
   - O cartão de área e o título "Sem internet agora", com um círculo `--red` e "!".
   - O texto "Seu aviso ficou salvo neste aparelho e vai ser enviado sozinho quando a conexão voltar.", o botão âmbar "Tentar de novo" e o rodapé "Não precisa tocar de novo no botão: o aviso já conta a partir de agora."
   - Implemente uma fila local: guarde o relato e reenvie no evento `online`.

---

### 6.4 Página do notebook-sensor (P1 na ordem do front; primeiro corte)

Fica em `/sensor` (CLAUDE.md, seção 3), não é uma aba do front e não aparece no protótipo. Ela roda no notebook do palco e faz o papel de um sensor âncora real.

- Tela cheia, fundo `--ink`, centralizada. No topo, "Notebook-sensor · trafo-lrj-07" em Space Grotesk 28px e, abaixo, "Sensor de demonstração: tire o carregador para simular a queda" em 15px `--soft`.
- Um estado grande no centro (Space Grotesk 72px 700): "Com energia" em ciano, ou "Sem energia" em âmbar com o mesmo pulso dos âncoras do mapa.
- Abaixo, em mono 13px: "bateria NN% · carregando sim/não · último envio HH:MM:SS <tipo> → <status HTTP>".
- Lógica: `navigator.getBattery()`. No evento `chargingchange`, `charging = false` manda `POST /eventos` com `tipo: last_gasp`, e `charging = true` manda `energia_voltou`. Mande um `heartbeat` a cada 10 s com `tensao_v: 127`. O `trecho_id` é `trafo-lrj-07` e o `canal` é "notebook" (CLAUDE.md, 5.1). As coordenadas são as do âncora do trafo-lrj-07.
- Sem suporte a `getBattery()` (Safari, Firefox): mostre "Este navegador não expõe a bateria. Use o Chrome." e dois botões, "Simular queda" e "Simular volta", que mandam os mesmos eventos.

---

## 7. Roteiro do cenário da demo (modo mock e ensaio)

O relógio começa em 14:05:00. Antes da queda, ele anda 1 s por segundo; depois da queda, 20 s por segundo (simulado). Todos os tempos abaixo são reais, contados a partir do clique em "Derrubar trafo-lrj-07".

| t (real) | Evento |
|---|---|
| 0 | Blecaute, tremor, banner e ondas. Os 18 pontos de trafo-lrj-07 e trafo-lrj-08 apagam, um a cada 150 ms (`last_gasp`). |
| 3,0 s | "incidente aberto". O polígono e o chamado 1746 aparecem, o mapa centraliza na área e o cronômetro começa. O agente inicia o passo 1. |
| 3,0 + 1,4 s × n | Os passos 1 a 6 do agente, um a cada 1,4 s. Cada passo atualiza o relatório ("Por quê" incluído) e o painel de incidente. |
| 3,0 s (junto) | O celular simulado abre no canto inferior esquerdo com a mensagem ao síndico. Clique "Sim, estamos sem luz" para mostrar a confirmação, ou deixe correr. |
| 3,0 s + 15 s | Sem resposta do síndico (5 min simulados): o fluxo segue com sensores e relatos; o painel de incidente e o log dizem isso. |
| 3,6 s + 0,9 s × i | 11 relatos de moradores aparecem dentro da área. |
| fim do passo 6 | `POST /ocorrencias → 201`. Os badges "1" aparecem, a linha nova entra na concessionária e "Religar trecho" é habilitado. |
| fim do passo 6 + 90 s | Se ninguém clicou "Aceitar" na tela 3, o agente reenvia a demanda e avisa o síndico (ao vivo). Narre: "sem resposta em 2 h, mais 2 h por ser crise, escala para ANEEL e Procon". Para mostrar a escalada, aperte "Avançar até o prazo (demo)": a ocorrência vira "escalada" e a reclamação fica pronta (não é enviada). No pitch, mostre um dos dois caminhos: aceitar antes, ou deixar escalar. |
| "Religar trecho" | Os pontos voltam, um a cada 80 ms (`energia_voltou`). O relatório fecha com a duração. O celular mostra "energia voltou". |

O cenário é determinístico (seed fixa). Os dados reais do cenário são o vento máximo de 60,4 km/h no Vidigal (Alerta Rio, 29/07/2026) e a ausência de chuva (0,0 mm). Tudo o mais é simulado: os trechos, os 18 pontos, o chamado 1746 a 300 m (confira no arquivo real antes da demo), o protocolo e o histórico de confirmações. **Não cite o INMET** enquanto ele estiver fora do ar. A chuva vem da estação Laranjeiras do Alerta Rio (código 31).

---

## 8. Mapeamento aos contratos (v1 + v1.1 da metodologia, seção 9)

| Elemento de tela | Campo / mensagem |
|---|---|
| Pontos, status e âncoras | `POST /eventos`: `ponto_id`, `trecho_id`, `tipo` (heartbeat, last_gasp, energia_voltou), `lat`, `lon`, `tensao_v`, `timestamp` |
| Relatos no mapa e "você" | `POST /relatos`: `relato_id`, `dispositivo_id`, `origem_local` (gps, endereco), `lat`, `lon`, `timestamp` |
| ID, início e título | `ocorrencia_id`, `inicio`, `tipo_falha` (v1.1: + `indeterminada`) |
| Status (chip e pílula) | `status`: aberta, em_atendimento, resolvida, preventivo, **escalada** (v1.1) |
| Faixa de números | `abrangencia.predios_afetados`, `abrangencia.pontos_afetados`, `gravidade.moradores_com_equipamento_medico`, `autonomia_restante_min`, `gravidade.cargas_essenciais_em_bateria`, `gravidade.nivel` |
| Polígono | `abrangencia.poligono` |
| Nome da causa e categoria | `causa_provavel.categoria` (8 categorias) |
| Anel e "Provável · 85%" | `causa_provavel.confianca` = `confianca_reportada` (com teto τ = 0,85). Com `null` (regra dura): esconda o anel e mostre "Decidido pela regra <R>" |
| "Por quê" (3 linhas) | `motivos[]` = {sinal, medida, fonte, fator}. Mostre medida e fonte; o fator não aparece na tela |
| Barras de causas | `motor.probabilidades` + `hipoteses_alternativas`. O topo mostra a confiança reportada e o resto soma em "Outras" se ficar abaixo de 1% |
| Abaixo de 50% | `decisao = investigar`. A causa vira "Causa em investigação", com as 2 mais prováveis lado a lado e sem Comlurb |
| Raciocínio (6 passos) | Mensagens de tempo real do agente (lacuna, seção 9), uma por ferramenta: `consultar_manutencao_programada`, `consultar_trecho`, `buscar_vento`, `buscar_chuva`, `buscar_chamados_1746`, `calcular_probabilidades`, `enviar_ocorrencia`, `enviar_pedido_comlurb` |
| Ação recomendada | `acao_recomendada` (texto do agente, seguindo a regra de árvores da seção 4.7) |
| Acionamentos | `acionamentos[]` e a resposta `201 {protocolo, recebido_em}` |
| Selo de confirmação, caixa e timeline | `causa_confirmada`, `confirmado_por` (sindico, foto_sindico, foto_morador, concessionaria), `evidencia_url`, `confirmado_em` (v1.1), via `PATCH /ocorrencias/{id}` |
| Centro de operações: fila, detalhe e KPIs | `GET /ocorrencias` (todas do dia); prioridade calculada no front a partir de `gravidade.moradores_com_equipamento_medico`, `abrangencia.predios_afetados` e `autonomia_restante_min` |
| Aceitar, Despachar, Fechar | `PATCH /ocorrencias/{id}`: `status` em_atendimento ou resolvida, `causa_confirmada`, `confirmado_por=concessionaria`, `confirmado_em`. A equipe despachada é só estado de tela (simulado) |
| Mensagem ao síndico | `notificar_condominio` (canal WhatsApp, 1 por prédio; simulado no front) com o link de `POST /relatos`; a resposta entra como confirmação de peso alto (ver lacuna 7 da seção 9) |
| SLA e escalonamento | a partir do `recebido_em` do 201: aos 30 min sem aceite, reenvio por `enviar_ocorrencia` e aviso por `notificar_condominio`; aos 2 h (+ até 2 h em crise: >20% dos trechos fora ou alerta de temporal do Alerta Rio), `status=escalada` (v1.1) e `preparar_escalonamento` (orgao aneel e procon, motivo sem_resposta) |
| Trechos com queda recorrente (P2) | contagem das ocorrências com `causa_confirmada` por `trecho_id` nos últimos 90 dias (no MVP, fixa no mock) |
| Saúde dos sensores (P2) | último `heartbeat` e `bateria_sensor_pct` de cada ponto em `POST /eventos` |
| "Ver metodologia" | URL fixa da metodologia |

---

## 9. Lacunas de contrato que o front precisa (fechar até as 11h)

1. **Fim da queda**: o campo `fim` (ou `duracao_min`) na ocorrência quando chega `energia_voltou`. Sem ele, a duração e o "Energia voltou" do relatório e do celular saem do evento do sensor.
2. **Mensagens do tempo real** (WebSocket): `ponto_atualizado`, `incidente_aberto`, `agente_passo` {passo, ferramenta, titulo, resultado, fonte, conclusao}, `ocorrencia_enviada`, `relato_recebido`, `causa_confirmada` e `energia_voltou`.
3. **Estado inicial** para o mapa abrir com tudo (`GET /estado`). Ele também é o plano B se o WebSocket cair.
4. **Resposta do `POST /relatos`** ao morador: causa e nível de confirmação, protocolo, hora do aviso, número de vizinhos e área (polígono).
5. **Endereço → coordenada** quando `origem_local = endereco`: quem converte (sugestão: o back, com lista fixa de ruas de Laranjeiras).
6. **Resposta do síndico à mensagem**: onde registrar o "sim/não" do prédio (sugestão: `POST /relatos` com `origem_local=sindico`, `predio_id` e `resposta`, ou um evento `confirmacao_sindico`), com peso alto no motor de causa. No front da demo ela é só estado local.
7. Os itens 1, 3, 4 e 5 são as lacunas da seção 5.6 do CLAUDE.md, e o item 2 detalha a do formato das mensagens de tempo real. O papel do LLM (o motor calcula, o LLM orquestra) já está no CLAUDE.md, seção 7.

---

## 10. Critérios de aceite

### Gerais
- [ ] Nenhum texto abaixo de 13 px; contraste ≥ 4,5:1 em todo texto de leitura.
- [ ] Âmbar aparece só em: sem energia, probabilidade da causa, botão primário, passo em andamento e badge de novidade.
- [ ] Layout funciona em 1440, 1000, 800 e 390 px, sem rolagem lateral da página.
- [ ] Tudo o que é simulado está rotulado ("simulação", "Histórico simulado", "Cenário simulado").
- [ ] Nenhuma menção ao INMET. Vento = Alerta Rio, Vidigal, 60,4 km/h. Chuva = 0,0 mm, estação Laranjeiras.
- [ ] Nenhuma tela diz "remoção de árvore" como ação. A Comlurb aparece com "desobstrução e poda".
- [ ] Os nomes de ferramenta no raciocínio são os do prompt do agente.
- [ ] `prefers-reduced-motion` desliga as animações.
- [ ] (Superado pela regra oficial: vale o deploy público com tiles OSM online; offline só como reserva do palco.) Funciona offline em modo demo: tiles locais em `/front/public/tiles`, dados do cenário em cache. Com o Wi-Fi desligado, o mapa real aparece igual.

### Mapa
- [ ] Ao abrir: mapa real escuro de Laranjeiras, com ruas legíveis; 63 pontos ciano e 7 losangos de âncora nas ruas da tabela; a estação Alerta Rio marcada; atribuição OSM visível; KPI "pontos sem energia" = 0.
- [ ] Projetado (1920 × 1080 e 1280 × 720), a mancha âmbar e o cronômetro são legíveis do fundo da sala.
- [ ] Durante a queda o pulso dos âncoras e as ondas não "engasgam" (marcadores não são recriados).
- [ ] O clique em "Derrubar trafo-lrj-07" mostra blecaute, tremor, banner e ondas em até 300 ms; o blecaute **não repete** ao voltar para a aba.
- [ ] 3 s depois: o polígono âmbar com o rótulo, o cronômetro contando e o KPI "pontos sem energia" = 18.
- [ ] Os relatos aparecem como pontos brancos; o contador "avisos de moradores" sobe. O chamado 1746 (verde, "simulado") aparece quando o incidente abre.
- [ ] Não há camada nem chip de risco. Os 3 chips ligam e desligam as camadas sem recarregar o mapa.
- [ ] Em 1920 × 1080 e 1280 × 720 o mapa não mostra área sem tiles e centraliza na área afetada quando o incidente abre.
- [ ] Quando o incidente abre, o celular simulado "SIMULAÇÃO · WhatsApp ao síndico" aparece sem cobrir o painel de incidente; "Sim, estamos sem luz" muda o painel para "✓ Síndico confirmou…", gera o evento e a linha verde no registro; sem clique, 15 s depois aparece "Síndico sem resposta em 5 min" e nada trava.
- [ ] "Ver mensagem" reabre o celular; o link da mensagem leva a "Estou sem luz".
- [ ] "Reiniciar" com outra aba aberta não deixa o mapa ampliado demais ao voltar para o mapa.

### Relatório
- [ ] "85%" inteiro dentro do anel, sem corte, em todas as larguras; o rótulo fica fora, abaixo do anel.
- [ ] As barras mostram Árvore 85%, Poste caído 2% e Outras 1%; não aparece a posterior crua nem fórmula.
- [ ] Os passos do agente acendem em sequência (em andamento âmbar, feito ciano com ✓).
- [ ] "Confirmar: árvore na rede" muda o selo para verde, o anel para ✓ e o placar para 24/30, adiciona o evento verde na linha do tempo e envia o PATCH.
- [ ] "Não foi isso" → escolher "Poste caído" muda o título para "Queda por poste caído" e mostra a nota de erro do agente.

### Concessionária (centro de operações)
- [ ] O rótulo "SIMULAÇÃO · API MOCKADA" e a faixa de obra estão sempre visíveis.
- [ ] A ocorrência do vendaval entra no topo da fila como "Crítica", com o flash, até 300 ms depois do `POST`.
- [ ] A fila ordena por equipamento médico, prédios e autonomia, e as fechadas ficam em "Fechadas hoje".
- [ ] O cronômetro sai de 30:00 e zera em 90 s reais; aí o agente reenvia e avisa o síndico (eventos no log e na linha do tempo), sem escalar, e o cronômetro passa a 3:30:00.
- [ ] "Avançar até o prazo (demo)" leva a 4 h: o status vira "Escalada", o alerta "Sem resposta em 4 h (2 h + 2 h de crise)" aparece e o relatório mostra "reclamação pronta".
- [ ] Abaixo do anel aparece "(teto sem confirmação)".
- [ ] "Aceitar" para o cronômetro e muda o tempo médio de resposta; "Despachar equipe" registra a equipe na linha do tempo.
- [ ] "Fechar com causa real" muda o selo do relatório para "✓✓ Confirmada pela concessionária".
- [ ] A ação recomendada fala em desobstrução e poda, nunca em remoção.
- [ ] Os KPIs batem com o cenário: 3 ocorrências, 9 prédios sem energia durante a queda, 217 cons·h com a conta visível.
- [ ] Sem rolagem lateral em 1920, 1440, 1280 e 390 px.
- [ ] (P2) Trechos com queda recorrente e saúde dos sensores aparecem com o selo "P2" e "simulado".

### Estou sem luz
- [ ] Um toque → GPS → enviado em até 3 s com GPS liberado.
- [ ] GPS negado leva ao campo de endereço; o IP nunca é usado.
- [ ] O segundo toque no mesmo aparelho mostra "Você já avisou".
- [ ] Sem rede: o estado "Sem internet agora" e o reenvio automático quando a conexão volta.
- [ ] A pergunta de causa só confirma com foto.
