"""Part Finder: is this part in stock? Writes one line of JSON to the logs for every answer."""
import json
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REVISION = os.environ.get("K_REVISION", "local")  # Cloud Run fills this in
TOKEN_URL = "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"
PROJECT = os.environ.get("PROJECT_ID", "")
STOCK_URL = f"https://storage.googleapis.com/storage/v1/b/{os.environ.get('BUCKET', '')}/o/stock.json?alt=media"


def fetch(url, headers):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=10) as r:
        return json.load(r)


def load_stock():
    # Google hands the service a short-lived token for whichever identity it runs as.
    token = fetch(TOKEN_URL, {"Metadata-Flavor": "Google"})["access_token"]
    return fetch(STOCK_URL, {"Authorization": f"Bearer {token}"})


def log(severity, message, trace, **fields):
    # One JSON object per line. Cloud Logging turns each field into something you can search.
    line = {"severity": severity, "message": message, **fields}
    if PROJECT and trace:
        line["logging.googleapis.com/trace"] = f"projects/{PROJECT}/traces/{trace}"
    print(json.dumps(line), flush=True)


def answer(part, trace):
    if not part:
        return 200, {"service": "Part Finder"}
    try:
        stock = load_stock()
        if part not in stock:
            log("WARNING", "unknown part", trace, part=part)
            return 404, {"error": "unknown part"}
        item = stock[part]
        body = {"part": part, "in_stock": item["quantity"] > 0, "arrives_in_days": item.get("arrives_in_days")}
    except urllib.error.HTTPError as e:
        log("ERROR", "failed", trace, part=part, why=f"stock file refused: {e.code}")
        return 500, {"error": "something broke"}  # visitors get no details, the logs do
    except Exception as e:
        log("ERROR", "failed", trace, part=part, why=f"{type(e).__name__}: {e}")
        return 500, {"error": "something broke"}
    log("INFO", "answered", trace, part=part)
    return 200, body


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        trace = self.headers.get("X-Cloud-Trace-Context", "").split("/")[0]
        status, body = answer(self.path.strip("/").upper(), trace)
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
