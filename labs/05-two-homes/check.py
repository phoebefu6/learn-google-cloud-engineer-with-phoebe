"""Session 5 check. It only reads, and prints no project IDs or addresses.
Run it as it is while the cluster exists, and with the word "gone" after you delete it."""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

project, region, bucket = (os.environ[k] for k in ("PROJECT_ID", "REGION", "BUCKET"))
app_sa = os.environ["APP_SA"]
pod_member = f"/{project}.svc.id.goog/subject/ns/default/sa/partfinder"


def run(*args):
    """The command's output, or None if it failed. A failure must never count as a pass."""
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=90)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def parse(text):
    try:
        return json.loads(text) if text else None
    except ValueError:
        return None


def gcloud(*args):
    return run("gcloud", *args, f"--project={project}")


url = gcloud("run", "services", "describe", "partfinder", f"--region={region}", "--format=value(status.url)")
token = gcloud("auth", "print-identity-token", f"--impersonate-service-account={app_sa}", f"--audiences={url}", "--include-email") if url else None
cloud_run = {}
if token:
    try:
        ask = urllib.request.Request(f"{url}/PW-100", headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(ask, timeout=60) as r:
            cloud_run = json.load(r)
    except (OSError, ValueError):
        pass
clusters = parse(gcloud("container", "clusters", "list", "--format=json"))
policy = parse(gcloud("storage", "buckets", "get-iam-policy", f"gs://{bucket}", "--format=json"))
pod_roles = None if policy is None else [b["role"] for b in policy.get("bindings", []) for m in b["members"] if m.endswith(pod_member)]
run_works = cloud_run.get("in_stock") is True and cloud_run.get("served_by") == "partfinder-v4"

if sys.argv[1:] == ["gone"]:
    checks = [
        ("No cluster is left", clusters == [], "Run the delete box in step 7 again"),
        ("The pods' permission is gone too", pod_roles == [], "Run the last box in step 7 again"),
        ("The Cloud Run copy still works", run_works, "Go back to session 4, step 9, first box"),
    ]
else:
    mine = [c for c in clusters or [] if c.get("name") == "pellworth-gke"]
    deploy = parse(run("kubectl", "get", "deployment", "partfinder", "-o", "json")) or {}
    pod = deploy.get("spec", {}).get("template", {}).get("spec", {})
    image = (pod.get("containers") or [{}])[0].get("image", "")
    v4 = parse(gcloud("run", "revisions", "describe", "partfinder-v4", f"--region={region}", "--format=json"))
    v4_text = json.dumps(v4 or {})
    pods_say = parse(run("bash", os.path.expanduser("~/pellworth/askgke.sh"), "PW-100")) or {}
    checks = [
        ("Your cluster is running, and Google manages its machines",
         bool(mine) and mine[0].get("status") == "RUNNING" and mine[0].get("autopilot", {}).get("enabled") is True, "Run step 2 again"),
        ("Two copies are ready", deploy.get("status", {}).get("readyReplicas") == 2, "Wait a minute, then run this again"),
        ("Both homes run the same container", "@sha256:" in image and image.split("@")[1] in v4_text, "Run step 3 again"),
        ("The pods may only read the stock bucket", pod_roles == ["roles/storage.objectViewer"], "Run the second box in step 5 again"),
        ("The Kubernetes copy answers", pods_say.get("in_stock") is True and pods_say.get("served_by") == "kubernetes", "Run step 5 again, then wait two minutes"),
        ("The Cloud Run copy still answers", run_works, "Go back to session 4, step 9, first box"),
    ]
for name, good, hint in checks:
    print(f"PASS  {name}" if good else f"TODO  {name}\n      {hint}")
done = sum(bool(good) for _, good, _ in checks)
print(f"\n{done} of {len(checks)} ready")
sys.exit(done != len(checks))
