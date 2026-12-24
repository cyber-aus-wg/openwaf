"""Synthetic origin. Stands in for Goat and IIS; it is neither.

One RECEIPT line per request that arrives. Items change state Alive -> Eaten.
"""
import hashlib
import json
import os
import secrets
import socket
import ssl
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

NAME = os.environ["ORIGIN_NAME"]
ROLES = {"Bearer synthetic-admin": "admin", "Bearer synthetic-user": "user"}
REFUSED = {"Bearer synthetic-expired": "expired", "Bearer synthetic-revoked": "revoked"}
STATE = {"state": "Alive", "revision": 1, "invocations": 0}
SESSIONS, NOTES = {}, {}          # the browser application
LOG = threading.Lock()
PAGE = b"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Synthetic application</title>
<link rel="icon" href="data:,"><link rel="stylesheet" href="/app/app.css"></head>
<body><h1>Synthetic application</h1>
<form id="login" hidden><input id="user" name="user"><button>Sign in</button></form>
<section id="account" hidden><p id="who"></p>
<form id="add"><input id="note" name="note"><button>Add</button></form>
<ul id="notes"></ul><button id="logout">Sign out</button></section>
<script src="/app/app.js"></script></body></html>
"""
SCRIPT = b"""const $ = id => document.getElementById(id);
// The body is read, so a later reload cannot abort a response still in flight.
const send = (path, body) => fetch(path, {method: "POST", headers: {"Content-Type": "application/json"},
                                          body: JSON.stringify(body)}).then(r => r.arrayBuffer());
async function show() {
  const got = await fetch("/app/notes"), body = await got.json(), data = got.ok ? body : null;
  $("login").hidden = !!data; $("account").hidden = !data;
  if (!data) return;
  $("who").textContent = data.user;
  $("notes").replaceChildren(...data.notes.map(text => Object.assign(document.createElement("li"),
                                                                     {textContent: text})));
}
$("login").onsubmit = async e => { e.preventDefault(); await send("/app/session", {user: $("user").value}); show(); };
$("add").onsubmit = async e => { e.preventDefault(); await send("/app/notes", {text: $("note").value});
                                 $("note").value = ""; show(); };
$("logout").onclick = async () => { await send("/app/logout", {}); show(); };
show();
"""


class Origin(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True          # headers and body are separate writes
    server_version, sys_version = "SyntheticOrigin", ""

    def log_message(self, *args):
        pass

    def receipt(self, body):
        line = "RECEIPT " + json.dumps({"id": self.headers.get("X-Request-Id"),
               "test": self.headers.get("X-Case-Id"), "method": self.command, "path": self.path,
               "headers": dict(self.headers), "bytes": len(body), "origin": NAME}) + "\n"
        with LOG:                       # one whole line per receipt, also under concurrency
            sys.stdout.write(line)
            sys.stdout.flush()

    def reply(self, status, payload, headers=(), kind="application/json"):
        body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def session(self):
        cookie = dict(p.strip().partition("=")[::2] for p in (self.headers.get("Cookie") or "").split(";"))
        return cookie.get("app")

    def application(self, path, body):
        user = SESSIONS.get(self.session())
        cookie = "app={}; Path=/; Secure; HttpOnly; SameSite=Strict"
        if path == "/app":
            self.reply(200, PAGE, kind="text/html; charset=utf-8")
        elif path == "/app/app.js":
            self.reply(200, SCRIPT, kind="text/javascript")
        elif path == "/app/app.css":
            self.reply(200, b"h1 { color: rgb(0, 100, 0) }", kind="text/css")
        elif path == "/app/session":
            token, name = secrets.token_hex(16), json.loads(body)["user"]
            SESSIONS[token] = name
            self.reply(200, {"user": name}, [("Set-Cookie", cookie.format(token))])
        elif not user:
            self.reply(401, {"reason": "no session"})
        elif path == "/app/logout":
            del SESSIONS[self.session()]
            self.reply(200, {}, [("Set-Cookie", cookie.format("") + "; Max-Age=0")])
        else:
            if self.command == "POST":
                NOTES.setdefault(user, []).append(json.loads(body)["text"])
            self.reply(200, {"user": user, "notes": NOTES.get(user, [])})

    def handle_any(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self.receipt(body)
        path = self.path.split("?")[0]
        role = ROLES.get(self.headers.get("Authorization"))
        if path == "/app" or path.startswith("/app/"):
            self.application(path, body)
        elif path == "/goat":
            if self.command == "POST":
                STATE.update(state="Eaten", revision=STATE["revision"] + 1,
                             invocations=STATE["invocations"] + 1)
            self.reply(200, STATE)
        elif path == "/disclose":               # the test chooses one response header
            self.reply(200, {}, [(self.headers["X-Reply-Name"], self.headers["X-Reply-Value"])])
        elif path == "/reset":
            STATE.update(state="Alive", revision=STATE["revision"] + 1)
            self.reply(200, STATE)
        elif path == "/download":
            self.reply(200, bytes(range(256)) * 4096, [("Content-Disposition", 'attachment; filename="goat.bin"')],
                       "application/octet-stream")
        elif path == "/admin" and self.headers.get("Authorization") in REFUSED:
            self.reply(401, {"reason": REFUSED[self.headers["Authorization"]]})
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

    do_GET = do_POST = do_PUT = do_DELETE = do_OPTIONS = handle_any


ThreadingHTTPServer.request_queue_size = 128      # the default backlog of 5 drops bursts
if os.environ.get("ORIGIN_BIND") == "::":          # both families on one socket
    ThreadingHTTPServer.address_family = socket.AF_INET6
server = ThreadingHTTPServer((os.environ.get("ORIGIN_BIND", "0.0.0.0"), 8443), Origin)
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain("/tls/origin.crt", "/tls/origin.key")
server.socket = context.wrap_socket(server.socket, server_side=True)
server.serve_forever()
