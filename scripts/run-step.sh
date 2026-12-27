#!/usr/bin/env bash
# Bound a command while keeping terminal signals and its original exit status.
set -uo pipefail
limit=$1; step=$2; recovery=$3
shift 3
trap 'echo "Prekinuto: $step. $recovery" >&2; exit 130' INT
trap 'echo "Zaustavljeno: $step. $recovery" >&2; exit 143' TERM
printf '\n>>> %s\n' "$step"
if timeout --foreground --kill-after=10s "${limit}s" "$@"; then
  exit 0
else
  result=$?
fi
if [ "$result" = 124 ] || [ "$result" = 137 ]; then
  echo "Isteklo je ograničenje ${limit}s: $step. $recovery" >&2
else
  echo "Neuspešan korak: $step (izlaz $result). $recovery" >&2
fi
exit "$result"
