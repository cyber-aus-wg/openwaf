"""Synthetic origin for 007 tests. Stands in for a real application; it is not one.

Serves HTTPS on 8443 and prints one `RECEIPT {json}` line per request that arrives,
so that the origin's own log, not the gateway, says what it received.
"""
import hashlib
import json
import os
import ssl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

NAME = os.environ.get("ORIGIN_NAME", "origin")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def handle_request(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        receipt = {"origin": NAME, "method": self.command, "path": self.path,
                   "case": self.headers.get("X-Case-Id", ""),
                   "bodySha256": hashlib.sha256(body).hexdigest()}
        print("RECEIPT " + json.dumps(receipt), flush=True)
        reply = b"ok\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = handle_request

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8443), Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain("/tls/origin.crt", "/tls/origin.key")
    server.socket = context.wrap_socket(server.socket, server_side=True)
    server.serve_forever()
