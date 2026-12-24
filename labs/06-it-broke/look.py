"""Reads the logs since the last fault was planted, and counts failures by part and by version."""
import json
import time
from collections import Counter

from pw import NOTES, as_json

with open(NOTES) as f:
    notes = json.load(f)
query = ('resource.type="cloud_run_revision" AND resource.labels.service_name="partfinder" '
         f'AND jsonPayload.part:* AND timestamp>="{notes["since"]}"')
entries = []
for _ in range(12):  # logs can arrive a little after the visit
    entries = as_json("logging", "read", query, "--limit=1000") or []
    if len(entries) >= notes["visits"]:
        break
    print("waiting for the logs", flush=True)
    time.sleep(10)


def table(title, key):
    seen, failed = Counter(), Counter()
    for e in entries:
        seen[key(e)] += 1
        failed[key(e)] += e.get("severity") == "ERROR"
    print(f"\n{title}")
    for k in sorted(seen):
        print(f"  {k:<28}{failed[k]:>3} of {seen[k]} failed")


print(f"{len(entries)} visits in the logs")
table("By part", lambda e: e["jsonPayload"]["part"])
table("By version", lambda e: e["resource"]["labels"]["revision_name"])
print("\nWhat the app wrote")
for why, n in Counter(e["jsonPayload"]["why"] for e in entries if "why" in e["jsonPayload"]).most_common():
    print(f"  {n:>3} x {why}")
