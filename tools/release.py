"""Validate the project version against fetched project tags."""

import argparse
import re
import subprocess
import tomllib
from pathlib import Path

NUMBER = r"(?:0|[1-9][0-9]*)"
VERSION = re.compile(rf"{NUMBER}\.{NUMBER}\.{NUMBER}")


def release_tag(version, tags, current=None):
    if not VERSION.fullmatch(version):
        raise ValueError(f"Expected X.Y.Z, got {version!r}")
    candidate = f"v{version}"
    for tag in tags:
        if not tag.startswith("v") or not VERSION.fullmatch(tag[1:]):
            continue
        if tag == candidate == current:
            continue
        if tuple(map(int, tag[1:].split("."))) >= tuple(map(int, version.split("."))):
            raise ValueError(f"Project version {candidate} must be newer than {tag}")
    return candidate


def git(*args):
    return subprocess.check_output(["git", *args], text=True).splitlines()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true", help="Allow retry on the same commit")
    args = parser.parse_args()
    version = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf8"))["project"]["version"]
    tags = git("tag", "--list", "v*")
    current = None
    if (
        args.publish
        and f"v{version}" in tags
        and git("rev-parse", f"refs/tags/v{version}^{{commit}}") == git("rev-parse", "HEAD")
    ):
        current = f"v{version}"
    try:
        print(release_tag(version, tags, current))
    except ValueError as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
