"""Basic checks for the initial project scaffold."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_integration_manifest_is_valid() -> None:
    manifest = json.loads(
        (ROOT / "custom_components" / "beszel" / "manifest.json").read_text()
    )
    assert manifest["domain"] == "beszel"
    assert manifest["config_flow"] is True


def test_translation_file_is_valid() -> None:
    translations = json.loads(
        (ROOT / "custom_components" / "beszel" / "strings.json").read_text()
    )
    assert "user" in translations["config"]["step"]
    assert "invalid_auth" in translations["config"]["error"]


def test_hacs_metadata_is_valid() -> None:
    hacs = json.loads((ROOT / "hacs.json").read_text())
    assert hacs["name"] == "Beszel"


def test_integration_package_exists() -> None:
    package = ROOT / "custom_components" / "beszel"
    assert (package / "__init__.py").is_file()
    assert (package / "const.py").is_file()
