"""Shared helpers for session 6: run gcloud, and visit Part Finder as the technician app."""
import json
import os
import subprocess
import urllib.error
import urllib.request

PROJECT, REGION, BUCKET = (os.environ[k] for k in ("PROJECT_ID", "REGION", "BUCKET"))
RUN_SA, APP_SA = os.environ["RUN_SA"], os.environ["APP_SA"]
PARTS = ["PW-100", "PW-200", "PW-300", "PW-400"]
NOTES = os.path.expanduser("~/pellworth/faults.json")


def gcloud(*args):
    """The command's output, or None if it failed. A failure must never count as a pass."""
    r = subprocess.run(["gcloud", *args, f"--project={PROJECT}"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def as_json(*args):
    out = gcloud(*args, "--format=json")
    return json.loads(out) if out else None


def must(*args):
    out = gcloud(*args)
    if out is None:
        raise SystemExit("A Google Cloud command failed. Wait a minute, then run this again.")
    return out


def visit(rounds):
    """Ask for every part, several times. Returns how many answers were good, and how many were asked for."""
    url = must("run", "services", "describe", "partfinder", f"--region={REGION}", "--format=value(status.url)")
    token = must("auth", "print-identity-token", f"--impersonate-service-account={APP_SA}", f"--audiences={url}", "--include-email")
    good = 0
    for part in PARTS * rounds:
        try:
            ask = urllib.request.Request(f"{url}/{part}", headers={"Authorization": f"Bearer {token}"})
            with urllib.request.urlopen(ask, timeout=60) as r:
                good += "in_stock" in json.load(r)
        except (OSError, ValueError):
            pass
    return good, len(PARTS) * rounds
