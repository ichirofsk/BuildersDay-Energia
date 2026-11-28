# Arduino: protótipo de demonstração do sensor

> **Ilustração para a banca, não o sensor do produto.** Este Arduino existe para mostrar, na mesa, o caminho real de um evento: a "luz" cai → o sensor avisa → o back registra → o agente monta a prova. O botão faz o papel da rede elétrica, e os LEDs fazem o papel do prédio e de um eletrodoméstico. **O sensor de produção é diferente:** ver [Do protótipo ao sensor real](#do-protótipo-ao-sensor-real).

## Demo

<p align="center"><a href="video-prototipo.mp4"><img src="demo.gif" width="240" alt="Demonstração do protótipo: o botão derruba a luz, o LED da rede apaga e o sistema registra a queda"></a></p>

<p align="center"><sub>Prévia em GIF, sem som. Vídeo completo com som (44 s): <a href="video-prototipo.mp4"><code>video-prototipo.mp4</code></a> · versão leve (3 MB): <a href="video-prototipo-leve.mp4"><code>video-prototipo-leve.mp4</code></a></sub></p>

**É só uma representação:** o Arduino na protoboard ilustra como o Breu registra uma queda e ajuda no ressarcimento. Não é o sensor do produto, não está ligado à rede elétrica e não mede energia de verdade.

O que é igual ao produto é o **contrato**: o Arduino manda, pela ponte, os mesmos eventos `POST /eventos` (`heartbeat`, `last_gasp`, `energia_voltou`) que o simulador e o sensor real mandariam. Trocar um pelo outro não muda o back nem o front.

## Peças

| Qtd | Peça | Para quê |
|---|---|---|
| 1 | Arduino Uno (ou clone com CH340) + cabo USB | Microcontrolador e porta serial para a ponte |
| 1 | Protoboard + jumpers | Montagem |
| 1 | Botão táctil (push button) | Simula a rede: cada clique derruba ou religa a "luz" |
| 1 | Resistor de 10 kΩ | Pull-down do botão (pino 2 → GND) |
| 2 | LEDs | Pino 7: **rede** (luz do prédio) · pino 8: **eletrodoméstico** |
| 2 | Resistores de ~220 Ω (valor típico) | Limitam a corrente dos LEDs |
| 1 | Buzzer | Apita na queda |

## Circuito

| Pino do Uno | Liga em | Observação |
|---|---|---|
| **D2** | Botão (um lado) e resistor de 10 kΩ até o **GND** | O outro lado do botão vai no **5V**. Solto, o pino lê LOW; apertado, HIGH |
| **D7** | Resistor de 220 Ω → LED "rede" (perna longa) → GND | Aceso = tem luz |
| **D8** | Resistor de 220 Ω → LED "eletrodoméstico" (perna longa) → GND | Apaga na primeira queda e não volta |
| **D9** | Buzzer (+) → GND | `tone()` de 1 kHz por 400 ms na queda |
| **5V / GND** | Trilhos da protoboard | |

```
                 +5V
                  │
               [botão]
                  │
   D2 ────────────┼──────────[10 kΩ]────── GND      (pull-down)

   D7 ──[220 Ω]──▶|── GND     LED rede            (aceso = tem luz)
   D8 ──[220 Ω]──▶|── GND     LED eletrodoméstico (apaga na 1ª queda)
   D9 ──────(buzzer)── GND    apita na queda

   USB ── notebook ── ponte.py ── POST /eventos ── back BREU
```

O sketch lê no boot o nível do botão solto, então também funciona se a ligação for com pull-up (botão para o GND). Por isso, **não segure o botão enquanto o Arduino liga**.

## Como funciona

O sketch está em [`sensor_queda/sensor_queda.ino`](sensor_queda/sensor_queda.ino).

| Ação | O que acontece no Arduino | Linha na serial | Evento que a ponte manda |
|---|---|---|---|
| Liga | Os dois LEDs acendem | `PRONTO` | — (a cada 10 s manda `heartbeat` com 127 V) |
| **Clique** com luz | LED da rede apaga e o buzzer apita | `QUEDA` | `last_gasp` (`tensao_v: 0`) |
| Primeira queda | LED do eletrodoméstico apaga para sempre ("queimou") | `QUEIMOU` | — (só aparece no terminal e no painel da demo) |
| **Clique** sem luz | LED da rede acende; o eletrodoméstico continua apagado | `VOLTOU` | `energia_voltou` (`tensao_v: 127`) |
| **Duplo clique** (dois cliques em menos de 0,4 s) | Reset da demo: os dois LEDs acendem e o eletrodoméstico deixa de estar "queimado" | `VOLTOU` (se estava em queda) e `RESET` | `energia_voltou`, se estava em queda |

Detalhes:
- **Debounce** de 30 ms em cada mudança do botão.
- O clique simples espera **0,4 s** antes de agir, para ver se vem um segundo clique. Por isso a queda aparece com esse pequeno atraso.
- A ponte manda os eventos com `ponto_id: lrj-arduino-01`, `trecho_id: trafo-lrj-07` e `canal: lora`. Sozinho, o Arduino é **um prédio só**, então o back classifica a queda como **falha local** (regra R3) e não chama o agente. Se ele cair durante o vendaval simulado, entra no mesmo incidente do trecho 07.

## Como gravar

Com `arduino-cli` (placa `arduino:avr:uno`):

```bash
arduino-cli compile --fqbn arduino:avr:uno hardware/arduino/sensor_queda
arduino-cli upload -p /dev/ttyUSB0 --fqbn arduino:avr:uno hardware/arduino/sensor_queda
```

Pela Arduino IDE: abra `sensor_queda/sensor_queda.ino`, escolha a placa **Arduino Uno** e a porta (`/dev/ttyUSB0` no Linux, `COMx` no Windows) e clique em **Upload**.

Feche a ponte (e o monitor serial da IDE) antes de gravar: só um programa pode usar a porta por vez.

## Como rodar a ponte

A [`ponte.py`](ponte.py) lê a serial e faz `POST /eventos` no back. Ela também serve um painel local da demo em http://localhost:8002/ ([`painel_demo.html`](painel_demo.html)), que mostra ao vivo cada linha da serial.

```bash
pip install pyserial requests
python hardware/arduino/ponte.py --porta /dev/ttyUSB0 \
  --url http://localhost:8000/eventos --lat -22.93905 --lon -43.19165
```

Opções: `--porta`, `--url`, `--ponto`, `--predio`, `--trecho`, `--lat`, `--lon`, `--canal`, `--heartbeat` (segundos; 0 desliga) e `--painel` (porta do painel; 0 desliga). Se a serial cair, a ponte tenta reconectar a cada 3 s.

## Do protótipo ao sensor real

| | Demonstração (este Arduino) | Sensor do produto (proposta) |
|---|---|---|
| Detecção da queda | Botão apertado à mão | Medição da tensão da rede com isolamento, por exemplo com ZMPT101B, optoacoplador ou PZEM-004T, instalada por eletricista |
| Microcontrolador | Arduino Uno no USB do notebook | ESP32 dentro de uma caixa própria, no quadro do condomínio |
| Energia durante a queda | Vem do USB | Bateria ou supercapacitor, para mandar o `last_gasp` depois que a luz cai |
| Comunicação | Serial → `ponte.py` no notebook | Wi-Fi do prédio quando o roteador está no nobreak; senão, 4G/NB-IoT com chip M2M (o adicional de R$20/mês do modelo de preço) |
| Identidade e segurança | Nenhuma | Token por dispositivo, revogável, e TLS |
| Eletrodoméstico | LED que "queima" | Não existe: o dano é informado pelo síndico no levantamento de danos, nunca medido pelo sensor |
| Botão | Simula a rede | Não existe |

O custo do sensor de produção é estimativa do time, a conferir com cotação: de R$100 a R$150 só com Wi-Fi e cerca de R$200 a R$300 com módulo celular, bateria e caixa (ver [`docs/04-arquitetura-e-contratos.md`](../../docs/04-arquitetura-e-contratos.md) §9 e [`docs/10-mercado-e-estrategia.md`](../../docs/10-mercado-e-estrategia.md)).
