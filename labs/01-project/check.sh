#!/usr/bin/env bash
# Session 1 check. Read-only: it changes nothing and prints no project, account or billing IDs,
# so its output is safe to paste anywhere.
set -u
source "$HOME/pellworth/env.sh"
CLOUD_RUN_SERVICE="services/152E-C115-5142"   # Cloud Run's billing service ID, from Google's spend cap docs
APIS="run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com billingbudgets.googleapis.com"
done_count=0
ok()   { echo "PASS  $1"; done_count=$((done_count + 1)); }
todo() { echo "TODO  $1"; echo "      $2"; }

state=$(gcloud projects describe "$PROJECT_ID" --format='value(lifecycleState)' 2>/dev/null)
number=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)' 2>/dev/null)
[ "$state" = "ACTIVE" ] && ok "Project exists and is active" || todo "Project not found" "Run step 2 again"

billing=$(gcloud billing projects describe "$PROJECT_ID" --format='value(billingEnabled)' 2>/dev/null)
[ "$billing" = "True" ] && ok "Billing is linked" || todo "Billing is not linked" "Run step 3 again"

enabled=$(gcloud services list --enabled --project="$PROJECT_ID" --format='value(config.name)' 2>/dev/null)
missing=""
for api in $APIS; do echo "$enabled" | grep -qx "$api" || missing="$missing $api"; done
[ -z "$missing" ] && ok "All four APIs are on" || todo "APIs still off:$missing" "Run step 4 again"

region=$(gcloud config get-value run/region 2>/dev/null)
[ "$region" = "$REGION" ] && ok "Default region is $REGION" || todo "Default region is not set" "Run step 4 again"

export PROJECT_ID CLOUD_RUN_SERVICE PROJECT_NUMBER="$number"
budgets=$(curl -s -H "Authorization: Bearer $(gcloud auth print-access-token 2>/dev/null)" \
  -H "x-goog-user-project: $PROJECT_ID" \
  "https://billingbudgets.googleapis.com/v1/billingAccounts/$BILLING_ACCOUNT/budgets?pageSize=100")
result=$(echo "$budgets" | python3 -c '
import json, os, sys
try:
    data = json.load(sys.stdin)
except ValueError:
    print("error error"); sys.exit()
if "error" in data:
    print("error error"); sys.exit()
mine = {"projects/" + os.environ["PROJECT_ID"], "projects/" + os.environ["PROJECT_NUMBER"]}
alert = cap = "no"
for b in data.get("budgets", []):
    f = b.get("budgetFilter", {})
    if len(f.get("projects", [])) != 1 or f["projects"][0] not in mine:
        continue
    state = b.get("spendCap", {}).get("outputState")
    if state:
        if f.get("services") == [os.environ["CLOUD_RUN_SERVICE"]]:
            cap = state
    elif f.get("creditTypesTreatment") == "EXCLUDE_ALL_CREDITS" and b.get("thresholdRules"):
        alert = "yes"
print(alert, cap)')
read -r alert cap <<< "$result"
if [ "$alert" = "error" ]; then
  todo "Could not read your budgets" "Wait two minutes after step 4, then run this again"
else
  [ "$alert" = "yes" ] && ok "Budget alert watches this project, before credits" \
    || todo "No budget alert for this project" "Run step 5 again"
  case "$cap" in
    CONFIGURED) ok "Cloud Run spend cap is armed" ;;
    ENFORCED)   ok "Cloud Run spend cap is armed, and is pausing Cloud Run right now" ;;
    no)         todo "No Cloud Run spend cap for this project" "Do step 6 again: one project, one service, Cloud Run" ;;
    *)          todo "Spend cap exists but is not armed" "Its state is $cap. Open it in Budgets and alerts" ;;
  esac
fi
echo
echo "$done_count of 6 ready"
[ "$done_count" -eq 6 ]
