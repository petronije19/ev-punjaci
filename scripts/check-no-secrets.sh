#!/usr/bin/env bash
# Fails when the key from .env is in a file Git would commit or in any past commit. Never prints the key.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

fail=0
for path in .env .serverless node_modules; do
  if [ -n "$(git ls-files -- "$path")" ]; then echo "PROBLEM: $path is tracked by Git"; fail=1; fi
  # "/x" makes the check work for folder rules such as ".serverless/" even before the folder exists.
  probe="$path"; [ "$path" = .env ] || probe="$path/x"
  if ! git check-ignore -q --no-index "$probe"; then echo "PROBLEM: $path is not in .gitignore"; fail=1; fi
done

[ -f .env ] || { echo "PROBLEM: there is no .env, so the key can't be checked"; exit 1; }
key="$(sed -n 's/^[[:space:]]*OCM_API_KEY[[:space:]]*=[[:space:]]*//p' .env | tail -1 | tr -d "\"'\r" | sed 's/[[:space:]]*$//')"
if [ -z "$key" ] || [ "$key" = "your-key-here" ]; then echo "PROBLEM: OCM_API_KEY in .env is not filled in"; exit 1; fi

# The pattern goes through a file descriptor, so the key is not visible in the process list.
files="$(git grep -lF --untracked -f <(printf '%s\n' "$key") -- . || true)"
if [ -n "$files" ]; then echo "PROBLEM: the key is in these files:"; echo "$files"; fail=1; fi
staged="$(git grep -lF --cached -f <(printf '%s\n' "$key") -- . || true)"
if [ -n "$staged" ]; then echo "PROBLEM: the key is staged in:"; echo "$staged"; fail=1; fi
# No "grep -q" here: it stops reading early, git then fails, and pipefail would hide the match.
if git log --all -p --no-color --no-ext-diff | grep -F -f <(printf '%s\n' "$key") > /dev/null; then
  echo "PROBLEM: the key is in the Git history. Make a new key on openchargemap.org."; fail=1
fi

[ "$fail" = 0 ] && echo "OK: the key is not in the repository"
exit "$fail"
