"""Report catalog quality: :latest images, the Other category, near-duplicate titles, and obsolete Compose versions.

Images are referenced by tag only. A digest would make Docker ignore the tag, so
Portainer and updaters such as Watchtower could never pull a newer release.
"""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

import yaml


def parse_image(reference: str) -> tuple[str, str, str] | None:
    """Return registry, repository, and tag. None when the reference is not an image name."""
    reference = reference.strip()
    if not reference or reference.startswith("$") or "://" in reference:
        return None
    name = reference.split("@", 1)[0]
    if ":" in name.split("/")[-1]:
        repository, tag = name.rsplit(":", 1)
    else:
        repository, tag = name, "latest"
    host = repository.split("/", 1)[0]
    if "." in host or ":" in host or host == "localhost":
        registry, repository = repository.split("/", 1)
    else:
        registry = "docker.io"
        if "/" not in repository:
            repository = "library/" + repository
    if not repository or not tag:
        return None
    return registry, repository, tag


def is_latest(reference: str) -> bool:
    name = reference.split("@", 1)[0]
    return name.endswith(":latest") and parse_image(reference) is not None


def _load_apps(apps_dir: Path) -> list[tuple[Path, dict]]:
    loaded = []
    for path in sorted(apps_dir.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            loaded.append((path, data))
    return loaded


def _relative(path: Path, repo_root: Path) -> str:
    """Repository path for reports, with "/" on every OS."""
    return path.relative_to(repo_root).as_posix()


def _normalize_title(title: str) -> str:
    title = title.lower()
    title = re.sub(r"\([^)]*\)", "", title)
    return re.sub(r"[^a-z0-9]+", "", title)


def audit_catalog(repo_root: Path) -> dict:
    """Summarize :latest images, the Other category, near-duplicate titles, and obsolete Compose versions."""
    apps = _load_apps(repo_root / "apps")
    container_images = []
    latest = []
    other = []
    groups: dict[str, list] = defaultdict(list)
    for path, data in apps:
        image = data.get("image")
        if data.get("type") == "container" and isinstance(image, str) and image:
            container_images.append(image)
            if is_latest(image):
                latest.append({"slug": data.get("slug"), "image": image, "file": _relative(path, repo_root)})
        if data.get("category") == "Other":
            other.append(data.get("slug"))
        groups[_normalize_title(str(data.get("name") or ""))].append({
            "slug": data.get("slug"),
            "name": data.get("name"),
            "type": data.get("type"),
            "image": image,
            "repository": (data.get("repository") or {}).get("url") if isinstance(data.get("repository"), dict) else None,
        })
    near = []
    for items in groups.values():
        if len(items) < 2:
            continue
        identities = {(item["type"], item["image"], item["repository"]) for item in items}
        near.append({"kept": len(identities) > 1 or len(items) > 1, "apps": items})
    versions = []
    stacks = repo_root / "stacks"
    if stacks.is_dir():
        for path in sorted(stacks.rglob("*.yml")):
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
                if re.match(r"^version:\s*['\"]?\d", line):
                    versions.append(f"{_relative(path, repo_root)}:{number}")
    return {
        "container_images": len(container_images),
        "container_latest": latest,
        "other_slugs": other,
        "near_duplicate_titles": near,
        "compose_version_keys": versions,
    }
