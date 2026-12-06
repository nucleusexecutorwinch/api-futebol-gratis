#!/usr/bin/env python3
"""API de futebol grátis em JSON, só com a biblioteca padrão do Python."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ARQUIVO = Path(__file__).resolve().parent / "dados" / "serie-a-2026.json"
HOST = "127.0.0.1"
PORTA = 8765


def carregar():
    with ARQUIVO.open(encoding="utf-8") as arquivo:
        return json.load(arquivo)


DADOS = carregar()


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, formato, *args):
        return

    def enviar(self, payload, status=200):
        corpo = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        caminho = self.path.split("?", 1)[0].rstrip("/") or "/"
        base = {
            "competicao": DADOS["competicao"],
            "temporada": DADOS["temporada"],
            "rodada": DADOS["rodada"],
            "fonte": DADOS["fonte"],
            "fonte_url": DADOS["fonte_url"],
            "coletado_em": DADOS["coletado_em"],
        }
        if caminho == "/":
            self.enviar(
                {
                    **base,
                    "nome": "API de futebol grátis",
                    "endpoints": ["/tabela", "/artilharia", "/jogos"],
                }
            )
            return
        if caminho == "/tabela":
            self.enviar({**base, "tabela": DADOS["tabela"]})
            return
        if caminho == "/artilharia":
            self.enviar({**base, "artilharia": DADOS["artilharia"]})
            return
        if caminho == "/jogos":
            self.enviar({**base, "jogos": DADOS["jogos"]})
            return
        self.enviar({"erro": "endpoint não encontrado", "endpoints": ["/tabela", "/artilharia", "/jogos"]}, 404)


def main():
    servidor = ThreadingHTTPServer((HOST, PORTA), Manipulador)
    print(f"API de futebol grátis em http://{HOST}:{PORTA}")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nservidor encerrado")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
