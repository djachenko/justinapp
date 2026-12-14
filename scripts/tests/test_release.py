import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "release.py"
SPEC = importlib.util.spec_from_file_location("release", SCRIPT)
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)


class ReleasePlanTests(unittest.TestCase):
    def test_first_release_starts_at_0_1_0(self):
        with tempfile.TemporaryDirectory() as directory:
            notes = Path(directory) / "notes.md"

            with patch.object(release, "git", side_effect=["commit-sha", "", ""]), \
                    patch.object(release, "output") as output, \
                    patch.object(release.subprocess, "check_output", return_value="release notes"):
                release.plan_release(notes)

            output.assert_called_once_with(released="true", tag="0.1.0", sha="commit-sha")

            self.assertEqual(notes.read_text(), "release notes")


class DependencyBumpTests(unittest.TestCase):
    def test_numeric_version_changes(self):
        cases = [
            ((0, 2, 0), (0, 2, 1), 1),
            ((0, 2, 0), (0, 3, 0), 2),
            ((0, 9, 0), (0, 10, 0), 2),
            ((0, 9, 0), (1, 0, 0), 3),
            ((1, 2, 0), (2, 0, 0), 3),
            ((1, 2, 0), (1, 2, 0), 0),
        ]
        for old, new, expected in cases:
            with self.subTest(old=old, new=new):
                self.assertEqual(release.dependency_bump({"app": old}, {"app": new}), expected)

    def test_largest_change_wins(self):
        old = {"a": (0, 1, 0), "b": (1, 0, 0)}
        new = {"a": (0, 2, 0), "b": (2, 0, 0)}
        self.assertEqual(release.dependency_bump(old, new), 3)
        self.assertEqual(release.bumped_version("0.4.2", 3), "1.0.0")

    def test_only_direct_packages_are_compared(self):
        project = 'repositoryURL = "https://github.com/example/app.git";'
        lockfile = '{"pins":[{"location":"https://github.com/example/app", "state":{"version":"0.2.0"}}, {"location":"https://github.com/example/indirect", "state":{"version":"8.0.0"}}]}'
        self.assertEqual(release.dependency_versions(project, lockfile), {"https://github.com/example/app": (0, 2, 0)})


class ReleaseSelectionTests(unittest.TestCase):
    def test_dependency_minor_outweighs_app_patch(self):
        with tempfile.TemporaryDirectory() as directory:
            notes = Path(directory) / "notes.md"
            run = subprocess.CompletedProcess(args=[], returncode=0, stdout="0.1.1\n")

            with patch.object(release, "git", side_effect=["head-sha", "", "0.1.0"]), \
                    patch.object(release, "direct_dependency_bump", return_value=2), \
                    patch.object(release, "output") as output, \
                    patch.object(release.subprocess, "run", return_value=run), \
                    patch.object(release.subprocess, "check_output", return_value="notes"):
                release.plan_release(notes)

            output.assert_called_once_with(released="true", tag="0.2.0", sha="head-sha")

    def test_app_major_outweighs_dependency_minor(self):
        with tempfile.TemporaryDirectory() as directory:
            notes = Path(directory) / "notes.md"
            run = subprocess.CompletedProcess(args=[], returncode=0, stdout="1.0.0\n")

            with patch.object(release, "git", side_effect=["head-sha", "", "0.1.0"]), \
                    patch.object(release, "direct_dependency_bump", return_value=2), \
                    patch.object(release, "output") as output, \
                    patch.object(release.subprocess, "run", return_value=run), \
                    patch.object(release.subprocess, "check_output", return_value="notes"):
                release.plan_release(notes)

            output.assert_called_once_with(released="true", tag="1.0.0", sha="head-sha")


if __name__ == "__main__":
    unittest.main()
