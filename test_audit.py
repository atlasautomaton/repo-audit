#!/usr/bin/env python3
"""Tests de non-régression. Lancer : python3 test_audit.py
Tous les secrets utilisés sont factices, générés au hasard, et invalides."""
import os, sys, tempfile, unittest, io, contextlib, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit, history

def mkrepo(files, git=False):
    d = tempfile.mkdtemp()
    for p, c in files.items():
        fp = os.path.join(d, p); os.makedirs(os.path.dirname(fp), exist_ok=True)
        open(fp, 'w').write(c)
    if git:
        for a in (['init', '-q'], ['add', '-A'], ['commit', '-qm', 'x']):
            subprocess.run(['git', '-C', d, '-c', 'user.name=t', '-c', 'user.email=t@t'] + a, check=True, capture_output=True)
    return d

def run_audit(d):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): audit.main(d)
    out = b.getvalue()
    prod = out.split('## Secrets potentiels : code de production')[1].split('## Faible confiance')[0]
    return out, [l for l in prod.splitlines() if l.startswith('- [')]

class T(unittest.TestCase):
    def test_detects_real_shapes(self):
        d = mkrepo({'a.py': 'K = "AKIAQWERTYUIOPASDFGH"\n',
                    'b.js': 'const t = "ghp_' + 'aB3dE5gH7jK9mN1pQ3sT5vX7zA9cD1fG3hJ5' + '";\n',
                    'c.pem': '-----BEGIN RSA PRIVATE KEY-----\nx\n'})
        _, hits = run_audit(d)
        self.assertEqual(len(hits), 3)

    def test_ignores_placeholders_and_env(self):
        d = mkrepo({'a.py': 'password = os.environ["P"]\n',
                    'b.py': 'api_key = "your_api_key_here"\n',
                    'c.py': 'secret: "passphrase"\n'})
        self.assertEqual(run_audit(d)[1], [])

    def test_docs_and_tests_are_low_confidence(self):
        d = mkrepo({'README.md': 'password: "Zq8vK2mX9wLp4Rt7Hc5N"\n',
                    'tests/t.py': 'password = "Zq8vK2mX9wLp4Rt7Hc5N"\n',
                    'docs_src/x.py': 'password = "Zq8vK2mX9wLp4Rt7Hc5N"\n'})
        out, hits = run_audit(d)
        self.assertEqual(hits, [])
        self.assertIn('3 correspondance', out)

    def test_lockfile_hashes_ignored(self):
        d = mkrepo({'uv.lock': 'hash = "' + 'a1b2c3d4' * 8 + '"\n', 'package-lock.json': '{"i":"' + 'ab12cd34' * 8 + '"}\n'})
        self.assertEqual(run_audit(d)[1], [])

    def test_values_never_printed(self):
        v = 'Zq8vK2mX9wLp4RtYu'
        d = mkrepo({'a.py': f'password = "{v}"\n'})
        out, hits = run_audit(d)
        self.assertEqual(len(hits), 1)
        self.assertNotIn(v, out)

    def test_history_finds_removed_secret(self):
        d = mkrepo({'a.py': 'K = "AKIAQWERTYUIOPASDFGH"\n'}, git=True)
        os.remove(os.path.join(d, 'a.py'))
        subprocess.run(['git', '-C', d, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qam', 'rm'], check=True, capture_output=True)
        txt, n = history.report(d)
        self.assertEqual(n, 1)
        self.assertNotIn('AKIAQWERTYUIOPASDFGH', txt)

    def test_hygiene_flags(self):
        d = mkrepo({'x.py': 'print(1)\n'})
        out, _ = run_audit(d)
        for k in ('README', 'LICENSE', 'CI'):
            self.assertIn(f'❌ {k}', out)

import extras
class E(unittest.TestCase):
    def test_mit_detected(self):
        d = mkrepo({'LICENSE': 'MIT License\n\nPermission is hereby granted, free of charge, to any person\n'})
        self.assertEqual(extras.licence(d)[1], 'MIT')
    def test_no_license(self):
        self.assertEqual(extras.licence(mkrepo({'a.py': 'x'})), (None, None))
    def test_unpinned(self):
        d = mkrepo({'requirements.txt': 'flask==2.0\nrequests\n', 'package.json': '{"dependencies":{"a":"*","b":"1.2.3"}}'})
        self.assertEqual(len(extras.pinning(d)), 2)


class TestNewDetectors(unittest.TestCase):
    def test_provider_keys(self):
        import audit
        samples = {
            'Clé Stripe live': 'sk_live_' + 'aB3dE5gH7jK9mN1pQ3sT5vW7y',
            'Clé API Google': 'AIza' + 'Sy' + 'aB3dE5gH7jK9mN1pQ3sT5vW7yZ0123456'[:33],
            'Token npm': 'npm_' + 'aB3dE5gH7jK9mN1pQ3sT5vW7yZ0123456789'[:36],
            'Clé OpenAI/Anthropic': 'sk-ant-' + 'aB3dE5gH7jK9mN1pQ3sT5vW7yZ01234567',
        }
        for label, val in samples.items():
            self.assertTrue(audit.SECRETS[label][0].search(val), label)

class TestEnvSuivi(unittest.TestCase):
    def test_env_versionne_signale(self):
        import tempfile, subprocess, cli
        d = tempfile.mkdtemp()
        g = lambda *a: subprocess.run(['git', '-C', d, '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True)
        g('init'); open(d + '/.env', 'w').write('A=b\n'); open(d + '/.env.example', 'w').write('A=\n')
        g('add', '.'); g('commit', '-m', 'x')
        now, hist = cli.tracked_env(d)
        self.assertEqual(now, ['.env'])
        g('rm', '-q', '.env'); g('commit', '-m', 'y')
        now, hist = cli.tracked_env(d)
        self.assertEqual((now, hist), ([], ['.env']))


if __name__ == '__main__':
    unittest.main(verbosity=2)
