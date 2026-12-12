"""The catalog audit reports :latest images, Other, near-duplicate titles, and Compose versions."""

from gallery.catalog_audit import audit_catalog, is_latest, parse_image


def test_parse_image_keeps_the_registry_and_official_library_namespace():
    assert parse_image("wordpress:latest") == ("docker.io", "library/wordpress", "latest")
    assert parse_image("ghcr.io/example/app:latest") == ("ghcr.io", "example/app", "latest")
    assert is_latest("example/app:latest") is True
    assert is_latest("example/app:1.2") is False


def test_audit_counts_latest_other_and_compose_version(tmp_path):
    apps = tmp_path / "apps"
    apps.mkdir()
    (apps / "a.yaml").write_text("name: One\nslug: one\ncategory: Other\ntype: container\nimage: one:latest\n", encoding="utf-8")
    (apps / "b.yaml").write_text("name: One (stack)\nslug: one-stack\ncategory: Media\ntype: compose\n", encoding="utf-8")
    stack = tmp_path / "stacks" / "demo"
    stack.mkdir(parents=True)
    (stack / "docker-compose.yml").write_text('version: "3.8"\nservices: {}\n', encoding="utf-8")

    report = audit_catalog(tmp_path)

    assert report["container_images"] == 1
    assert [item["image"] for item in report["container_latest"]] == ["one:latest"]
    # Report paths use "/" on every OS, so the report reads the same on Windows and in CI.
    assert [item["file"] for item in report["container_latest"]] == ["apps/a.yaml"]
    assert report["other_slugs"] == ["one"]
    assert report["compose_version_keys"] == ["stacks/demo/docker-compose.yml:1"]
    assert len(report["near_duplicate_titles"]) == 1
