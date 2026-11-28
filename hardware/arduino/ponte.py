"""Ponte serial -> API: le QUEDA/VOLTOU do Arduino e faz POST /eventos (contrato v1).

QUEDA  -> tipo "last_gasp"      (tensao_v 0)
VOLTOU -> tipo "energia_voltou" (tensao_v 127)
A cada 10 s manda um "heartbeat" com a tensao atual.

Uso: python ponte.py [--porta /dev/ttyUSB0] [--url http://localhost:8000/eventos]
"""
import argparse
import time
from datetime import datetime, timedelta, timezone

import requests
import serial

BRT = timezone(timedelta(hours=-3))
TENSAO_NOMINAL = 127


def agora():
    return datetime.now(BRT).isoformat(timespec="seconds")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--porta", default="/dev/ttyUSB0")
    p.add_argument("--baud", type=int, default=9600)
    p.add_argument("--url", default="http://localhost:8000/eventos")
    p.add_argument("--ponto", default="lrj-arduino-01")
    p.add_argument("--predio", default="cond-rua-das-laranjeiras-arduino")
    p.add_argument("--trecho", default="trafo-lrj-07")
    p.add_argument("--lat", type=float, default=-22.93845)
    p.add_argument("--lon", type=float, default=-43.19225)
    # O contrato v1 so aceita simulador | notebook | lora | 4g.
    p.add_argument("--canal", default="lora")
    p.add_argument("--heartbeat", type=int, default=10, help="segundos; 0 desliga")
    a = p.parse_args()

    tem_luz = True

    def enviar(tipo):
        evento = {
            "ponto_id": a.ponto,
            "predio_id": a.predio,
            "trecho_id": a.trecho,
            "tipo": tipo,
            "lat": a.lat,
            "lon": a.lon,
            "tensao_v": TENSAO_NOMINAL if tem_luz else 0,
            "bateria_sensor_pct": 100,
            "canal": a.canal,
            "timestamp": agora(),
        }
        try:
            r = requests.post(a.url, json=evento, timeout=5)
            print(tipo, "->", r.status_code)
        except requests.RequestException as e:
            print(tipo, "-> falhou:", e)

    while True:
        try:
            with serial.Serial(a.porta, a.baud, timeout=1) as s:
                print(f"Conectado em {a.porta}, enviando para {a.url}")
                ultimo_hb = 0.0
                while True:
                    linha = s.readline().decode(errors="ignore").strip()
                    if linha == "QUEDA":
                        tem_luz = False
                        enviar("last_gasp")
                    elif linha == "VOLTOU":
                        tem_luz = True
                        enviar("energia_voltou")
                    elif linha:
                        print("arduino:", linha)
                    if a.heartbeat and time.time() - ultimo_hb >= a.heartbeat:
                        ultimo_hb = time.time()
                        enviar("heartbeat")
        except serial.SerialException as e:
            print("Serial indisponivel:", e, "- tentando de novo em 3s")
            time.sleep(3)


if __name__ == "__main__":
    main()
