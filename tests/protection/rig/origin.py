"""Synthetic origin. Stands in for Goat and IIS; it is neither.

One RECEIPT line per request that arrives. Items change state Alive -> Eaten.
"""
import hashlib
import json
import os
import ssl
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

NAME = os.environ["ORIGIN_NAME"]
ROLES = {"Bearer synthetic-admin": "admin", "Bearer synthetic-user": "user"}
STATE = {"state": "Alive", "revision": 1, "invocations": 0}


class Origin(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version, sys_version = "SyntheticOrigin", ""

    def log_message(self, *args):
        pass

    def receipt(self, body):
        print("RECEIPT " + json.dumps({"id": self.headers.get("X-Request-Id"), "test": self.headers.get("X-Case-Id"),
              "method": self.command, "path": self.path, "headers": dict(self.headers),
              "bytes": len(body), "origin": NAME}), flush=True)

    def reply(self, status, payload, headers=(), kind="application/json"):
        body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def handle_any(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self.receipt(body)
        path = self.path.split("?")[0]
        role = ROLES.get(self.headers.get("Authorization"))
        if path == "/goat":
            if self.command == "POST":
                STATE.update(state="Eaten", revision=STATE["revision"] + 1,
                             invocations=STATE["invocations"] + 1)
            self.reply(200, STATE)
        elif path == "/reset":
            STATE.update(state="Alive", revision=STATE["revision"] + 1)
            self.reply(200, STATE)
        elif path == "/admin":
            self.reply(401 if not role else 200 if role == "admin" else 403, {"role": role})
        elif path == "/login":
            user = json.loads(body)["user"]
            self.reply(200, {"user": user}, [("Set-Cookie", f"session={user}; Path=/; Secure; HttpOnly")])
        elif path == "/me":
            self.reply(200, {"cookie": self.headers.get("Cookie")}, [("Cache-Control", "private, no-store")])
        elif path == "/redirect":
            self.reply(302, {}, [("Location", f"https://{NAME}.example.test:8443/goat")])
        elif path == "/compressed":
            import gzip
            self.reply(200, gzip.compress(b"synthetic " * 200), [("Content-Encoding", "gzip")], "text/plain")
        elif path == "/upload":
            self.reply(200, {"sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body)})
        elif path == "/interrupt":
            STATE["invocations"] += 1          # the write happens, the response is lost
            self.close_connection = True
        elif path == "/slow":
            time.sleep(5)
            self.reply(200, {})
        else:
            self.reply(200, {"origin": NAME, "length": len(body)})

    do_GET = do_POST = do_PUT = do_DELETE = handle_any


server = ThreadingHTTPServer(("0.0.0.0", 8443), Origin)
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain("/tls/origin.crt", "/tls/origin.key")
server.socket = context.wrap_socket(server.socket, server_side=True)
server.serve_forever()
