"""Helpers for optional, offline-first replication of the site's numerical examples."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import urllib.request


def files(study, manifest, *, readers=None):
    """Require an external cache. Fetch only on request. Check bytes before parsing."""
    if not __debug__:
        sys.exit('Run with Python assertions enabled to verify the inputs.')
    parser = argparse.ArgumentParser(description=study)
    parser.add_argument("cache", type=Path, help="directory for the source files outside this checkout")
    parser.add_argument("--fetch", action="store_true", help="retrieve missing public files from the listed sources")
    flags = parser.parse_args()
    folder = flags.cache.expanduser().resolve()
    if folder.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error("Choose a data directory outside the public repository.")
    folder.mkdir(exist_ok=True, parents=True)
    found = {}
    for name, (url, expected) in manifest.items():
        path = folder / name
        if not path.is_file() and flags.fetch:
            request = urllib.request.Request(url, headers={"User-Agent": "MindUploadResearchGuide/1.0"})
            with tempfile.TemporaryDirectory(dir=folder) as tmp:
                copy = Path(tmp) / name
                if readers and name in readers:
                    readers[name](url, copy)
                else:
                    with urllib.request.urlopen(request, timeout=120) as response, copy.open("xb") as dest:
                        while chunk := response.read(1024 * 1024):
                            dest.write(chunk)
                check(copy, expected)
                copy.replace(path)
        else:
            check(path, expected)
        found[name] = path
    return found


def check(path, expected):
    if not path.is_file():
        sys.exit(f"Missing {path.name}. Provide the published file or rerun with --fetch.")
    with path.open("rb") as stream:
        got = hashlib.file_digest(stream, "sha256").hexdigest()
    if got != expected:
        sys.exit(f"Version mismatch for {path.name} (SHA-256 {got}). Check the source version.")


def publish(result):
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
