/* Trilha do caso: como o caso pode evoluir depois do pedido de ressarcimento.
 *
 * SIMULAÇÃO rotulada. Detecção, agente, relatório e dossiê são reais no deploy;
 * o que vem depois do envio (respostas da distribuidora, ouvidoria, ANEEL, Procon)
 * não tem integração e é encenado aqui, em três cenários. Os prazos de 10, 15 e
 * 20 dias vêm do resumo do IDEC da REN ANEEL 1.000/2021 (dataset/jurisprudencia.md);
 * os demais dias são do cenário. Nada aqui prevê resultado nem é orientação jurídica.
 *
 * Uso: Trilha.montar(elemento, {protocolo, predios}) depois de cada render da tela;
 * Trilha.reiniciar() quando abre um incidente novo.
 */
(function () {
  const ATOR = {
    agente: ["🤖", "Agente", "var(--amber)"],
    sindico: ["👤", "Síndico", "var(--cyan)"],
    distrib: ["🏢", "Distribuidora (simulada)", "var(--soft)"],
    aneel: ["⚖", "ANEEL (simulada)", "var(--soft)"],
    procon: ["🛡", "Procon (simulado)", "var(--soft)"],
    advogado: ["👔", "Advogado parceiro (simulado)", "var(--soft)"],
    fim: ["✓", "Caso", "var(--green)"],
  };

  const inicio = (c) => [
    { ator: "agente", dia: 0, titulo: "Agente monta o pedido de ressarcimento",
      texto: `Junta o dossiê do prédio: queda e volta medidas pelos sensores, protocolo ${c.protocolo || "da ocorrência"}, causa provável com as fontes e os prejuízos declarados.`,
      doc: "Pedido de ressarcimento + dossiê do prédio" },
    { ator: "sindico", dia: 0, titulo: "Síndico revisa e aprova o envio",
      texto: "Nada sai sem o aceite do síndico." },
    { ator: "agente", dia: 0, titulo: "Pedido entregue à distribuidora",
      texto: "Protocolo do pedido registrado no dossiê, com hash e horário.",
      alerta: "Não conserte o equipamento antes da vistoria: isso pode derrubar o pedido (caso J12)." },
  ];

  const FLUXOS = {
    rapida: {
      rotulo: "Resposta rápida", sub: "a distribuidora vistoria, aprova e paga",
      caminho: ["Pedido", "Vistoria", "Aprovado", "Pago"],
      passos: (c) => [...inicio(c),
        { ator: "distrib", dia: 6, espera: "Prazo de vistoria: até 10 dias", marco: 1,
          titulo: "Distribuidora faz a vistoria", texto: "O agente avisou o síndico da data e guardou o laudo no dossiê." },
        { ator: "distrib", dia: 12, espera: "Prazo de resposta: até 15 dias", marco: 2,
          titulo: "Pedido aprovado", texto: "Resposta dentro do prazo. O agente registra a resposta na linha do tempo." },
        { ator: "agente", dia: 12, titulo: "Agente acompanha o pagamento",
          texto: "Conta o prazo de pagamento e avisa o síndico se ele vencer." },
        { ator: "distrib", dia: 30, espera: "Prazo de pagamento: até 20 dias", marco: 3,
          titulo: "Ressarcimento pago", texto: "O síndico confirma o crédito." },
        { ator: "fim", dia: 30, titulo: "Caso encerrado",
          texto: "O dossiê fica arquivado no registro independente e entra no histórico do trecho." },
      ],
    },
    demorada: {
      rotulo: "Resposta demorada", sub: "o prazo vence e o caso sobe para a ANEEL",
      caminho: ["Pedido", "Prazo vence", "Ouvidoria", "ANEEL", "Pago"],
      passos: (c) => [...inicio(c),
        { ator: "distrib", dia: 15, espera: "Prazo de resposta: até 15 dias", atraso: true, marco: 1,
          titulo: "Prazo vencido sem resposta", texto: "O agente registra o descumprimento do prazo no dossiê." },
        { ator: "agente", dia: 15, marco: 2, titulo: "Agente reitera o pedido e prepara a ouvidoria",
          texto: "Anexa a linha do tempo: pedido entregue, prazo e silêncio da distribuidora.",
          doc: "Reclamação na ouvidoria + linha do tempo" },
        { ator: "sindico", dia: 15, titulo: "Síndico aprova e envia à ouvidoria", texto: "Um toque para aprovar." },
        { ator: "distrib", dia: 25, espera: "Aguardando a ouvidoria", atraso: true,
          titulo: "Ouvidoria sem solução", texto: "Cenário: a ouvidoria não resolve." },
        { ator: "agente", dia: 25, marco: 3, titulo: "Agente prepara a reclamação na ANEEL",
          texto: "A linha do tempo vem dos sensores do bairro, não da distribuidora.",
          doc: "Reclamação à ANEEL + dossiê" },
        { ator: "sindico", dia: 25, titulo: "Síndico envia a reclamação à ANEEL", texto: "O agente prepara; quem envia é o síndico." },
        { ator: "aneel", dia: 35, espera: "Reclamação em análise",
          titulo: "Distribuidora responde e aprova o ressarcimento", texto: "Depois da reclamação na agência, o pedido é aprovado." },
        { ator: "distrib", dia: 55, espera: "Prazo de pagamento: até 20 dias", marco: 4,
          titulo: "Ressarcimento pago", texto: "O síndico confirma o crédito." },
        { ator: "fim", dia: 55, titulo: "Caso encerrado, com a demora registrada",
          texto: "O descumprimento do prazo fica no dossiê e no histórico do trecho." },
      ],
    },
    negativa: {
      rotulo: "Negativa", sub: "contestação, ANEEL e Procon; advogado se o síndico quiser",
      caminho: ["Pedido", "Negado", "Contestação", "ANEEL + Procon", "Advogado"],
      passos: (c) => [...inicio(c),
        { ator: "distrib", dia: 11, espera: "Prazo de resposta: até 15 dias", atraso: true, marco: 1,
          titulo: "Pedido negado: “força maior (temporal)”", texto: "A defesa mais comum da distribuidora." },
        { ator: "agente", dia: 11, marco: 2, titulo: "Agente contesta com as provas do dossiê",
          texto: `${c.predios || "Vários"} prédios caíram juntos (falha da rede, não do prédio); vento medido pelo Alerta Rio comparado ao “temporal”; poda pedida no 1746; e o caso J08 (TJRJ: vegetação na rede é fortuito interno).`,
          doc: "Contestação + provas" },
        { ator: "sindico", dia: 11, titulo: "Síndico aprova e envia à ouvidoria", texto: "Um toque para aprovar." },
        { ator: "distrib", dia: 21, espera: "Aguardando a ouvidoria", atraso: true,
          titulo: "Ouvidoria mantém a negativa", texto: "Cenário: a distribuidora não muda a resposta." },
        { ator: "agente", dia: 21, marco: 3, titulo: "Agente prepara as reclamações na ANEEL e no Procon",
          texto: "Mesma prova medida, com a negativa e a contestação anexadas.",
          doc: "Reclamação à ANEEL + reclamação ao Procon" },
        { ator: "sindico", dia: 21, titulo: "Síndico envia as duas reclamações", texto: "O agente prepara; quem envia é o síndico." },
        { ator: "procon", dia: 45, espera: "Reclamações em análise", atraso: true,
          titulo: "Sem acordo", texto: "Cenário: a via administrativa termina sem ressarcimento." },
        { ator: "sindico", dia: 45, decisao: true, titulo: "O síndico decide o próximo passo",
          texto: "Levar o dossiê a um advogado ou associação parceira, ou encerrar aqui. O produto não decide por ele." },
        { ator: "agente", dia: 45, marco: 4, titulo: "Agente entrega o dossiê completo ao advogado parceiro",
          texto: "Medições com hash, linha do tempo, pedidos, respostas e prejuízos. Os outros prédios da mesma queda podem entrar juntos (ação conjunta).",
          doc: "Dossiê completo do caso", entrega: true },
        { ator: "fim", dia: 45, titulo: "Caso nas mãos do advogado",
          texto: "O advogado decide o formato. O produto não dá parecer nem prevê resultado." },
      ],
    },
  };

  const T = { fluxo: null, i: 0, t: 0, rodando: false, encerrado: false, timer: null, ctx: {}, ultimo: 0, corte: null };
  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));
  function passos() {
    if (!T.fluxo) return [];
    const ps = FLUXOS[T.fluxo].passos(T.ctx);
    if (T.corte == null) return ps;
    return [...ps.slice(0, T.corte + 1), { ator: "fim", dia: ps[T.corte].dia, titulo: "Caso encerrado pelo síndico",
      texto: "O dossiê fica guardado no registro independente; o prazo para pedir ressarcimento é de até 5 anos (resumo do IDEC)." }];
  }
  const duracao = (p) => (p.espera ? 3200 : 1500);
  const log = (txt, cls) => { try { window.ev && window.ev("trilha · " + txt + " (simulação)", cls || ""); } catch (e) {} };

  function diaAtual() {
    const ps = passos(); if (!ps.length) return 0;
    if (T.i >= ps.length) return ps[ps.length - 1].dia;
    const p = ps[T.i], ant = T.i ? ps[T.i - 1].dia : 0;
    return p.espera ? Math.round(ant + (p.dia - ant) * T.t) : ant;
  }

  function css() {
    if (document.getElementById("trilha-css")) return;
    const s = document.createElement("style"); s.id = "trilha-css";
    s.textContent = `
.tr-fluxos{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:10px 0}
@media(max-width:800px){.tr-fluxos{grid-template-columns:1fr}}
.tr-f{text-align:left;padding:10px 12px;border-radius:12px;background:var(--ink2);border:1px solid var(--line);display:block;width:100%}
.tr-f.on{border-color:var(--amber);box-shadow:0 0 0 1px rgba(255,182,39,.4)}
.tr-f b{display:block;font-size:14px}.tr-f small{color:var(--soft);font-weight:500}
.tr-cam{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px;align-items:center}
.tr-cam span{font-size:11.5px;font-weight:600;padding:2px 7px;border-radius:999px;border:1px solid var(--line);color:var(--softd)}
.tr-cam span.ok{border-color:var(--green);color:var(--green)}.tr-cam span.at{border-color:var(--amber);color:var(--amber)}
.tr-cam i{color:var(--softd);font-style:normal;font-size:11px}
.tr-bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:6px 0 10px}
.tr-dia{font:700 15px "JetBrains Mono",monospace;color:var(--amber)}
.tr-lista{position:relative;margin-left:6px}
.tr-p{display:grid;grid-template-columns:34px 1fr;gap:10px;position:relative;padding-bottom:12px}
.tr-p.atual{animation:trEnt .45s cubic-bezier(.2,.7,.2,1)}
@keyframes trEnt{from{opacity:0;transform:translateY(8px)}}
.tr-p:not(:last-child):before{content:"";position:absolute;left:16px;top:34px;bottom:0;width:2px;background:var(--line)}
.tr-p.feito:not(:last-child):before{background:var(--green2)}
.tr-n{width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:16px;background:var(--card);border:2px solid var(--line)}
.tr-p.feito .tr-n{border-color:var(--green2)}
.tr-p.atual .tr-n{border-color:var(--amber);box-shadow:0 0 0 0 rgba(255,182,39,.6);animation:trPul 1.4s infinite}
@keyframes trPul{70%{box-shadow:0 0 0 10px rgba(255,182,39,0)}100%{box-shadow:0 0 0 0 rgba(255,182,39,0)}}
.tr-p.prox{opacity:.45}
.tr-q{font-size:12px;font-weight:600}
.tr-t{font-weight:700;font-size:14.5px;margin:1px 0}
.tr-x{font-size:13px;color:var(--soft)}
.tr-doc{display:inline-flex;gap:6px;align-items:center;margin-top:6px;font-size:12.5px;font-weight:600;padding:4px 9px;border-radius:8px;background:rgba(76,201,240,.1);color:var(--cyan);border:1px solid rgba(76,201,240,.35)}
.tr-doc.ent{background:rgba(91,214,138,.12);color:var(--green);border-color:var(--green)}
.tr-al{margin-top:6px;font-size:12.5px;color:var(--amber)}
.tr-esp{margin-top:6px;height:6px;border-radius:99px;background:var(--line);overflow:hidden}
.tr-esp b{display:block;height:100%;background:var(--amber);border-radius:99px;transition:width .2s linear}
.tr-esp.atr b{background:var(--red)}
.tr-dots:after{content:"";animation:trDots 1.2s steps(4) infinite}
@keyframes trDots{0%{content:""}25%{content:"."}50%{content:".."}75%{content:"..."}}
.tr-dec{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}`;
    document.head.appendChild(s);
  }

  function cartao(p, k, estado) {
    const a = ATOR[p.ator];
    const atual = estado === "atual";
    let corpo = `<div class="tr-x">${esc(p.texto)}</div>`;
    if (atual && p.espera) {
      corpo = `<div class="tr-x">${esc(p.espera)} · <span class="tr-dots">aguardando</span></div>
        <div class="tr-esp ${p.atraso && T.t > 0.85 ? "atr" : ""}"><b style="width:${Math.round(T.t * 100)}%"></b></div>`;
    } else if (atual && p.ator === "agente") {
      corpo = `<div class="tr-x"><span class="tr-dots">trabalhando</span></div>`;
    } else if (atual && p.decisao) {
      corpo += `<div class="tr-dec"><button class="pri" onclick="Trilha.decidir(true)">Encaminhar ao advogado parceiro</button><button onclick="Trilha.decidir(false)">Encerrar aqui</button></div>`;
    }
    const mostraDoc = p.doc && (estado === "feito" || (atual && p.ator !== "agente"));
    return `<div class="tr-p ${estado}">
      <div class="tr-n" aria-hidden="true">${estado === "feito" && p.ator !== "fim" ? "✓" : a[0]}</div>
      <div><div class="tr-q" style="color:${a[2]}">${a[1]} · dia ${p.dia}</div>
        <div class="tr-t">${esc(p.titulo)}</div>${corpo}
        ${mostraDoc ? `<div class="tr-doc ${p.entrega ? "ent" : ""}">📄 ${esc(p.doc)}${p.entrega ? " · entregue" : " · enviado (simulado)"}</div>` : ""}
        ${p.alerta && estado === "feito" ? `<div class="tr-al">⚠ ${esc(p.alerta)}</div>` : ""}
      </div></div>`;
  }

  function html() {
    const ps = passos();
    const fl = Object.entries(FLUXOS).map(([id, f]) => {
      const on = T.fluxo === id;
      const marcoAtual = on ? Math.max(0, ...ps.slice(0, T.i).map((p) => p.marco || 0)) : -1;
      const cam = f.caminho.map((c, k) => `<span class="${on && k <= marcoAtual ? "ok" : on && k === marcoAtual + 1 && !T.encerrado ? "at" : ""}">${esc(c)}</span>`).join("<i>→</i>");
      return `<button class="tr-f ${on ? "on" : ""}" onclick="Trilha.iniciar('${id}')" aria-pressed="${on}"><b>${esc(f.rotulo)}</b><small>${esc(f.sub)}</small><div class="tr-cam">${cam}</div></button>`;
    }).join("");
    let corpo = `<p class="s13 softd" style="margin:4px 0 0">Escolha um cenário para ver o agente acompanhando os prazos e preparando cada passo.</p>`;
    if (T.fluxo) {
      const vis = ps.slice(0, Math.min(ps.length, T.i + 2));
      const fim = T.i >= ps.length;
      corpo = `<div class="tr-bar"><span class="tr-dia">Dia ${diaAtual()}</span>
        <span class="s13 soft">${fim ? (T.encerrado ? "fim do cenário" : "") : T.rodando ? "simulação em andamento" : "pausado"}</span>
        <span style="flex:1"></span>
        ${fim ? "" : `<button onclick="Trilha.pausar()">${T.rodando ? "⏸ Pausar" : "▶ Continuar"}</button>`}
        <button onclick="Trilha.iniciar('${T.fluxo}')">↺ Recomeçar</button></div>
        <div class="tr-lista">${vis.map((p, k) => cartao(p, k, k < T.i ? "feito" : k === T.i ? "atual" : "prox")).join("")}</div>`;
    }
    return `<div class="ph">🧭 Como o seu caso pode evoluir <span class="chip amber" style="border-color:var(--amber)">VISÃO DO PRODUTO · SIMULAÇÃO</span></div>
      <p class="soft" style="font-size:14px;margin:0">Ao vivo, o agente vai da queda ao protocolo e monta o dossiê. Aqui, como ele conduz o caso depois do pedido, em três cenários: acompanha os prazos e prepara cada documento; quem aprova e envia é o síndico.</p>
      <div class="tr-fluxos">${fl}</div>${corpo}
      <p class="s13 softd" style="margin:8px 0 0">Simulação do produto completo: as respostas da distribuidora, ouvidoria, ANEEL e Procon são encenadas, e o envio real depende de integração com elas. Prazos de 10, 15 e 20 dias segundo resumo do IDEC da REN ANEEL 1.000/2021; os demais dias são do cenário. Não é orientação jurídica nem previsão de resultado.</p>`;
  }

  function desenhar() {
    const el = document.getElementById("trilha"); if (!el) return;
    el.innerHTML = html();
  }

  function atualizarEspera() {
    const el = document.getElementById("trilha"); if (!el) return;
    const b = el.querySelector(".tr-p.atual .tr-esp b"); if (b) b.style.width = Math.round(T.t * 100) + "%";
    const bar = el.querySelector(".tr-p.atual .tr-esp"); const p = passos()[T.i];
    if (bar && p) bar.classList.toggle("atr", !!p.atraso && T.t > 0.85);
    const d = el.querySelector(".tr-dia"); if (d) d.textContent = "Dia " + diaAtual();
  }

  function avancar() {
    const ps = passos(); const p = ps[T.i];
    log(`dia ${p.dia}: ${p.titulo}${p.doc ? " · " + p.doc : ""}`, p.atraso ? "red" : p.ator === "agente" ? "amber" : "");
    T.i++; T.t = 0;
    if (T.i >= ps.length) { T.rodando = false; T.encerrado = true; parar(); }
    desenhar();
  }

  function tick() {
    if (!T.rodando || !T.fluxo) return;
    const ps = passos(); const p = ps[T.i]; if (!p) return;
    if (p.decisao) { T.rodando = false; desenhar(); return; }
    const agora = performance.now(); const dt = agora - (T.ultimo || agora); T.ultimo = agora;
    T.t = Math.min(1, T.t + dt / duracao(p));
    if (T.t >= 1) avancar(); else if (p.espera) atualizarEspera();
  }

  function parar() { if (T.timer) { clearInterval(T.timer); T.timer = null; } }
  function ligar() { parar(); T.ultimo = performance.now(); T.timer = setInterval(tick, 100); }

  window.Trilha = {
    montar(el, ctx) { css(); T.ctx = ctx || {}; if (el) { el.id = "trilha"; desenhar(); } },
    iniciar(id) {
      T.fluxo = id; T.i = 0; T.t = 0; T.encerrado = false; T.rodando = true; T.corte = null;
      log(`cenário “${FLUXOS[id].rotulo}”`, "cyan"); desenhar(); ligar();
    },
    pausar() { if (!T.fluxo) return; T.rodando = !T.rodando; if (T.rodando) ligar(); else parar(); desenhar(); },
    decidir(encaminhar) {
      const ps = passos(); if (!ps[T.i] || !ps[T.i].decisao) return;
      if (encaminhar) { log("síndico decidiu encaminhar ao advogado parceiro", "cyan"); T.i++; T.t = 0; T.rodando = true; desenhar(); ligar(); }
      else { log("síndico decidiu encerrar o caso", ""); T.corte = T.i; T.i = passos().length; T.encerrado = true; T.rodando = false; parar(); desenhar(); }
    },
    reiniciar() { parar(); T.fluxo = null; T.corte = null; T.i = 0; T.t = 0; T.rodando = false; T.encerrado = false; desenhar(); },
  };
})();
