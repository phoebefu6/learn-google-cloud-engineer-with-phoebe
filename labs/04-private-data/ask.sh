#!/usr/bin/env bash
# Ask Part Finder as the technician app: ask.sh ADDRESS PART
source "$HOME/pellworth/env.sh"
SERVICE=$(gcloud run services describe partfinder --project="$PROJECT_ID" --region="$REGION" --format='value(status.url)')
# The token names the service itself, even when we call a test address.
TOKEN=$(gcloud auth print-identity-token --impersonate-service-account="$APP_SA" \
  --audiences="$SERVICE" --include-email 2>/dev/null)
curl -s -H "Authorization: Bearer $TOKEN" "$1/$2"; echo
