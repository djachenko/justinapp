"""Update the app and widget versions for a planned release."""

import argparse
import re
from pathlib import Path


SETTINGS = Path("justinapp.xcodeproj/project.pbxproj")
VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("version")
    version = parser.parse_args().version.removeprefix("v")

    if not VERSION.fullmatch(version):
        parser.error("Expected a stable version.")

    content = SETTINGS.read_text(encoding="utf-8")
    marketing = re.findall(r"(?m)^\s*MARKETING_VERSION = ([^;]+);$", content)
    builds = re.findall(r"(?m)^\s*CURRENT_PROJECT_VERSION = ([0-9]+);$", content)

    if len(marketing) != 4 or len(builds) != 4 or len(set(marketing)) != 1 or len(set(builds)) != 1 or not VERSION.fullmatch(marketing[0]):
        raise SystemExit("Expected matching app and widget versions in all configurations.")

    content = re.sub(r"(?m)^(\s*MARKETING_VERSION = )[^;]+;", rf"\g<1>{version};", content)
    content = re.sub(r"(?m)^(\s*CURRENT_PROJECT_VERSION = )[0-9]+;", rf"\g<1>{int(builds[0]) + 1};", content)
    SETTINGS.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
