"""Foundation tests: the package imports from the application root and declares its version."""

import tomllib
from pathlib import Path

import jqi

ROOT = Path(__file__).resolve().parent.parent


def test_package_imports_from_application_root() -> None:
    assert Path(jqi.__file__).resolve().parent == ROOT / "jqi"


def test_package_version_is_read_back() -> None:
    assert jqi.__version__ == "0.1.0"


def test_package_exports_version_only() -> None:
    assert jqi.__all__ == ["__version__"]


def test_manifest_declares_no_runtime_dependencies() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["name"] == "jqi"
    assert project.get("dependencies", []) == []


def test_manifest_declares_pytest_only_as_development_dependency() -> None:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    dev = data["dependency-groups"]["dev"]
    assert any(spec.startswith("pytest") for spec in dev)
