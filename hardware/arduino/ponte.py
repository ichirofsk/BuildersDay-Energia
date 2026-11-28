"""Ponte serial -> API: le QUEDA/VOLTOU do Arduino e faz POST /eventos (contrato v1).

QUEDA  -> tipo "last_gasp"      (tensao_v 0)
VOLTOU -> tipo "energia_voltou" (tensao_v 127)
A cada 10 s manda um "heartbeat" com a tensao atual.

Tambem serve o painel da demo em http://localhost:8002/ e repassa cada linha
da serial (PRONTO, QUEDA, VOLTOU, QUEIMOU, RESET) por SSE em /serial.

Uso: python ponte.py [--porta /dev/ttyUSB0] [--url http://localhost:8000/eventos]
"""
import argparse
import json
import queue
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime, timedelta, timezone

import requests
import serial

BRT = timezone(timedelta(hours=-3))
TENSAO_NOMINAL = 127


def agora():
    return datetime.now(BRT).isoformat(timespec="seconds")


PAINEL = Path(__file__).with_name("painel_demo.html")
_clientes: set[queue.Queue] = set()
_trava = threading.Lock()


def transmitir(tipo, **dados):
    msg = json.dumps({"tipo": tipo, "hora": agora(), **dados})
    with _trava:
        for q in list(_clientes):
            q.put(msg)


class Painel(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            corpo = PAINEL.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(corpo)
        elif self.path == "/serial":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            q = queue.Queue()
            with _trava:
                _clientes.add(q)
            try:
                self.wfile.write(b'data: {"tipo":"conectado"}\n\n')
                self.wfile.flush()
                while True:
                    try:
                        msg = q.get(timeout=15)
                        self.wfile.write(f"data: {msg}\n\n".encode())
                    except queue.Empty:
                        self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                with _trava:
                    _clientes.discard(q)
        else:
            self.send_error(404)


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
    p.add_argument("--painel", type=int, default=8002, help="porta do painel; 0 desliga")
    a = p.parse_args()

    if a.painel:
        srv = ThreadingHTTPServer(("127.0.0.1", a.painel), Painel)
        srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        print(f"Painel da demo em http://localhost:{a.painel}/")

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
            transmitir("api", evento=tipo, status=r.status_code)
        except requests.RequestException as e:
            print(tipo, "-> falhou:", e)
            transmitir("api", evento=tipo, status=0)

    while True:
        try:
            with serial.Serial(a.porta, a.baud, timeout=1) as s:
                print(f"Conectado em {a.porta}, enviando para {a.url}")
                ultimo_hb = 0.0
                while True:
                    linha = s.readline().decode(errors="ignore").strip()
                    if linha:
                        transmitir("serial", linha=linha)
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
