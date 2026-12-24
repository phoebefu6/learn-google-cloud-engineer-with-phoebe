#!/usr/bin/env bash
# Session 2 check. It only reads, and prints no project IDs or addresses.
set -u
source "$HOME/pellworth/env.sh"
export REVISIONS="$(gcloud run revisions list --service=partfinder --project="$PROJECT_ID" --region="$REGION" --format='value(metadata.name)' 2>/dev/null)"
gcloud run services describe partfinder --project="$PROJECT_ID" --region="$REGION" --format=json 2>/dev/null | python3 -c '
import json, os, sys, urllib.error, urllib.request
try:
    s = json.load(sys.stdin)
except ValueError:
    s = {}
status = s.get("status", {})

def get(path):
    try:
        return urllib.request.urlopen(status["url"] + path, timeout=30).status
    except urllib.error.HTTPError as e:
        return e.code
    except (KeyError, OSError):
        return 0

live = {}
for t in status.get("traffic", []):
    if t.get("percent"):
        live[t.get("revisionName")] = live.get(t.get("revisionName"), 0) + t["percent"]
notes = s.get("spec", {}).get("template", {}).get("metadata", {}).get("annotations", {})
have = os.environ["REVISIONS"].split()
checks = [
    ("Part Finder is online and public", get("/") == 200, "Run step 3 again"),
    ("Versions 1, 2 and 3 are all kept", all("partfinder-v%d" % n in have for n in (1, 2, 3)), "One of steps 3, 4 or 7 did not deploy"),
    ("All visitors go to version 3", live == {"partfinder-v3": 100}, "Run step 8 again"),
    ("The out-of-stock part answers", get("/PW-300") == 200, "Version 3 needs the fix from step 7"),
    ("At most 2 copies can run", notes.get("autoscaling.knative.dev/maxScale") in ("1", "2"), "Add --max-instances=2 to your deploy"),
]
for name, good, hint in checks:
    print("PASS  " + name if good else "TODO  " + name + "\n      " + hint)
done = sum(good for _, good, _ in checks)
print("\n%d of %d ready" % (done, len(checks)))
sys.exit(done != len(checks))
'
