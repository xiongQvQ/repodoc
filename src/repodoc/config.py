from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class RepoDocConfig:
    docs_dir: str = "docs"
    site_dir: str = "site"
    project_name: Optional[str] = None
    include: list[str] = field(default_factory=list)
    exclude: list[str] = field(default_factory=lambda: [
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        "node_modules",
        "dist",
        "build",
        "site",
    ])


def load_config(repo_path: Path) -> RepoDocConfig:
    config_path = repo_path / ".repodoc.yml"
    config = RepoDocConfig()
    if not config_path.exists():
        return config

    raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        return config

    for key in ("docs_dir", "site_dir", "project_name"):
        if key in raw and raw[key] is not None:
            setattr(config, key, str(raw[key]))
    for key in ("include", "exclude"):
        if key in raw:
            value = raw[key]
            if isinstance(value, list):
                setattr(config, key, [str(item) for item in value])
    return config


def is_excluded(path: Path, repo_path: Path, config: RepoDocConfig) -> bool:
    try:
        rel = path.relative_to(repo_path)
    except ValueError:
        return True
    parts = set(rel.parts)
    for pattern in config.exclude:
        if pattern in parts or rel.match(pattern):
            return True
    return False
