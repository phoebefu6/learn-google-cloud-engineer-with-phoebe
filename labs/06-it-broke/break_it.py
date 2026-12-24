"""Plants one fault in your own Part Finder, in random order. Run it again after each fix."""
import datetime
import json
import os
import random
import tempfile
import time

from pw import BUCKET, NOTES, REGION, RUN_SA, must, visit


def permission():
    must("storage", "buckets", "remove-iam-policy-binding", f"gs://{BUCKET}",
         f"--member=serviceAccount:{RUN_SA}", "--role=roles/storage.objectViewer")


def data():
    with open(os.path.expanduser("~/pellworth/stock.json")) as f:
        text = f.read()
    count = random.choice(["42", "7", "15"])
    damaged = text.replace(f'"quantity": {count}', f'"quantity": "{count}"')
    with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
        f.write(damaged)
        f.flush()
        must("storage", "cp", f.name, f"gs://{BUCKET}/stock.json")


def setting():
    where = ("partfinder", f"--region={REGION}")
    must("run", "services", "update", *where, f"--update-env-vars=BUCKET={BUCKET}-old", "--no-traffic")
    new = must("run", "services", "describe", *where, "--format=value(status.latestCreatedRevisionName)")
    must("run", "services", "update-traffic", *where, f"--to-revisions=partfinder-v6=50,{new}=50")


FAULTS = {"permission": permission, "data": data, "setting": setting}
# How many of 8 visits must fail before the fault has clearly taken hold.
TAKES_HOLD = {"permission": 8, "data": 2, "setting": 1}


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def save():
    with open(NOTES, "w") as f:
        json.dump(notes, f)


if os.path.exists(NOTES):
    with open(NOTES) as f:
        notes = json.load(f)
else:
    notes = {"order": random.sample(list(FAULTS), 3), "planted": 0}

good, asked = visit(3)
if good < asked:
    if notes["planted"]:
        raise SystemExit(f"Not fixed yet: {asked - good} of {asked} visits still fail. Go back to the logs.")
    raise SystemExit("Part Finder is not healthy yet. Finish the steps above first.")
if notes["planted"] == 3:
    raise SystemExit("All three faults found and fixed. Go on to the check.")

print("Breaking something. This can take a few minutes.", flush=True)
name = notes["order"][notes["planted"]]
FAULTS[name]()
notes.update(planted=notes["planted"] + 1, since=now(), visits=8)
save()
for _ in range(60):
    good, asked = visit(2)
    if asked - good >= TAKES_HOLD[name]:
        break
    time.sleep(10)
else:
    print("The fault has not shown up yet. Wait five minutes before you look.")
notes["since"] = now()
good, notes["visits"] = visit(6)
save()
print(f"Fault {notes['planted']} of 3 is live. Pellworth reports: {notes['visits'] - good} of the last {notes['visits']} visits failed.")
