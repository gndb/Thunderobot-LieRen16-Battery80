"""Offline repository fixtures. No devices, driver loads or network access."""
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import stat
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import verify_release as release


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(tempfile.TemporaryDirectory(dir=release.ROOT, prefix='fixture-'))
        self.root = Path(temp)
        self.enterContext(patch.object(release, 'ROOT', self.root))
        self.manifest = self.root / release.MANIFEST
        self.pins = {}
        for name in release.PINNED:
            path = self.root / name
            path.parent.mkdir(parents=True)
            path.write_bytes(b'fixture')
            self.pins[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.enterContext(patch.object(release, 'PINNED', self.pins))

    def run_cli(self, *args, ok=True):
        with redirect_stdout(io.StringIO()) as output:
            code = release.main(args)
        result = json.loads(output.getvalue())
        self.assertEqual(code, 0 if ok else 2, result)
        self.assertEqual(result['passed'], ok)
        self.assertEqual(result['manifest_updated'], ok and '--update-manifest' in args)
        self.assertEqual(result['hardware_calls'], 0)
        return result['problems']

    def test_read_only_modes_and_explicit_update(self):
        self.run_cli(ok=False)
        self.run_cli('--audit-only')
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            release.main(['--audit-only', '--update-manifest'])
        self.assertFalse(self.manifest.exists())
        self.run_cli('--update-manifest')
        self.run_cli()
        expected = dict(self.pins)
        expected[release.MANIFEST] = hashlib.sha256(self.manifest.read_bytes()).hexdigest()
        self.assertEqual(release.verified_files(), expected)

    def test_sorted_utf8_lf_and_exclusions(self):
        (self.root / 'README.md').write_bytes(b'[hashes](SHA256SUMS.txt)')
        (self.root / '文件.md').write_bytes(b'page')
        for name in ('.git', '.build', 'dist', 'build', 'evidence/panel', 'evidence/packaging',
                     'evidence/ec/stage13', 'tools/__pycache__'):
            folder = self.root / name
            folder.mkdir(parents=True)
            (folder / 'private.log').write_bytes(b'ignored')
        self.run_cli('--update-manifest')
        names = ['assets/verified-policy.json', 'drivers/inpoutx64.sys', 'README.md', '文件.md']
        expected = ''.join(hashlib.sha256((self.root / p).read_bytes()).hexdigest() + '  ' + p + '\n'
                           for p in names).encode('utf-8')
        self.assertEqual(self.manifest.read_bytes(), expected)
        self.manifest.write_bytes(expected.replace(b'\n', b'\r\n'))
        self.run_cli()
        self.run_cli('--update-manifest')
        self.assertEqual(self.manifest.read_bytes(), expected)

    def test_drift_needs_explicit_refresh(self):
        (self.root / 'old.md').write_bytes(b'old')
        (self.root / 'README.md').write_bytes(b'a')
        self.run_cli('--update-manifest')
        original = self.manifest.read_bytes()
        (self.root / 'old.md').unlink()
        (self.root / 'new.md').write_bytes(b'new')
        (self.root / 'README.md').write_bytes(b'b')
        self.assertCountEqual(self.run_cli(ok=False), ['Changed release file: README.md',
                              'Missing release file: old.md', 'Unlisted release file: new.md'])
        with self.assertRaisesRegex(ValueError, 'Changed release file'):
            release.verified_files()
        self.run_cli('--audit-only')
        self.assertEqual(self.manifest.read_bytes(), original)
        self.run_cli('--update-manifest')
        self.run_cli()

    def test_reject_corrupt_duplicate_and_unsafe_rows(self):
        prefix = 'a' * 64 + '  '
        for row in ('', 'bad row', 'x' * 64 + '  file', prefix + 'a\n' + prefix + 'A',
                    prefix + '../escape', prefix + '/absolute', prefix + 'X:/drive',
                    prefix + 'a\\b', prefix + 'a//b', prefix + release.MANIFEST):
            with self.subTest(row=row):
                self.manifest.write_bytes(row.encode())
                self.run_cli(ok=False)
                self.run_cli('--update-manifest', ok=False)
                self.assertEqual(self.manifest.read_bytes(), row.encode())

    def test_content_issues_never_replace_manifest(self):
        self.run_cli('--update-manifest')
        original = self.manifest.read_bytes()
        for name, data in [('private.rom', b'data'), ('deployment.json.tmp', b'{}'),
                           ('private.pfx', b'key'), ('private.7z', b'archive'), ('deployment.json', b'{}'), ('nul.txt', b'\x00'),
                           ('evidence/ec/stage5/session.json', b'{}'),
                           ('assets/preview-error.png', b'\x89PNG\r\n\x1a\n'),
                           ('info.json', json.dumps('X:' + r'\Users\name').encode()),
                           ('README.md', b'[bad](%2e%2e/escape)'), ('README.md', b'[bad](missing)'),
                           ('invalid.py', b'def bad(')]:
            with self.subTest(name=name, data=data):
                path = self.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
                self.run_cli('--update-manifest', ok=False)
                self.assertEqual(self.manifest.read_bytes(), original)
                path.unlink()

    def test_preview_rejects_truncation_or_trailing_data(self):
        preview = Path(__file__).absolute().parents[1] / 'assets/preview-holding.png'
        data = preview.read_bytes()
        self.assertIsNone(release.check_preview(data))
        self.assertIsNotNone(release.check_preview(data[:-1]))
        self.assertIsNotNone(release.check_preview(data + b'private'))

    def test_pinned_policy_and_driver_cannot_be_replaced_or_removed(self):
        self.run_cli('--update-manifest')
        original = self.manifest.read_bytes()
        for name in self.pins:
            with self.subTest(name=name):
                path = self.root / name
                path.write_bytes(b'modified')
                self.run_cli('--update-manifest', ok=False)
                path.unlink()
                self.run_cli('--update-manifest', ok=False)
                self.assertEqual(self.manifest.read_bytes(), original)
                path.write_bytes(b'fixture')

    def test_reparse_points_are_rejected_without_following_them(self):
        self.run_cli('--update-manifest')
        original = self.manifest.read_bytes()
        lstat = Path.lstat
        for blocked in (self.root, self.root / 'assets', self.manifest):
            def fake_lstat(path):
                if path == blocked:
                    return SimpleNamespace(st_mode=stat.S_IFREG, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
                if blocked in path.parents:
                    self.fail('Traversed a reparse point')
                return lstat(path)
            with self.subTest(path=blocked), patch.object(Path, 'lstat', fake_lstat):
                self.run_cli('--update-manifest', ok=False)
                self.assertEqual(self.manifest.read_bytes(), original)

    def test_failed_replace_preserves_previous_manifest_and_cleans_temp(self):
        self.run_cli('--update-manifest')
        original = self.manifest.read_bytes()
        (self.root / 'new.md').write_bytes(b'data')
        with patch.object(Path, 'replace', side_effect=PermissionError()):
            self.run_cli('--update-manifest', ok=False)
        self.assertEqual(self.manifest.read_bytes(), original)
        self.assertEqual(list(self.root.glob(release.MANIFEST + '.*')), [])
