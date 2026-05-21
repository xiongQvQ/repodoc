from pathlib import Path
from typing import Optional

import click

from .api import scan_python_api
from .config import load_config
from .docs import build_site, write_api_docs, write_initial_docs
from .repo import analyze_repository
from .terminal import Console, Panel, Table

console = Console()


@click.group()
@click.version_option()
def cli() -> None:
    """Generate practical documentation from a code repository."""


@cli.command()
@click.option("--repo", "repo_path", type=click.Path(path_type=Path), default=Path.cwd(), help="Repository path.")
@click.option("--output", "output_dir", type=click.Path(path_type=Path), default=None, help="Documentation output directory.")
def init(repo_path: Path, output_dir: Optional[Path]) -> None:
    """Generate README.md, ARCHITECTURE.md, and CONTRIBUTING.md."""
    repo_path = repo_path.resolve()
    config = load_config(repo_path)
    target = (output_dir or repo_path).resolve()

    console.print(Panel.fit(f"[bold]Scanning[/bold] {repo_path}", title="repodoc init"))
    analysis = analyze_repository(repo_path, config)
    written = write_initial_docs(repo_path, target, analysis, config)

    table = Table(title="Generated files")
    table.add_column("File", style="cyan")
    table.add_column("Status", style="green")
    for path in written:
        table.add_row(str(path.relative_to(repo_path) if path.is_relative_to(repo_path) else path), "written")
    console.print(table)
    _print_analysis_summary(analysis)


@cli.command()
@click.option("--repo", "repo_path", type=click.Path(path_type=Path), default=Path.cwd(), help="Repository path.")
@click.option("--output", "output_dir", type=click.Path(path_type=Path), default=None, help="Directory for API markdown.")
def scan(repo_path: Path, output_dir: Optional[Path]) -> None:
    """Scan Python files and generate API markdown documentation."""
    repo_path = repo_path.resolve()
    config = load_config(repo_path)
    docs_dir = (output_dir or repo_path / config.docs_dir).resolve()

    console.print(Panel.fit(f"[bold]Extracting Python API[/bold] from {repo_path}", title="repodoc scan"))
    modules = scan_python_api(repo_path, config)
    written = write_api_docs(repo_path, docs_dir, modules)

    table = Table(title="API scan")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", justify="right")
    table.add_row("Modules", str(len(modules)))
    table.add_row("Classes", str(sum(len(m.classes) for m in modules)))
    table.add_row("Functions", str(sum(len(m.functions) for m in modules) + sum(len(c.methods) for m in modules for c in m.classes)))
    table.add_row("Output", str(written))
    console.print(table)


@cli.command()
@click.option("--repo", "repo_path", type=click.Path(path_type=Path), default=Path.cwd(), help="Repository path.")
@click.option("--docs", "docs_dir", type=click.Path(path_type=Path), default=None, help="Markdown docs directory.")
@click.option("--output", "output_dir", type=click.Path(path_type=Path), default=None, help="HTML site output directory.")
def build(repo_path: Path, docs_dir: Optional[Path], output_dir: Optional[Path]) -> None:
    """Build a single-file HTML documentation site from markdown docs."""
    repo_path = repo_path.resolve()
    config = load_config(repo_path)
    docs_path = (docs_dir or repo_path / config.docs_dir).resolve()
    site_dir = (output_dir or repo_path / config.site_dir).resolve()

    console.print(Panel.fit(f"[bold]Building HTML site[/bold] from {docs_path}", title="repodoc build"))
    output_file = build_site(repo_path, docs_path, site_dir, config)
    console.print(f"[green]Built[/green] {output_file}")


def _print_analysis_summary(analysis) -> None:
    table = Table(title="Repository summary")
    table.add_column("Property", style="cyan")
    table.add_column("Value")
    table.add_row("Project", analysis.name)
    table.add_row("Languages", ", ".join(f"{k} ({v})" for k, v in analysis.languages.items()) or "unknown")
    table.add_row("Frameworks", ", ".join(analysis.frameworks) or "none detected")
    table.add_row("Package managers", ", ".join(analysis.package_managers) or "none detected")
    console.print(table)
