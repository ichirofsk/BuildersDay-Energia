// Sensor de queda de energia: botao (pino 2).
// Clique simples = interruptor: LED 7 (rede) apaga (QUEDA) / acende (VOLTOU).
// LED 8 = eletrodomestico: apaga na 1a queda e nao volta sozinho ("queimou").
// Duplo clique (< 400 ms) = reset da demo: os 2 LEDs acendem, aparelho deixa de
//   estar queimado e, se estava em queda, manda VOLTOU.
// Buzzer 9 apita na queda. O nivel do botao solto e lido no boot.
const int BOTAO = 2, REDE = 7, APARELHO = 8, BUZ = 9;
const unsigned long JANELA_DUPLO = 400;
bool solto;
bool estavaApertado = false;
bool temLuz = true;
bool queimou = false;
bool cliquePendente = false;
unsigned long tClique = 0;

void aplicarLeds() {
  digitalWrite(REDE, temLuz);
  digitalWrite(APARELHO, !queimou);
}

void cliqueSimples() {
  temLuz = !temLuz;
  Serial.println(temLuz ? "VOLTOU" : "QUEDA");
  if (!temLuz) {
    tone(BUZ, 1000, 400);
    if (!queimou) {
      queimou = true;
      Serial.println("QUEIMOU");
    }
  }
  aplicarLeds();
}

void duploClique() {
  if (!temLuz) Serial.println("VOLTOU");
  temLuz = true;
  queimou = false;
  Serial.println("RESET");
  aplicarLeds();
}

void setup() {
  pinMode(BOTAO, INPUT);
  pinMode(REDE, OUTPUT);
  pinMode(APARELHO, OUTPUT);
  pinMode(BUZ, OUTPUT);
  Serial.begin(9600);
  solto = digitalRead(BOTAO);
  aplicarLeds();
  Serial.println("PRONTO");
}

void loop() {
  bool apertado = digitalRead(BOTAO) != solto;
  if (apertado != estavaApertado) {
    delay(30);  // debounce
    if ((digitalRead(BOTAO) != solto) == apertado) {
      estavaApertado = apertado;
      if (apertado) {
        if (cliquePendente && millis() - tClique < JANELA_DUPLO) {
          cliquePendente = false;
          duploClique();
        } else {
          cliquePendente = true;
          tClique = millis();
        }
      }
    }
  }
  if (cliquePendente && millis() - tClique >= JANELA_DUPLO) {
    cliquePendente = false;
    cliqueSimples();
  }
}
