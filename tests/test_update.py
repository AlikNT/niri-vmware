"""Regression tests for the updater. No network, sudo or package installation."""
import hashlib
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.update = runpy.run_path(str(ROOT / "update"))["update"]
        self.module = self.update.__globals__
        recipe = (ROOT / "PKGBUILD").read_text()
        self.version = self.module["field"](recipe, "pkgver", "[0-9.]+")
        release = self.module["field"](recipe, "pkgrel", r"[0-9]+(?:\.[0-9]+)?")
        self.target = f"{self.version}-{release}"

    def test_local_sources(self):
        info = subprocess.check_output(["makepkg", "--printsrcinfo"], cwd=ROOT, text=True)
        sources = [line.split(" = ")[1] for line in info.splitlines() if line.strip().startswith("source = ")]
        hashes = [line.split(" = ")[1] for line in info.splitlines() if line.strip().startswith("sha256sums = ")]
        self.assertEqual(len(hashes), len(sources))
        self.assertEqual(sources[2:], self.module["LOCAL_SOURCES"])
        for src, expected in zip(sources[2:], hashes[2:]):
            self.assertEqual(hashlib.sha256((ROOT / src).read_bytes()).hexdigest(), expected)

    def simulate(self, broken):
        def run(command, **kwargs):
            if command[0] == "pacman":
                return subprocess.CompletedProcess(command, 0, stdout=f"niri-vmware {self.target}\n")
            self.assertEqual(command, [ROOT / "doctor", "--runtime"])
            return subprocess.CompletedProcess(command, int(broken))

        # Stop at the build boundary, before downloading any sources.
        with tempfile.TemporaryDirectory() as tmp, patch.dict(self.module, BUILD=Path(tmp)), \
                patch.object(subprocess, "run", side_effect=run), \
                patch.dict(self.module, installed_version=lambda: self.version, output=lambda *a: "0",
                           prepare=lambda *a: [], build=self.build):
            self.update(SimpleNamespace(force=False, no_install=True))

    def build(self, work, target):
        self.assertEqual(target, self.target)
        raise StopIteration("build started")

    def test_matching_version_healthy(self):
        self.simulate(False)

    def test_matching_version_broken(self):
        with self.assertRaisesRegex(StopIteration, "build started"):
            self.simulate(True)

    def test_install_checks(self):
        for version, status in [(self.target, 0), (self.target, 1), ("old", 0)]:
            with self.subTest(version=version, status=status), \
                    patch.dict(self.module, output=lambda *a: f"niri-vmware {version}"), \
                    patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], status)) as run:
                verify = self.module["verify_install"]
                if status or version != self.target:
                    with self.assertRaises(ValueError):
                        verify(self.target)
                else:
                    verify(self.target)
                if version == self.target:
                    run.assert_called_once_with([ROOT / "doctor"])
                else:
                    run.assert_not_called()
