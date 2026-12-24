"""Session 3 check. It only reads, and prints no project IDs, addresses or tokens."""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

project, region, bucket = (os.environ[k] for k in ("PROJECT_ID", "REGION", "BUCKET"))
run_sa, app_sa = os.environ["RUN_SA"], os.environ["APP_SA"]


def gcloud(*args):
    """The command's output, or None if it failed. A failure must never count as a pass."""
    r = subprocess.run(["gcloud", *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def as_json(*args):
    out = gcloud(*args, "--format=json")
    return json.loads(out) if out else None


def roles(policy, email):
    if policy is None:
        return None
    member = f"serviceAccount:{email}"
    return sorted(b["role"] for b in policy.get("bindings", []) if member in b.get("members", []))


def call(url, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, {}
    except (OSError, ValueError):
        return 0, {}


service = as_json("run", "services", "describe", "partfinder", f"--project={project}", f"--region={region}") or {}
url = service.get("status", {}).get("url", "")
identity = service.get("spec", {}).get("template", {}).get("spec", {}).get("serviceAccountName")
on_project = roles(as_json("projects", "get-iam-policy", project), run_sa)
on_bucket = roles(as_json("storage", "buckets", "get-iam-policy", f"gs://{bucket}"), run_sa)
keys = [as_json("iam", "service-accounts", "keys", "list", f"--iam-account={sa}", f"--project={project}", "--managed-by=user")
        for sa in (run_sa, app_sa)]
accounts = [gcloud("iam", "service-accounts", "describe", sa, f"--project={project}") for sa in (run_sa, app_sa)]
token = gcloud("auth", "print-identity-token", f"--impersonate-service-account={app_sa}", f"--audiences={url}", "--include-email") if url else None
stranger, _ = call(f"{url}/PW-100") if url else (0, {})
status, body = call(f"{url}/PW-100", token) if token else (0, {})

checks = [
    ("Part Finder runs as its own identity", identity == run_sa, "Run step 5 again"),
    ("That identity has no project-wide roles", None not in accounts and on_project == [], "Give it access to the bucket only, as in step 6"),
    ("It can only read the stock bucket", on_bucket == ["roles/storage.objectViewer"], "Run step 6 again"),
    ("Strangers are refused", stranger in (401, 403), "Run step 8 again, then wait two minutes"),
    ("The technician app gets its answer", status == 200 and body.get("in_stock") is True and body.get("served_by") == "partfinder-v4",
     "Run steps 6 and 8 again, then wait two minutes"),
    ("No key files exist", None not in keys and not any(keys), "Delete the key you made; nothing here needs one"),
]
for name, good, hint in checks:
    print(f"PASS  {name}" if good else f"TODO  {name}\n      {hint}")
done = sum(bool(good) for _, good, _ in checks)
print(f"\n{done} of {len(checks)} ready")
sys.exit(done != len(checks))
