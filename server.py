"""Servidor local do portal Ney Lopes (só biblioteca padrão do Python).

    python server.py 5560

Gera o site (tools/montar.py) ao ligar e serve publico/; /assets/ vem direto da pasta do projeto.
"""
import http.server, os, pathlib, subprocess, sys, time, urllib.parse

RAIZ = pathlib.Path(__file__).resolve().parent
PUB = RAIZ / 'publico'


class Site(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(PUB), **k)

    def log_message(self, fmt, *args):
        sys.stdout.write('%s %s\n' % (time.strftime('%H:%M:%S'), fmt % args))

    def end_headers(self):
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def translate_path(self, path):
        p = urllib.parse.unquote(urllib.parse.urlsplit(path).path)
        if p.startswith('/assets/') and '..' not in p:
            return str(RAIZ / p.lstrip('/'))
        return super().translate_path(path)

    def send_error(self, code, message=None, explain=None):
        if code == 404 and (PUB / '404.html').exists():
            corpo = (PUB / '404.html').read_bytes()
            self.send_response(404)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(corpo)))
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(corpo)
            return
        super().send_error(code, message, explain)


if __name__ == '__main__':
    porta = int(sys.argv[1]) if len(sys.argv) > 1 else 5560
    os.chdir(RAIZ)
    subprocess.run([sys.executable, str(RAIZ / 'tools' / 'montar.py')], check=True)
    print(f'Portal Ney Lopes em http://127.0.0.1:{porta}/', flush=True)
    http.server.ThreadingHTTPServer(('127.0.0.1', porta), Site).serve_forever()
