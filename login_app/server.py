#!/usr/bin/env python3

import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

endereco = "0.0.0.0"
PORT = 8080

usuario = "admin"
senha = "senha123"

diretorio_base = os.path.dirname(os.path.abspath(__file__))

HTML_SUCCESS = """\
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <title>Acesso concedido</title>
  <style>
    body {{
      font-family: 'Segoe UI', sans-serif;
      background: #1a1a2e;
      display: flex; justify-content: center; align-items: center;
      min-height: 100vh; margin: 0;
    }}
    .box {{
      background: #16213e; padding: 40px; border-radius: 8px;
      border: 1px solid #1a804a; width: 360px; text-align: center;
      box-shadow: 0 0 20px rgba(0,0,0,0.5);
    }}
    h2 {{ color: #4caf50; margin-bottom: 16px; }}
    p  {{ color: #a8a8b3; margin-bottom: 24px; }}
    a  {{ color: #e94560; text-decoration: none; font-size: 0.9rem; }}
  </style>
</head>
<body>
<div class="box">
  <h2>LOGIN_SUCESSO</h2>
  <p>Bem-vindo, <strong>{user}</strong>! Acesso concedido.</p>
  <a href="/">Voltar ao login</a>
</div>
</body>
</html>
"""

HTML_FAIL = """\
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <title>Acesso negado</title>
  <style>
    body {{
      font-family: 'Segoe UI', sans-serif;
      background: #1a1a2e;
      display: flex; justify-content: center; align-items: center;
      min-height: 100vh; margin: 0;
    }}
    .box {{
      background: #16213e; padding: 40px; border-radius: 8px;
      border: 1px solid #e94560; width: 360px; text-align: center;
      box-shadow: 0 0 20px rgba(0,0,0,0.5);
    }}
    h2 {{ color: #e94560; margin-bottom: 16px; }}
    p  {{ color: #a8a8b3; margin-bottom: 24px; }}
    a  {{ color: #e94560; text-decoration: none; font-size: 0.9rem; }}
  </style>
</head>
<body>
<div class="box">
  <h2>LOGIN_FALHOU</h2>
  <p>Usuário ou senha inválidos.</p>
  <a href="/">Tentar novamente</a>
</div>
</body>
</html>
"""


class LoginHandler(BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        print(f"[{self.address_string()}] {fmt % args}")

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path in ("/", "/index.html"):
            html_path = os.path.join(diretorio_base, "index.html")
            try:
                with open(html_path, "r", encoding="utf-8") as f:
                    html = f.read()
            except FileNotFoundError:
                self._send(500, "text/plain", b"index.html nao encontrado")
                return

            if "erro=1" in parsed.query:
                msg = '<p class="msg error">Usuário ou senha inválidos.</p>'
            else:
                msg = ""
            html = html.replace("<!--MSG_PLACEHOLDER-->", msg)

            self._send(200, "text/html", html.encode())

        else:
            self._send(404, "text/plain", b"Not Found")


    def do_POST(self):
        if self.path != "/login":
            self._send(404, "text/plain", b"Not Found")
            return

        length = int(self.headers.get("Content-Length", 0))
        body   = self.rfile.read(length).decode(errors="replace")
        params = parse_qs(body)

        username = params.get("username", [""])[0]
        password = params.get("password", [""])[0]

        print(f"TENTATIVA user={username!r}  pass={password!r}", flush=True)

        if username == usuario and password == senha:
            page = HTML_SUCCESS.format(user=username).encode()
            self._send(200, "text/html", page)
            print(f"SUCESSO   user={username!r}  pass={password!r}", flush=True)
        else:
            self._send(200, "text/html", HTML_FAIL.encode())

    def _send(self, code, content_type, body: bytes):
        self.send_response(code)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print(f"Servidor rodando em http://localhost:{PORT}")
    print(f"Credenciais: {usuario} / {senha}")
    print(f"Ctrl+C para parar\n")
    server = HTTPServer((endereco, PORT), LoginHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
