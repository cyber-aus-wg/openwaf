"""Synthetic origin: one RECEIPT line per request that reaches it."""
import ssl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Origin(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        print("RECEIPT " + self.headers.get("X-Request-Id", "-"), flush=True)
        body = b'{"accepted":true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain("/tls/origin.crt", "/tls/origin.key")
server = ThreadingHTTPServer(("0.0.0.0", 8443), Origin)
server.socket = context.wrap_socket(server.socket, server_side=True)
server.serve_forever()
