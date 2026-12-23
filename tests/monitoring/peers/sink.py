"""Synthetic notification recipient."""
from http.server import BaseHTTPRequestHandler, HTTPServer


class Sink(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        with open("/sink/alerts.jsonl", "a") as out:
            out.write(body.decode().replace("\n", " ") + "\n")
        self.send_response(200)
        self.end_headers()


HTTPServer(("0.0.0.0", 8080), Sink).serve_forever()
