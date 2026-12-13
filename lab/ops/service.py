"""Small training target for local labs. Remove the drain marker to restore readiness."""
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class Status(BaseHTTPRequestHandler):
    def do_GET(self):
        ready = not self.server.marker.exists()
        routes = {
            "/": (200, "linux-ops\n"),
            "/live": (200, "alive\n"),
            "/ready": (200, "ready\n") if ready else (503, "draining\n"),
            "/metrics": (200, "# HELP lab_ready Whether this instance can accept work.\n"
                         "# TYPE lab_ready gauge\n"
                         f"lab_ready {int(ready)}\n"),
        }
        code, message = routes.get(self.path, (404, "unknown route\n"))
        body = message.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def make_server(address, marker):
    server = ThreadingHTTPServer(address, Status)
    server.marker = Path(marker)
    return server


if __name__ == "__main__":
    with make_server((os.getenv("BIND", "127.0.0.1"), 8080), "/tmp/drain") as httpd:
        httpd.serve_forever()
