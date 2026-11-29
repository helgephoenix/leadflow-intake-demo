"""Offline reproducibility, archive integrity, and isolated runnable payload tests."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from build_release import FILES, VERSION, build_release, verify_release


class ReleaseAcceptance(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="leadflow-release-")
        self.folder = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def test_two_independent_builds_are_byte_identical(self):
        a, b = self.folder / "first.zip", self.folder / "second.zip"
        build_release(a)
        build_release(b)
        self.assertEqual(hashlib.sha256(a.read_bytes()).hexdigest(),
                         hashlib.sha256(b.read_bytes()).hexdigest())

    def test_exact_source_allowlist_no_secrets_or_database(self):
        path = self.folder / "release.zip"
        build_release(path)
        with zipfile.ZipFile(path) as archive:
            self.assertEqual(archive.namelist(), sorted((*FILES, "MANIFEST.json")))
            self.assertTrue(all("/" not in name and "\\" not in name for name in archive.namelist()))
            self.assertFalse(any(name.endswith((".db", ".env", ".pyc")) for name in archive.namelist()))

    def test_verifiable_checksums(self):
        path = self.folder / "release.zip"
        build_release(path)
        manifest = verify_release(path)
        self.assertEqual(manifest["version"], VERSION)
        self.assertEqual(len(manifest["contents"]), len(FILES))

    def test_modified_member_rejected_even_with_valid_zip_crc(self):
        path = self.folder / "release.zip"
        build_release(path)
        corrupted = self.folder / "tampered.zip"
        with zipfile.ZipFile(path) as src, zipfile.ZipFile(corrupted, "w") as dest:
            for name in src.namelist():
                content = src.read(name)
                if name == "leadflow.py":
                    content += b"\n# deliberately modified after manifest generation\n"
                dest.writestr(name, content)
        with self.assertRaisesRegex(ValueError, "Content digest mismatch"):
            verify_release(corrupted)

    def test_extra_files_rejected(self):
        path = self.folder / "release.zip"
        build_release(path)
        with zipfile.ZipFile(path, "a") as archive:
            archive.writestr(".env", "SECRET=should-not-ship")
        with self.assertRaises(ValueError):
            verify_release(path)

    def test_extracted_package_executes_real_http_tests(self):
        package = self.folder / "release.zip"
        build_release(package)
        extracted = self.folder / "extracted"
        extracted.mkdir()
        with zipfile.ZipFile(package) as archive:
            archive.extractall(extracted)
        p = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "-v", "test_leadflow.py"],
            cwd=extracted, capture_output=True, text=True, timeout=25,
        )
        self.assertEqual(p.returncode, 0, p.stderr[-3000:])
        self.assertIn("Ran 10 tests", p.stderr)


if __name__ == "__main__":
    unittest.main()
