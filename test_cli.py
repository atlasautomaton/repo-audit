"""Tests du CLI : --md, --json, --ignore. Lancer : python3 test_cli.py"""
import json, os, subprocess, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, 'testrepo')

def run(*args):
    p = subprocess.run([sys.executable, os.path.join(HERE, 'cli.py'), REPO, '--commits', '0', *args],
                       capture_output=True, text=True)
    return p.returncode, p.stdout

class CliTests(unittest.TestCase):
    def test_md_contains_table(self):
        code, out = run('--md')
        self.assertIn('# Audit de testrepo', out)
        self.assertIn('| Type | Fichier | Ligne | Confiance |', out)
        self.assertEqual(code, 2)

    def test_json_is_valid(self):
        code, out = run('--json')
        data = json.loads(out)
        self.assertIn('secrets_code', data)
        self.assertEqual(code, 2)

    def test_ignore_removes_findings(self):
        _, full = run('--json')
        _, filtered = run('--json', '--ignore', 'src/')
        n_full = len(json.loads(full)['secrets_code'])
        n_filt = len(json.loads(filtered)['secrets_code'])
        self.assertLess(n_filt, n_full)

    def test_ignore_everything_gives_exit_0(self):
        code, _ = run('--ignore', '.')
        self.assertEqual(code, 0)

if __name__ == '__main__':
    unittest.main(verbosity=1)


class TestHelpFlag(unittest.TestCase):
    def test_audit_help_does_not_audit_help_path(self):
        import subprocess, sys
        out = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'audit.py'), '--help'],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0)
        self.assertIn('usage:', out.stdout)
        self.assertNotIn('Fichiers analysés', out.stdout)


class TestSarifOutput(unittest.TestCase):
    def test_sarif_is_valid_2_1_0(self):
        import json, subprocess, sys
        out = subprocess.run([sys.executable, 'cli.py', 'testrepo', '--sarif'],
                             capture_output=True, text=True)
        self.assertIn(out.returncode, (0, 2))
        doc = json.loads(out.stdout)
        self.assertEqual(doc['version'], '2.1.0')
        self.assertEqual(doc['runs'][0]['tool']['driver']['name'], 'repo-audit')
