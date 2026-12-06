import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, 'integrations', 'pre-commit.sh')


def _repo(files):
    d = tempfile.mkdtemp()
    subprocess.run(['git', 'init', '-q'], cwd=d, check=True)
    for name, content in files.items():
        with open(os.path.join(d, name), 'w') as f:
            f.write(content)
    subprocess.run(['git', 'add', '-A'], cwd=d, check=True)
    return d


class PreCommitHookTest(unittest.TestCase):
    def _run_hook(self, d):
        return subprocess.run(['sh', HOOK], cwd=d, capture_output=True, text=True)

    def test_clean_repo_passes(self):
        d = _repo({'a.py': 'print("ok")\n'})
        try:
            self.assertEqual(self._run_hook(d).returncode, 0)
        finally:
            shutil.rmtree(d)

    def test_secret_in_code_blocks_commit(self):
        d = _repo({'config.py': 'AWS_KEY = "AKIAQ7XM3PL2RT9WZB4N"\n'})
        try:
            self.assertEqual(self._run_hook(d).returncode, 2)
        finally:
            shutil.rmtree(d)

    def test_env_file_blocks_commit(self):
        d = _repo({'.env': 'DB_PASSWORD=x\n', 'a.py': 'print("ok")\n'})
        try:
            self.assertEqual(self._run_hook(d).returncode, 2)
        finally:
            shutil.rmtree(d)

    def test_env_example_passes(self):
        d = _repo({'.env.example': 'DB_PASSWORD=\n'})
        try:
            self.assertEqual(self._run_hook(d).returncode, 0)
        finally:
            shutil.rmtree(d)


if __name__ == '__main__':
    unittest.main()
