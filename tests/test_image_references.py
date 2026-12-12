"""Catalog images are referenced by tag, never pinned to a digest.

Docker resolves "name:tag@sha256:..." by the digest alone, so a pinned template
keeps installing the same build: Portainer's re-pull and updaters such as
Watchtower fetch those exact bytes again and never see a new release.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIGEST = re.compile(r"@sha256:[0-9a-f]{64}")


def _digest_lines(paths):
    found = []
    for path in paths:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if DIGEST.search(line):
                found.append(f"{path.relative_to(ROOT).as_posix()}:{number}")
    return found


def test_app_definitions_reference_images_without_a_digest():
    assert _digest_lines(sorted((ROOT / "apps").glob("*.yaml"))) == []


def test_local_compose_files_reference_images_without_a_digest():
    stacks = ROOT / "stacks"
    files = sorted(path for pattern in ("*.yml", "*.yaml") for path in stacks.rglob(pattern))
    assert files
    assert _digest_lines(files) == []


def test_generated_feed_references_images_without_a_digest():
    assert DIGEST.search((ROOT / "templates.json").read_text(encoding="utf-8")) is None
