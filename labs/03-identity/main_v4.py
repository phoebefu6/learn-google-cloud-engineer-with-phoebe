"""Part Finder: is this part in stock? Reads a private file as its own identity, with no key."""
import json
import os
import traceback
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REVISION = os.environ.get("K_REVISION", "local")  # Cloud Run fills this in
TOKEN_URL = "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"
STOCK_URL = f"https://storage.googleapis.com/storage/v1/b/{os.environ.get('BUCKET', '')}/o/stock.json?alt=media"


def fetch(url, headers):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=10) as r:
        return json.load(r)


def load_stock():
    # Google hands the service a short-lived token for whichever identity it runs as.
    token = fetch(TOKEN_URL, {"Metadata-Flavor": "Google"})["access_token"]
    return fetch(STOCK_URL, {"Authorization": f"Bearer {token}"})


def answer(part):
    if not part:
        return 200, {"service": "Part Finder"}
    try:
        stock = load_stock()
    except urllib.error.HTTPError as e:
        print(f"stock file refused: {e.code}")  # goes to Cloud Logging
        return 500, {"error": f"cannot read the stock file ({e.code})"}
    if part not in stock:
        return 404, {"error": "unknown part"}
    item = stock[part]
    return 200, {"part": part, "in_stock": item["quantity"] > 0, "arrives_in_days": item.get("arrives_in_days")}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            status, body = answer(self.path.strip("/").upper())
        except Exception:
            traceback.print_exc()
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
