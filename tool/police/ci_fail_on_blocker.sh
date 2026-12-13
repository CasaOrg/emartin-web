#!/bin/sh
# Exit 1 when a Police markdown file contains a blocker (push without a PR comment).
set -eu
file="${1:?usage: ci_fail_on_blocker.sh FILE}"
if [ ! -f "$file" ]; then
  exit 0
fi
if grep -q '<!-- police:blocker -->' "$file"; then
  echo "Police: hay blocker. Job en rojo (este evento no comenta en el PR)." >&2
  exit 1
fi