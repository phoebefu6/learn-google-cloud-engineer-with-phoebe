"""Part Finder: is this part in stock? Asks a Postgres database that has no public address."""
import json
import os
import ssl
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pg8000.native
from pg8000.exceptions import DatabaseError, InterfaceError

REVISION = os.environ.get("K_REVISION", "local")  # Cloud Run fills this in
# Encrypt the connection. The server is found by its private address, not by a certificate name.
TLS = ssl.create_default_context()
TLS.check_hostname = False
TLS.verify_mode = ssl.CERT_NONE


def look_up(part):
    db = pg8000.native.Connection(
        "partfinder", host=os.environ["DB_HOST"], port=int(os.environ.get("DB_PORT", "5432")), database="pellworth",
        password=os.environ["DB_PASSWORD"], ssl_context=TLS, timeout=5)
    try:
        return db.run("SELECT quantity, arrives_in_days FROM stock WHERE part = :part", part=part)
    finally:
        db.close()


def answer(part):
    if not part:
        return 200, {"service": "Part Finder"}
    try:
        rows = look_up(part)
    except (InterfaceError, OSError) as e:  # silence: nothing answered at that address
        print(f"network problem: {e}")  # goes to Cloud Logging
        return 500, {"error": "cannot reach the database"}
    except DatabaseError as e:  # an answer, and the answer was no
        print(f"database refused: {e}")
        return 500, {"error": "the database said no"}
    if not rows:
        return 404, {"error": "unknown part"}
    quantity, days = rows[0]
    return 200, {"part": part, "in_stock": quantity > 0, "arrives_in_days": days, "source": "database"}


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
