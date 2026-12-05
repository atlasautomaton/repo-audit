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



class BaselineHistoryTests(unittest.TestCase):
    def test_history_baseline(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            sh = lambda *c: subprocess.run(c, cwd=d, capture_output=True, text=True)
            sh('git', 'init', '-q'); 
            open(os.path.join(d, 'a.py'), 'w').write('t="ghp_abcdefghijklmnopqrstuvwxyz0123456789"\n')
            sh('git', 'add', '-A'); sh('git', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'x')
            os.remove(os.path.join(d, 'a.py')); sh('git', 'add', '-A'); sh('git', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'y')
            cli = os.path.join(HERE, 'cli.py'); bl = os.path.join(tempfile.gettempdir(), 'bl_hist.json')
            r = lambda *a: subprocess.run([sys.executable, cli, d, *a], capture_output=True, text=True)
            self.assertEqual(r().returncode, 2)
            self.assertEqual(r('--write-baseline', bl).returncode, 0)
            self.assertEqual(r('--baseline', bl).returncode, 0)


if __name__ == '__main__':
    unittest.main()
