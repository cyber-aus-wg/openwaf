"""Serve the isolated card host. Unknown paths return index.html so that Blazor routes them.

Usage: python3 serve.py <directory> <port>. Binds to 127.0.0.1 only. Test use only.
"""

import http.server
import os
import sys


class SinglePageHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=sys.argv[1], **kwargs)

    def send_head(self):
        path = self.translate_path(self.path)
        if not os.path.exists(path):
            self.path = "/index.html"
        return super().send_head()

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    SinglePageHandler.extensions_map[".wasm"] = "application/wasm"
    server = http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2])), SinglePageHandler)
    server.serve_forever()
