import unittest
from summarize_report import summarize

SAMPLE = """# Audit de x
- Fichiers analysés : 12
- Licence : MIT
- Secrets potentiels dans le code : 2
- Secrets potentiels dans l'historique : 1
- Résultats à faible confiance écartés : 3
"""

class T(unittest.TestCase):
    def test_extraction(self):
        r = summarize(SAMPLE)
        self.assertEqual(r["fichiers_analyses"], 12)
        self.assertEqual(r["secrets_code"], 2)
        self.assertEqual(r["secrets_historique"], 1)
        self.assertEqual(r["faible_confiance_ecartes"], 3)
        self.assertEqual(r["licence"], "MIT")

    def test_missing_fields_are_none(self):
        self.assertIsNone(summarize("rien")["fichiers_analyses"])

if __name__ == "__main__":
    unittest.main()
