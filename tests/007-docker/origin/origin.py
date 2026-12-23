"""Synthetic origin for 007 tests. Stands in for a real application; it is not one.

Serves HTTPS on 8443 and prints one `RECEIPT {json}` line per request that arrives,
so that the origin's own log, not the gateway, says what it received.
"""
import hashlib
import json
import os
import socket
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


class DualStackServer(ThreadingHTTPServer):
    """Listens on IPv6 and, with V6ONLY off, IPv4 as well, so both address families reach the origin."""
    address_family = socket.AF_INET6

    def server_bind(self):
        self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        super().server_bind()


if __name__ == "__main__":
    server = DualStackServer(("::", 8443), Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain("/tls/origin.crt", "/tls/origin.key")
    server.socket = context.wrap_socket(server.socket, server_side=True)
    server.serve_forever()
