"""Tests de la sortie SARIF 2.1.0 du CLI. Lancer : python3 test_sarif.py"""
import json, os, subprocess, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, 'testrepo')

def run(*args):
    p = subprocess.run([sys.executable, os.path.join(HERE, 'cli.py'), REPO, '--commits', '0', *args],
                       capture_output=True, text=True)
    return p.returncode, p.stdout

class SarifTests(unittest.TestCase):
    def test_sarif_is_valid_json_with_schema_version(self):
        _, out = run('--sarif')
        data = json.loads(out)
        self.assertEqual(data['version'], '2.1.0')
        self.assertEqual(data['runs'][0]['tool']['driver']['name'], 'repo-audit')

    def test_sarif_results_match_json_findings(self):
        _, out_sarif = run('--sarif')
        _, out_json = run('--json')
        n_sarif = len(json.loads(out_sarif)['runs'][0]['results'])
        n_json = len(json.loads(out_json)['secrets_code'])
        self.assertEqual(n_sarif, n_json)

    def test_sarif_locations_have_uri_and_line(self):
        _, out = run('--sarif')
        for r in json.loads(out)['runs'][0]['results']:
            loc = r['locations'][0]['physicalLocation']
            self.assertTrue(loc['artifactLocation']['uri'])
            self.assertGreaterEqual(loc['region']['startLine'], 1)

    def test_sarif_exit_code_matches_findings(self):
        code, _ = run('--sarif')
        self.assertEqual(code, 2)

if __name__ == '__main__':
    unittest.main()
