"""Part Finder: is this part in stock? Python standard library only."""
import json
import os
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STOCK = {"PW-100": 42, "PW-200": 7, "PW-300": 0, "PW-400": 15}
REVISION = os.environ.get("K_REVISION", "local")  # Cloud Run fills this in


def find(part):
    return {"part": part, "in_stock": STOCK[part] > 0}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        part = self.path.strip("/").upper()
        try:
            if not part:
                status, body = 200, {"service": "Part Finder"}
            elif part not in STOCK:
                status, body = 404, {"error": "unknown part"}
            else:
                status, body = 200, find(part)
        except Exception:
            traceback.print_exc()  # goes to Cloud Logging
            status, body = 500, {"error": "something broke"}
        body["served_by"] = REVISION
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # the default of 5 drops visitors when many arrive at once


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    Server(("0.0.0.0", port), Handler).serve_forever()
