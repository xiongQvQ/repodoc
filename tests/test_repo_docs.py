from pathlib import Path

from repodoc.config import RepoDocConfig
from repodoc.docs import build_site, write_api_docs, write_initial_docs
from repodoc.repo import analyze_repository


def test_analyze_repository_detects_python_project(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        """[project]
name = "demo"
dependencies = ["click>=8", "rich"]
""",
        encoding="utf-8",
    )
    src = tmp_path / "src" / "demo"
    src.mkdir(parents=True)
    (src / "__init__.py").write_text('"""Demo."""\n', encoding="utf-8")

    analysis = analyze_repository(tmp_path, RepoDocConfig())

    assert analysis.name == "demo"
    assert analysis.languages["Python"] == 1
    assert "Click" in analysis.frameworks
    assert "Rich" in analysis.frameworks


def test_write_docs_and_build_site(tmp_path: Path) -> None:
    config = RepoDocConfig()
    analysis = analyze_repository(tmp_path, config)

    written = write_initial_docs(tmp_path, tmp_path, analysis, config)
    api = write_api_docs(tmp_path, tmp_path / "docs", [])
    site = build_site(tmp_path, tmp_path / "docs", tmp_path / "site", config)

    assert {path.name for path in written} == {"README.md", "ARCHITECTURE.md", "CONTRIBUTING.md"}
    assert api.exists()
    assert site.exists()
    assert "<!doctype html>" in site.read_text(encoding="utf-8")
