#!/bin/sh
# Auto-test de repo-audit en une commande : suite de tests, hook pre-commit, codes de sortie.
# Usage : sh selftest.sh   (code 0 = tout passe, 1 = au moins un échec)
cd "$(dirname "$0")" || exit 1
fail=0
python3 -m unittest discover -q >/tmp/selftest_ut.log 2>&1 && echo "PASS tests unitaires" || { echo "FAIL tests unitaires"; fail=1; }

T=$(mktemp -d); git init -q "$T"
echo 'x = 1' > "$T/ok.py"; git -C "$T" add ok.py
(cd "$T" && "$OLDPWD/integrations/pre-commit-hook.sh" >/dev/null 2>&1) && echo "PASS hook: dépôt propre accepté" || { echo "FAIL hook: dépôt propre refusé"; fail=1; }
echo 'aws = "AKIAZQ7T4XPLM2HB9KWV"' > "$T/bad.py"; git -C "$T" add bad.py
(cd "$T" && "$OLDPWD/integrations/pre-commit-hook.sh" >/dev/null 2>&1); [ $? -eq 1 ] && echo "PASS hook: clé AKIA bloquée" || { echo "FAIL hook: clé AKIA non bloquée"; fail=1; }
rm -rf "$T"
exit $fail
