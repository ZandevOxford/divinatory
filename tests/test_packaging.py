"""The package imports, and what a release ships is what the checkout holds.

A test that reads the checkout cannot see what a build drops or adds, so the
artifact checks here build the sdist and the wheel and read them. ``python -m
build`` builds the wheel *from the sdist*, which is the path a release takes:
a file missing from the sdist is then missing from the wheel too.

The build costs about a second, so it runs by default. It needs ``build`` and
``hatchling``, both in the ``dev`` extra, and skips without them.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tarfile
import tomllib
import zipfile
from email.parser import BytesParser
from pathlib import Path

import pytest

import divinatory
from conftest import SRC, TEST_INSTALLED
from divinatory.server import build_server

REPO = SRC.parent
PACKAGE = SRC / "divinatory"


def test_the_checkout_is_what_is_under_test():
    location = Path(divinatory.__file__).resolve()
    assert location.is_relative_to(SRC) != TEST_INSTALLED


def test_the_server_builds():
    assert build_server() is not None


def test_the_version_has_one_source():
    # Still runs when the build tools are missing, unlike the artifact checks.
    config = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    assert "version" not in config["project"], "pyproject.toml is carrying a second version"
    assert "version" in config["project"]["dynamic"]
    assert config["tool"]["hatch"]["version"]["path"] == "src/divinatory/__init__.py"


def test_the_changelog_has_a_section_for_the_version_or_an_unreleased_one():
    # The heading is renamed from `Unreleased` at release time, so between
    # releases the section for the running version may not exist yet.
    headings = [
        line.removeprefix("## ").split(" - ")[0]
        for line in (REPO / "CHANGELOG.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("## ")
    ]
    assert headings, "CHANGELOG.md has no sections"
    assert headings[0] in ("Unreleased", divinatory.__version__), headings[0]


def test_the_readme_links_work_on_the_package_index():
    # The README is the project description on PyPI, which resolves no
    # relative link: one that works on GitHub is broken there.
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    targets = re.findall(r"\]\(([^)\s]+)\)", readme)
    assert targets, "the README has no links to check"
    relative = [target for target in targets if not target.startswith(("https://", "#"))]
    assert not relative, f"relative links break on PyPI: {relative}"


@pytest.fixture(scope="session")
def artifacts(tmp_path_factory) -> tuple[Path, Path]:
    """Build the sdist, then the wheel from it, and return both paths."""
    if TEST_INSTALLED:
        pytest.skip("the artifacts are built from the checkout, not the installed copy")
    for module in ("build", "hatchling"):
        pytest.importorskip(module, reason=f"{module} builds the artifacts; install the dev extra")

    out = tmp_path_factory.mktemp("dist")
    # --no-isolation so this needs no network: the build dependencies are the
    # dev extra's, already installed, rather than a fresh venv's download.
    result = subprocess.run(
        [sys.executable, "-m", "build", "--no-isolation", "--outdir", str(out), str(REPO)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0, f"build failed:\n{result.stdout}\n{result.stderr}"

    sdists = list(out.glob("*.tar.gz"))
    wheels = list(out.glob("*.whl"))
    assert len(sdists) == 1 and len(wheels) == 1, f"expected one of each, got {list(out.iterdir())}"
    return sdists[0], wheels[0]


@pytest.fixture(scope="session")
def sdist_names(artifacts) -> set[str]:
    """Sdist members, with the ``divinatory-<version>/`` prefix stripped."""
    sdist, _ = artifacts
    with tarfile.open(sdist) as archive:
        return {name.partition("/")[2] for name in archive.getnames()}


@pytest.fixture(scope="session")
def wheel_names(artifacts) -> set[str]:
    _, wheel = artifacts
    with zipfile.ZipFile(wheel) as archive:
        return set(archive.namelist())


def _modules() -> list[str]:
    """Every module of the package, package-relative."""
    return sorted(
        path.relative_to(PACKAGE).as_posix()
        for path in PACKAGE.rglob("*.py")
        if "__pycache__" not in path.parts
    )


def test_the_wheel_carries_every_module(wheel_names):
    assert len(_modules()) > 1
    missing = [rel for rel in _modules() if f"divinatory/{rel}" not in wheel_names]
    assert not missing, f"the wheel dropped {missing}"


def test_the_wheel_carries_every_deck_file(wheel_names):
    """The built-in decks are data the package reads at run time."""
    files = sorted(p.relative_to(PACKAGE).as_posix() for p in (PACKAGE / "data").rglob("*.json"))
    assert len(files) > 1
    missing = [rel for rel in files if f"divinatory/{rel}" not in wheel_names]
    assert not missing, f"the wheel dropped {missing}"


def test_the_wheel_carries_only_the_package(wheel_names):
    strays = [
        name
        for name in wheel_names
        if not name.startswith(("divinatory/", f"divinatory-{divinatory.__version__}.dist-info/"))
    ]
    assert not strays, strays


def test_the_sdist_carries_what_a_build_and_a_reader_need(sdist_names):
    wanted = {"pyproject.toml", "README.md", "CHANGELOG.md", "LICENSE"}
    wanted |= {f"src/divinatory/{rel}" for rel in _modules()}
    missing = sorted(wanted - sdist_names)
    assert not missing, f"the sdist dropped {missing}"


def test_the_sdist_leaves_out_harness_config_and_the_store(sdist_names):
    # All of these are this checkout's own: harness entries naming commands on
    # one machine, and the machine-local Outrage store.
    intruders = sorted(
        name
        for name in sdist_names
        if name.startswith((".claude", ".codex", ".cursor", ".agents", ".github", ".outrage"))
        or name == ".mcp.json"
    )
    assert not intruders, intruders


def test_the_licence_travels(sdist_names, wheel_names):
    assert "LICENSE" in sdist_names
    assert any(name.endswith(".dist-info/licenses/LICENSE") for name in wheel_names)


def _metadata(raw: bytes) -> dict[str, str]:
    return dict(BytesParser().parsebytes(raw).items())


def test_the_artifacts_carry_the_running_version(artifacts):
    # PyPI rejected Core Metadata 2.5 for a sibling project; 2.4 carries the
    # PEP 639 licence fields and is accepted, so it is pinned in pyproject.toml.
    sdist, wheel = artifacts
    version = divinatory.__version__

    assert sdist.name == f"divinatory-{version}.tar.gz"
    assert wheel.name.startswith(f"divinatory-{version}-")

    with tarfile.open(sdist) as archive:
        member = next(name for name in archive.getnames() if name.endswith("/PKG-INFO"))
        sdist_metadata = _metadata(archive.extractfile(member).read())
    with zipfile.ZipFile(wheel) as archive:
        member = next(name for name in archive.namelist() if name.endswith(".dist-info/METADATA"))
        wheel_metadata = _metadata(archive.read(member))

    for metadata in (sdist_metadata, wheel_metadata):
        assert metadata["Name"] == "divinatory"
        assert metadata["Version"] == version
        assert metadata["Metadata-Version"] == "2.4"
        assert metadata["License-Expression"] == "MIT"
