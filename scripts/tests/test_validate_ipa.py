import plistlib
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "validate_ipa.py"


class ValidateIPATests(unittest.TestCase):
    def make_ipa(self, path, widget_version="0.1.0"):
        common = {"CFBundleVersion": "1", "CFBundleSupportedPlatforms": ["iPhoneOS"]}
        app = {**common, "CFBundleIdentifier": "siberia.djachenko.ios.justin",
               "CFBundleShortVersionString": "0.1.0", "NSSupportsLiveActivities": True}
        widget = {**common, "CFBundleIdentifier": "siberia.djachenko.ios.justin.widgets",
                  "CFBundleShortVersionString": widget_version,
                  "NSExtension": {"NSExtensionPointIdentifier": "com.apple.widgetkit-extension"}}
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("Payload/JustinApp.app/Info.plist", plistlib.dumps(app))
            archive.writestr("Payload/JustinApp.app/PlugIns/justinappWidgets.appex/Info.plist", plistlib.dumps(widget))

    def test_accepts_matching_app_and_widget(self):
        with tempfile.TemporaryDirectory() as directory:
            ipa = Path(directory) / "JustinApp.ipa"
            self.make_ipa(ipa)

            result = subprocess.run([sys.executable, str(SCRIPT), str(ipa), "0.1.0"], capture_output=True)

            self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_mismatched_widget_version(self):
        with tempfile.TemporaryDirectory() as directory:
            ipa = Path(directory) / "JustinApp.ipa"
            self.make_ipa(ipa, widget_version="0.2.0")

            result = subprocess.run([sys.executable, str(SCRIPT), str(ipa), "0.1.0"], capture_output=True, text=True)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("version does not match", result.stderr)
