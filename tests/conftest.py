import functools
import http.server
import os
import threading
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = ["/", "/diagnostico/", "/privacidade/", "/termos/"]


class _Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):  # rota de teste para o formulário
        tamanho = int(self.headers.get("Content-Length", 0))
        self.rfile.read(tamanho)
        if self.path.startswith("/__teste/ok"):
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"ok")
        elif self.path.startswith("/__teste/erro"):
            self.send_response(500)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"erro")
        else:
            self.send_response(500)
            self.end_headers()


@pytest.fixture(scope="session")
def servidor():
    externo = os.environ.get("BASE_URL")
    if externo:
        yield externo.rstrip("/")
        return
    handler = functools.partial(_Silencioso, directory=str(RAIZ))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


@pytest.fixture(scope="session")
def navegador():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def pagina(navegador):
    ctx = navegador.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    pg.set_default_timeout(5000)
    yield pg
    ctx.close()
