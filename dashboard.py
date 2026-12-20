from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path={'/':'index.html','/latest.json':'runs/latest.json'}.get(self.path)
        if not path or not Path(path).is_file(): return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8' if path.endswith('html') else 'application/json')
        self.end_headers()
        self.wfile.write(Path(path).read_bytes())
HTTPServer(('127.0.0.1',8765),Handler).serve_forever()
