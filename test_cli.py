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


class BaselineTests(unittest.TestCase):
    def test_baseline_roundtrip(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, 'a.py'), 'w').write('t="ghp_abcdefghijklmnopqrstuvwxyz0123456789"\n')
            cli = os.path.join(HERE, 'cli.py'); bl = os.path.join(d, 'base.json')
            r = lambda *a: subprocess.run([sys.executable, cli, d, '--commits', '0', *a], capture_output=True, text=True)
            self.assertEqual(r().returncode, 2)
            self.assertEqual(r('--write-baseline', bl).returncode, 0)
            self.assertNotIn('ghp_', open(bl).read())
            self.assertEqual(r('--baseline', bl).returncode, 0)
            open(os.path.join(d, 'b.py'), 'w').write('t="ghp_zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz"\n')
            self.assertEqual(r('--baseline', bl).returncode, 2)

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


class TestAwsKeyDetection(unittest.TestCase):
    """Une clé AKIA de forme réelle doit être détectée ; la clé d'exemple officielle AWS (contient 'EXAMPLE') est volontairement ignorée."""
    def _scan(self, content):
        import os, subprocess, sys, tempfile
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['git', 'init', '-q', d], check=True)
            with open(os.path.join(d, 'cfg.py'), 'w') as f:
                f.write(content)
            subprocess.run(['git', '-C', d, 'add', 'cfg.py'], check=True)
            r = subprocess.run([sys.executable, 'cli.py', d, '--commits', '0'], capture_output=True, text=True)
            return r.returncode

    def test_real_form_akia_detected(self):
        self.assertEqual(self._scan('aws_access_key = "AKIAZQ7T4XPLM2HB9KWV"\n'), 2)

    def test_official_example_key_ignored(self):
        self.assertNotEqual(self._scan('AWS_SECRET_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE"\n'), 2)


class TestIgnoreOption(unittest.TestCase):
    """--ignore (documenté dans le README) doit exclure les chemins correspondants du scan."""
    def _scan(self, extra_args):
        import os, subprocess, sys, tempfile
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['git', 'init', '-q', d], check=True)
            os.makedirs(os.path.join(d, 'lib'))
            with open(os.path.join(d, 'lib', 'cfg.py'), 'w') as f:
                f.write('aws_access_key = "AKIAZQ7T4XPLM2HB9KWV"\n')
            subprocess.run(['git', '-C', d, 'add', '.'], check=True)
            r = subprocess.run([sys.executable, 'cli.py', d, '--commits', '0'] + extra_args,
                               capture_output=True, text=True)
            return r.returncode

    def test_secret_found_without_ignore(self):
        self.assertEqual(self._scan([]), 2)

    def test_ignore_regex_excludes_path(self):
        self.assertNotEqual(self._scan(['--ignore', r'^lib/']), 2)
