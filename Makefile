# Raccourcis pour repo-audit. Usage :
#   make test                 lance la suite de tests
#   make audit REPO=/chemin   produit un rapport Markdown sur stdout
#   make scan REPO=/chemin    code de sortie 2 si secrets en production
PYTHON ?= python3
N ?= 50

.PHONY: test audit scan

test:
	$(PYTHON) -m unittest discover -q

audit:
	@test -n "$(REPO)" || (echo "usage: make audit REPO=/chemin/depot" >&2; exit 1)
	$(PYTHON) audit_full.py "$(REPO)" $(N)

scan:
	@test -n "$(REPO)" || (echo "usage: make scan REPO=/chemin/depot" >&2; exit 1)
	$(PYTHON) cli.py "$(REPO)"
