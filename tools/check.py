"""Check translation JSON and repository boundaries."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL_DIRS = {"upstream", "dist", "work"}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def check_translations(root):
    errors = []
    for path in sorted((root / "translations").rglob("*.json")):
        try:
            json.loads(
                path.read_text(encoding="utf-8"),
                object_pairs_hook=unique_object,
                parse_constant=reject_constant,
            )
        except (OSError, ValueError) as exc:
            errors.append(f"{path.relative_to(root)}: {exc}")
    return errors


def check_tracked_paths(paths):
    return [
        f"{path}: local-only directory must not be tracked"
        for path in paths
        if path.split("/", 1)[0] in LOCAL_DIRS
    ]


def main():
    tracked = (
        subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        .decode("utf-8", errors="surrogateescape")
        .split("\0")
    )
    errors = check_tracked_paths(tracked) + check_translations(ROOT)
    if errors:
        print("\n".join(errors))
        return 1
    print("Repository and translation JSON checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
