"""Session 6 check. It only reads, and prints no project IDs or addresses."""
import json
import os
import sys

from pw import BUCKET, NOTES, REGION, RUN_SA, as_json, visit

service = as_json("run", "services", "describe", "partfinder", f"--region={REGION}") or {}
policy = as_json("storage", "buckets", "get-iam-policy", f"gs://{BUCKET}")
alerts = as_json("monitoring", "policies", "list") or []
errors = as_json("logging", "read", 'resource.type="cloud_run_revision" AND resource.labels.service_name="partfinder" '
                 'AND severity>=ERROR AND jsonPayload.why:*', "--limit=1000") or []
planted = 0
if os.path.exists(NOTES):
    with open(NOTES) as f:
        planted = json.load(f)["planted"]

good, asked = visit(6)
roles = None if policy is None else [b["role"] for b in policy.get("bindings", []) if f"serviceAccount:{RUN_SA}" in b["members"]]
traffic = [t for t in service.get("status", {}).get("traffic", []) if t.get("percent")]
containers = service.get("spec", {}).get("template", {}).get("spec", {}).get("containers") or [{}]
settings = {e["name"]: e.get("value") for e in containers[0].get("env", [])}
watching = [a for a in alerts if a.get("enabled") and a.get("notificationChannels")
            and any('"partfinder"' in c.get("conditionMatchedLog", {}).get("filter", "") for c in a.get("conditions", []))]
reasons = " ".join(e["jsonPayload"]["why"] for e in errors)

checks = [
    (f"Every part answers, {good} of {asked} visits", good == asked, "Something is still broken. Run look.py again"),
    ("The service may read the stock file, and nothing more", roles == ["roles/storage.objectViewer"], "Use the fix for 'every part, every version'"),
    ("All visitors are on version 6", [t.get("revisionName") for t in traffic] == ["partfinder-v6"], "Use the fix for 'one version'"),
    ("The next release will start from the right settings", settings.get("BUCKET") == BUCKET and "DB_PASSWORD" not in settings, "Run the second box of the fix for 'one version'"),
    ("An alert emails you when an error is logged", bool(watching), "Run step 3 again"),
    ("The logs explain all three faults", planted == 3 and all(w in reasons for w in ("refused: 403", "refused: 404", "TypeError")), "Run break_it.py until it says all three are fixed"),
]
for name, ok, hint in checks:
    print(f"PASS  {name}" if ok else f"TODO  {name}\n      {hint}")
done = sum(bool(ok) for _, ok, _ in checks)
print(f"\n{done} of {len(checks)} ready")
sys.exit(done != len(checks))
