#!/bin/sh
# Audite plusieurs dépôts git locaux en lecture seule et écrit un rapport Markdown par dépôt.
# Usage : scripts/audit-batch.sh OUTDIR REPO1 [REPO2 ...]
# Code de sortie : 0 si tous les audits ont tourné, 1 sinon (le contenu des rapports n'affecte pas le code).
set -u
if [ "$#" -lt 2 ]; then
  echo "usage: $0 OUTDIR REPO [REPO ...]" >&2
  exit 2
fi
OUTDIR="$1"; shift
mkdir -p "$OUTDIR" || exit 1
HERE="$(cd "$(dirname "$0")/.." && pwd)"
fail=0
for repo in "$@"; do
  name="$(basename "$repo")"
  if [ ! -d "$repo/.git" ]; then
    echo "SKIP $repo (pas un dépôt git)" >&2
    fail=1
    continue
  fi
  if python3 "$HERE/cli.py" "$repo" --md > "$OUTDIR/$name.md" 2> "$OUTDIR/$name.err"; then
    echo "OK   $name -> $OUTDIR/$name.md"
  else
    echo "FAIL $name (voir $OUTDIR/$name.err)" >&2
    fail=1
  fi
done
exit $fail
