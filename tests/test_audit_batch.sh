#!/bin/sh
# Test de scripts/audit-batch.sh : un dépôt valide produit un rapport, un chemin non-dépôt sort en code 1.
set -eu
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

REPO="$TMP/repo"
mkdir "$REPO"
git -C "$REPO" init -q
git -C "$REPO" -c user.email=t@t -c user.name=t commit -q --allow-empty -m init

# Cas 1 : dépôt valide -> rapport créé, code 0
"$HERE/scripts/audit-batch.sh" "$TMP/out" "$REPO" > "$TMP/log1" 2>&1
test -s "$TMP/out/repo.md" || { echo "FAIL: rapport absent"; exit 1; }

# Cas 2 : chemin non-dépôt -> code 1, pas de rapport
set +e
"$HERE/scripts/audit-batch.sh" "$TMP/out2" "$TMP/pas-un-depot" > "$TMP/log2" 2>&1
code=$?
set -e
test "$code" -eq 1 || { echo "FAIL: code attendu 1, obtenu $code"; exit 1; }
test ! -e "$TMP/out2/pas-un-depot.md" || { echo "FAIL: rapport inattendu"; exit 1; }

# Cas 3 : usage incorrect -> code 2
set +e
"$HERE/scripts/audit-batch.sh" > /dev/null 2>&1
code=$?
set -e
test "$code" -eq 2 || { echo "FAIL: usage code attendu 2, obtenu $code"; exit 1; }

echo "OK: 3 cas passés"
