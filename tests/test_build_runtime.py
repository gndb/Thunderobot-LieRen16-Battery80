"""Offline packaging tests with synthetic inputs. Do not run pip, PyInstaller or the panel."""
import hashlib
from pathlib import Path
import posixpath
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import build_runtime as build


class BuildRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(dir=ROOT, prefix='fixture-')))
        self.enterContext(patch.object(build, 'ROOT', self.root))
        self.run_process = self.enterContext(patch.object(
            build.subprocess, 'run', side_effect=AssertionError('External process forbidden')))
        self.files = dict.fromkeys(build.SUPPORT_FILES | {
            build.POLICY, 'portable_entry.py', 'build-requirements.txt',
            'SHA256SUMS.txt', 'RELEASE_VALIDATION.json', 'tests/example.py',
        })
        self.verify = self.enterContext(patch.object(
            build.verify_release, 'verified_files', return_value=self.files))
        self.policy = self.enterContext(patch.object(build, 'verify_policy_record'))
        (self.root / 'VERSION').write_text(build.VERSION + '\n', encoding='utf-8')

    def test_invalid_manifest_precedes_build_directory_and_dependencies(self):
        self.verify.side_effect = ValueError('Unlisted release file')
        with patch.object(build, 'check_environment'), self.assertRaisesRegex(ValueError, 'Unlisted'):
            build.main()
        self.verify.assert_called_once_with()
        self.run_process.assert_not_called()
        self.assertFalse((self.root / '.build').exists())

    def test_missing_tk_rejected(self):
        with patch.dict(sys.modules, {'tkinter': None}), self.assertRaisesRegex(RuntimeError, 'Tcl/Tk'):
            build.check_environment()

    def test_version_mismatch_rejected(self):
        (self.root / 'VERSION').write_text('different', encoding='utf-8')
        with self.assertRaisesRegex(RuntimeError, 'VERSION'):
            build.check_inputs()

    def test_public_support_set_matches_checkout(self):
        for folder in ('assets', 'docs', 'licenses', 'drivers'):
            paths = {p.relative_to(ROOT).as_posix() for p in (ROOT / folder).rglob('*') if p.is_file()}
            self.assertEqual(paths - {build.POLICY}, {p for p in build.SUPPORT_FILES if p.startswith(folder + '/')})
        self.assertTrue({'SECURITY.md', 'CONTRIBUTING.md', 'README.md', 'README.en.md'} <= build.SUPPORT_FILES)
        self.assertIs(build.check_inputs(), self.files)
        self.policy.assert_called_once_with()

    def test_offline_documents_link_only_to_bundled_files(self):
        bundled = build.SUPPORT_FILES | {'SHA256SUMS.txt', 'RELEASE_VALIDATION.json'}
        for rel in sorted(build.SUPPORT_FILES):
            if rel.endswith('.md'):
                page = (ROOT / rel).read_text(encoding='utf-8-sig')
                for target in build.verify_release.local_targets(page):
                    with self.subTest(page=rel, target=target):
                        dest = posixpath.normpath(posixpath.join(posixpath.dirname(rel), target))
                        self.assertIn(dest, bundled)

    def test_unreviewed_support_files_rejected_even_if_in_manifest(self):
        for rel in ('assets/private.png', 'docs/notes.md', 'licenses/notes.txt', 'drivers/other.txt'):
            with self.subTest(rel=rel), patch.dict(self.files, {rel: '0' * 64}):
                with self.assertRaisesRegex(RuntimeError, 'unexpected'):
                    build.check_inputs()

    def test_missing_notice_rejected_even_if_removed_from_manifest(self):
        del self.files['licenses/InpOut.txt']
        with self.assertRaisesRegex(RuntimeError, 'InpOut.txt'):
            build.check_inputs()

    def fake_bundle(self):
        # Exercise byte checks without touching any real driver or policy material.
        self.enterContext(patch.object(build, 'SUPPORT_FILES', frozenset({'README.md'})))
        bundle = self.root / 'bundle'
        embedded = bundle / '_internal' / build.POLICY
        embedded.parent.mkdir(parents=True)
        for rel, path in ((build.POLICY, embedded), ('README.md', self.root / 'README.md')):
            path.write_bytes(rel.encode())
            self.files[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
        return bundle

    def test_only_reviewed_files_copied(self):
        bundle = self.fake_bundle()
        (self.root / 'private.md').write_bytes(b'private')
        build.copy_support_files(bundle, self.files)
        self.assertEqual({p.name for p in bundle.iterdir()}, {'_internal', 'README.md'})
        self.assertEqual((bundle / 'README.md').read_bytes(), b'README.md')

    def test_changed_source_rejected_before_copy(self):
        bundle = self.fake_bundle()
        (self.root / 'README.md').write_bytes(b'changed')
        with self.assertRaisesRegex(RuntimeError, 'changed'):
            build.copy_support_files(bundle, self.files)
        self.assertFalse((bundle / 'README.md').exists())

    def test_wrong_embedded_policy_rejected(self):
        bundle = self.fake_bundle()
        (bundle / '_internal' / build.POLICY).write_bytes(b'changed')
        with self.assertRaisesRegex(RuntimeError, 'Embedded policy'):
            build.copy_support_files(bundle, self.files)
        self.assertFalse((bundle / 'README.md').exists())


if __name__ == '__main__':
    unittest.main()
