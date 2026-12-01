#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -n "$(git status --porcelain)" ]]; then
  echo "Deployment checkout has local edits; resolve them before updating." >&2
  exit 1
fi
previous=$(git rev-parse HEAD)
git pull --ff-only origin main
docker compose --env-file .env.production -f docker-compose.digitalocean.yml up -d --build --no-deps viddash
for attempt in $(seq 1 30); do
  if [[ "$(docker inspect --format '{{.State.Health.Status}}' viddash-app)" == "healthy" ]]; then
    git diff --name-only "$previous" HEAD | python3 -c 'import json,sys; print(json.dumps(sys.stdin.read().splitlines()))' |
      docker compose --env-file .env.production -f docker-compose.digitalocean.yml exec -T viddash python scripts/indexnow.py --changed-stdin
    exit 0
  fi
  sleep 2
done
echo "App did not become healthy; IndexNow submission skipped." >&2
exit 1
