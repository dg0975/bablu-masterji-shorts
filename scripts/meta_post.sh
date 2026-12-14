#!/usr/bin/env bash
# Post (or check) through Meta's API: commit posts/<name>.json to main, push, wait for status/<name>.json on `meta`.
# usage: scripts/meta_post.sh posts/<name>.json      exit 0 ok, 2 Meta reported an error, 3 timed out (30 min)
set -uo pipefail
F=$1; N=$(basename "$F" .json)
REPO_DIR=$(cd "$(dirname "$0")/.." && pwd)
git -C "$REPO_DIR" add "$F" && git -C "$REPO_DIR" commit -q -m "meta: $N" && git -C "$REPO_DIR" push -q origin HEAD:main || { echo "PUSH FAILED" >&2; exit 4; }
for i in $(seq 1 180); do
  if git -C "$REPO_DIR" fetch -q --depth 1 origin meta 2>/dev/null; then
    ST=$(git -C "$REPO_DIR" show "FETCH_HEAD:status/$N.json" 2>/dev/null || true)
    if [ -n "$ST" ]; then
      printf '%s\n' "$ST"
      printf '%s' "$ST" | python3 -c 'import json,sys; sys.exit(0 if json.load(sys.stdin)["ok"] else 2)'; exit $?
    fi
  fi
  sleep 10
done
echo "META TIMEOUT: no result for $N after 30 minutes" >&2; exit 3
