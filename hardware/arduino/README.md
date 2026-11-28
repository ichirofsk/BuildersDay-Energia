# Arduino (protótipo físico do sensor)

Arduino Uno com botão no pino 2, LED da rede no 7, LED do eletrodoméstico no 8 e buzzer no 9.
- Clique simples: liga/desliga a rede (QUEDA / VOLTOU). Na 1ª queda o eletrodoméstico "queima" e não volta.
- Duplo clique (< 0,4 s): reset da demo, os dois LEDs voltam acesos.

`ponte.py` lê a serial e manda o contrato v1 para `POST /eventos` (canal `lora`, trecho `trafo-lrj-07`):
```bash
pip install pyserial requests
python hardware/arduino/ponte.py --porta /dev/ttyUSB0 --url http://localhost:8000/eventos --lat -22.93905 --lon -43.19165
```
Gravar: `arduino-cli compile --fqbn arduino:avr:uno hardware/arduino/sensor_queda && arduino-cli upload -p /dev/ttyUSB0 --fqbn arduino:avr:uno hardware/arduino/sensor_queda`
