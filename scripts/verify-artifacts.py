"""Record and verify SHA-256 hashes of the published IACK artifacts.

Usage:
    python scripts/verify-artifacts.py           # verify artifacts against the manifest
    python scripts/verify-artifacts.py --write   # record a new manifest

The manifest lists one artifact per line as "<sha256>  <path relative to the repo root>".
Line endings are normalised to LF before hashing, so a manifest written on Windows
verifies on Linux CI and the other way round.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path("assets/data/iack-artifact-hashes.txt")
ARTIFACTS = [
    Path("outputs/metrics-output.json"),
    Path("assets/data/current-metrics.json"),
    Path("assets/data/validation-history.json"),
    Path("assets/data/iack-mitre-mapping.json"),
]


def file_hash(path: Path) -> str:
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def write_manifest(root: Path = ROOT) -> list[str]:
    missing = [str(a) for a in ARTIFACTS if not (root / a).is_file()]
    if missing:
        return [f"missing artifact: {m}" for m in missing]
    lines = [f"{file_hash(root / a)}  {a.as_posix()}" for a in ARTIFACTS]
    (root / MANIFEST).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return []


def verify_manifest(root: Path = ROOT) -> list[str]:
    manifest = root / MANIFEST
    if not manifest.is_file():
        return [f"manifest not found: {MANIFEST.as_posix()}"]

    errors: list[str] = []
    recorded: dict[str, str] = {}
    for number, line in enumerate(manifest.read_text(encoding="utf-8-sig").splitlines(), start=1):
        if not line.strip():
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            errors.append(f"malformed manifest line {number}: {line!r}")
            continue
        recorded[parts[1].strip()] = parts[0].strip().lower()

    for artifact in ARTIFACTS:
        key = artifact.as_posix()
        if key not in recorded:
            errors.append(f"artifact not listed in manifest: {key}")
            continue
        path = root / artifact
        if not path.is_file():
            errors.append(f"missing artifact: {key}")
            continue
        if file_hash(path) != recorded[key]:
            errors.append(f"hash mismatch: {key}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true", help="record a new manifest instead of verifying")
    args = parser.parse_args(argv)

    errors = write_manifest() if args.write else verify_manifest()
    if errors:
        print("Artifact integrity check failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Artifact manifest written." if args.write else "Artifact integrity verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
