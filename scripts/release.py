"""Plan the next automatic release."""

import argparse
import json
import os
import re
import subprocess
from pathlib import Path

STABLE_TAG = re.compile(r"v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
LOCKFILE = "justinapp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
PROJECT = "justinapp.xcodeproj/project.pbxproj"
NO_BUMP = "No conventional commits for your repository that required a bump."


def output(**values):
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as file:
        for key, value in values.items():
            file.write(f"{key}={value}\n")


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()



def version_parts(version):
    if not STABLE_TAG.fullmatch(version):
        raise ValueError(f"Expected a stable version: {version}")

    return tuple(map(int, version.removeprefix("v").split(".")))


def dependency_versions(project, lockfile):
    urls = {url.removesuffix(".git").lower() for url in re.findall(r'repositoryURL = "([^"]+)";', project)}
    pins = json.loads(lockfile)["pins"]
    versions = {}

    for pin in pins:
        location = pin.get("location", "").removesuffix(".git").lower()
        if location in urls:
            version = pin.get("state", {}).get("version")
            if version is None:
                raise ValueError(f"Direct dependency is not pinned to a version: {location}")
            versions[location] = version_parts(version)

    if urls != versions.keys():
        raise ValueError("Direct dependencies and resolved versions do not match.")

    return versions


def dependency_bump(previous, current):
    bump = 0

    for name in previous.keys() & current.keys():
        old, new = previous[name], current[name]
        if new <= old:
            continue
        if new[0] != old[0]:
            bump = max(bump, 3)
        elif new[1] != old[1]:
            bump = max(bump, 2)
        else:
            bump = max(bump, 1)

    return bump


def bumped_version(previous, level):
    major, minor, patch = version_parts(previous)
    if level == 3:
        return f"{major + 1}.0.0"
    if level == 2:
        return f"{major}.{minor + 1}.0"
    if level == 1:
        return f"{major}.{minor}.{patch + 1}"

    return None


def direct_dependency_bump(previous, current):
    old = dependency_versions(git("show", f"{previous}:{PROJECT}"), git("show", f"{previous}:{LOCKFILE}"))
    new = dependency_versions(git("show", f"{current}:{PROJECT}"), git("show", f"{current}:{LOCKFILE}"))

    return dependency_bump(old, new)

def plan_release(notes_file):
    last_commit_of_current_branch = git("rev-parse", "HEAD")

    # Skip a retry if this commit is already included in a stable release.
    if any(map(STABLE_TAG.fullmatch, git("tag", "--contains", last_commit_of_current_branch).splitlines())):
        output(released="false")

        return

    tags = git("tag", "--merged", last_commit_of_current_branch, "--sort=-version:refname").splitlines()

    previous = next(filter(STABLE_TAG.fullmatch, tags), None)

    if previous is None:
        tag = "0.1.0"

        changelog = ["cog", "changelog"]
    else:
        result = subprocess.run(
            ["cog", "bump", "--auto", "--dry-run"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

        print(result.stdout, end="")

        result.check_returncode()

        tag = next(filter(STABLE_TAG.fullmatch, result.stdout.splitlines()), None)

        dependency_level = direct_dependency_bump(previous, last_commit_of_current_branch)
        dependency_tag = bumped_version(previous, dependency_level)

        if tag is None and NO_BUMP not in result.stdout:
            raise SystemExit("Cocogitto did not return a stable release version.")

        candidates = [candidate for candidate in (tag, dependency_tag) if candidate is not None]
        if not candidates:
            output(released="false")

            return

        tag = max(candidates, key=version_parts)
        changelog = ["cog", "changelog", f"{previous}..{last_commit_of_current_branch}"]

    notes_file.write_text(subprocess.check_output(changelog, text=True), encoding="utf-8")
    output(released="true", tag=tag, sha=last_commit_of_current_branch)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notes", required=True, type=Path)

    plan_release(parser.parse_args().notes)


if __name__ == "__main__":
    main()
