#!/usr/bin/env bash
# Ask the Kubernetes copy through a private tunnel: askgke.sh PART
kubectl port-forward deployment/partfinder 8081:8080 >/dev/null 2>&1 &
TUNNEL=$!
trap 'kill $TUNNEL 2>/dev/null' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do
  curl -s -m 20 "http://localhost:8081/$1" && break
  sleep 1
done
echo
