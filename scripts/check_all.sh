#!/bin/sh
# Lance toute la suite de tests de repo-audit (outil + hook pre-commit) en une commande.
# Code de sortie : 0 si tout passe, 1 sinon.
set -u
cd "$(dirname "$0")/.." || exit 1
status=0
for t in test_audit test_cli test_sarif test_hook; do
  if python3 -m unittest -q "$t" >/tmp/check_all_"$t".log 2>&1; then
    echo "OK    $t"
  else
    echo "ECHEC $t (voir /tmp/check_all_$t.log)"
    status=1
  fi
done
exit $status
