"""Stand-in service: fetches the origin, or tries an outbound connection on request."""
import socket
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Standin(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path.startswith("/egress/"):
                host, port = self.path.split("/")[2:4]
                socket.create_connection((host, int(port)), 4).close()
                body = b"connected"
            elif self.path == "/origin":
                body = urllib.request.urlopen("http://203.0.113.30:8443/", timeout=4).read()
            else:
                body = b"alive"
        except OSError:
            body = b"blocked"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


ThreadingHTTPServer(("0.0.0.0", 8443), Standin).serve_forever()
