"""Send 200 visitors to Part Finder and count who answered. Prints no addresses."""
import json
import sys
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

url = sys.argv[1].rstrip("/")
parts = ["PW-100", "PW-200", "PW-300", "PW-400"]


def visit(i):
    try:
        with urllib.request.urlopen(f"{url}/{parts[i % 4]}", timeout=30) as r:
            return json.load(r)["served_by"], "ok"
    except urllib.error.HTTPError as e:
        try:
            return json.load(e).get("served_by", "Cloud Run"), "failed"
        except ValueError:
            return "Cloud Run", "failed"
    except OSError:
        return "no answer", "failed"


with ThreadPoolExecutor(8) as pool:
    seen = Counter(pool.map(visit, range(200)))
for name in sorted({n for n, _ in seen}):
    print(f"{name:16} {seen[name, 'ok']:4} ok {seen[name, 'failed']:4} failed")
