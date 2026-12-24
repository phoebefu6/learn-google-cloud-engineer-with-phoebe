"""Session 4 check. It only reads, and prints no project IDs, addresses or passwords.
Run it as it is while the database exists, and with the word "gone" after you delete it."""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

project, region = os.environ["PROJECT_ID"], os.environ["REGION"]
run_sa, app_sa = os.environ["RUN_SA"], os.environ["APP_SA"]


def gcloud(*args):
    """The command's output, or None if it failed. A failure must never count as a pass."""
    r = subprocess.run(["gcloud", *args, f"--project={project}"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def as_json(*args):
    out = gcloud(*args, "--format=json")
    return json.loads(out) if out else None


def call(url, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, {}
    except (OSError, ValueError):
        return 0, {}


service = as_json("run", "services", "describe", "partfinder", f"--region={region}") or {}
url = service.get("status", {}).get("url", "")
token = gcloud("auth", "print-identity-token", f"--impersonate-service-account={app_sa}", f"--audiences={url}", "--include-email") if url else None
status, body = call(f"{url}/PW-100", token) if token else (0, {})
stranger, _ = call(f"{url}/PW-100") if url else (0, {})
databases = as_json("sql", "instances", "list")

if sys.argv[1:] == ["gone"]:
    checks = [
        ("No database is left running or stopped", databases == [], "Run step 9 again"),
        ("Visitors are back on version 4, and it works", status == 200 and body.get("served_by") == "partfinder-v4", "Run the first box of step 9 again"),
        ("Strangers are still refused", stranger in (401, 403), "Go back to session 3, step 8"),
    ]
else:
    template = service.get("spec", {}).get("template", {})
    settings = {e["name"]: e for c in template.get("spec", {}).get("containers", []) for e in c.get("env", [])}
    password = settings.get("DB_PASSWORD", {})
    network = template.get("metadata", {}).get("annotations", {}).get("run.googleapis.com/network-interfaces", "")
    kinds = [ip.get("type") for d in databases or [] if d.get("name") == "pellworth-db" for ip in d.get("ipAddresses", [])]
    policy = as_json("secrets", "get-iam-policy", "partfinder-db-password") or {}
    readers = [m for b in policy.get("bindings", []) if b["role"] == "roles/secretmanager.secretAccessor" for m in b["members"]]
    rules = as_json("compute", "firewall-rules", "list", "--filter=name=block-postgres")
    checks = [
        ("The database has a private address and no public one", kinds == ["PRIVATE"], "Run step 3 again"),
        ("Part Finder is connected to your network", "pellworth-net" in network, "Run step 6 again"),
        ("The password comes from Secret Manager", "secretKeyRef" in password.get("valueFrom", {}), "Run step 6 again"),
        ("Only Part Finder may read the password", readers == [f"serviceAccount:{run_sa}"], "Run step 4 again"),
        ("Your firewall experiment is cleaned up", rules == [], "Run the repair box in step 7"),
        ("The app gets its answer from the database", status == 200 and body.get("source") == "database" and body.get("served_by") == "partfinder-v5",
         "Run step 8 again, then wait two minutes"),
    ]
for name, good, hint in checks:
    print(f"PASS  {name}" if good else f"TODO  {name}\n      {hint}")
done = sum(bool(good) for _, good, _ in checks)
print(f"\n{done} of {len(checks)} ready")
sys.exit(done != len(checks))
