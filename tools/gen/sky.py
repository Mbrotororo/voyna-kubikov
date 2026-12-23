"""Небо карт: рассеяние света в воздухе и объёмные облака считает видеокарта (tools/gen/sky.html), сюда приходят готовые картинки.
python -I tools/gen/sky.py   и открыть в браузере http://localhost:8797/?map=desert&size=1024   -> art/sky/<карта>_<сторона>.png"""
import base64, http.server, os, sys
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(os.path.dirname(os.path.dirname(here)), "art", "sky")
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.split("?")[0] != "/": self.send_error(404); return
        b = open(os.path.join(here, "sky.html"), "rb").read(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        n = os.path.basename(self.path); b = self.rfile.read(int(self.headers["Content-Length"]))
        if n.replace("_", "").isalnum(): open(os.path.join(out, n + ".png"), "wb").write(base64.b64decode(b.split(b",", 1)[1]))
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
http.server.ThreadingHTTPServer(("127.0.0.1", 8797), H).serve_forever()
