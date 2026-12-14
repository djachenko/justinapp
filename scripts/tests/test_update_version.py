import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "update_version.py"


class UpdateVersionTests(unittest.TestCase):
    def test_updates_all_configurations(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "justinapp.xcodeproj").mkdir()
            settings = root / "justinapp.xcodeproj/project.pbxproj"
            settings.write_text("\tMARKETING_VERSION = 0.1.0;\n\tCURRENT_PROJECT_VERSION = 1;\n" * 4)

            subprocess.run([sys.executable, str(SCRIPT), "0.2.0"], cwd=root, check=True)

            self.assertEqual(settings.read_text(), "\tMARKETING_VERSION = 0.2.0;\n\tCURRENT_PROJECT_VERSION = 2;\n" * 4)

    def test_different_versions_leave_project_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "justinapp.xcodeproj").mkdir()
            settings = root / "justinapp.xcodeproj/project.pbxproj"
            original = "\tMARKETING_VERSION = 0.1.0;\n\tCURRENT_PROJECT_VERSION = 1;\n" * 3 + "\tMARKETING_VERSION = 0.2.0;\n\tCURRENT_PROJECT_VERSION = 1;\n"
            settings.write_text(original)

            result = subprocess.run([sys.executable, str(SCRIPT), "0.3.0"], cwd=root, capture_output=True)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(settings.read_text(), original)
