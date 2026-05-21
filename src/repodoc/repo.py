from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from .config import RepoDocConfig, is_excluded

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - exercised on Python 3.9/3.10
    import tomli as tomllib


LANGUAGE_EXTENSIONS = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".rb": "Ruby",
    ".php": "PHP",
    ".cs": "C#",
    ".cpp": "C++",
    ".c": "C",
    ".h": "C/C++ Header",
    ".swift": "Swift",
    ".kt": "Kotlin",
}

FRAMEWORK_DEPENDENCIES = {
    "django": "Django",
    "flask": "Flask",
    "fastapi": "FastAPI",
    "typer": "Typer",
    "click": "Click",
    "pytest": "pytest",
    "requests": "Requests",
    "rich": "Rich",
    "react": "React",
    "next": "Next.js",
    "vue": "Vue",
    "svelte": "Svelte",
    "express": "Express",
    "nestjs": "NestJS",
}


@dataclass
class RepoAnalysis:
    root: Path
    name: str
    languages: dict[str, int]
    frameworks: list[str]
    package_managers: list[str]
    dependencies: list[str]
    notable_files: list[str]
    top_directories: list[str]
    entry_points: list[str] = field(default_factory=list)


def analyze_repository(repo_path: Path, config: RepoDocConfig) -> RepoAnalysis:
    files = [path for path in repo_path.rglob("*") if path.is_file() and not is_excluded(path, repo_path, config)]
    language_counts = Counter()
    for path in files:
        language = LANGUAGE_EXTENSIONS.get(path.suffix.lower())
        if language:
            language_counts[language] += 1

    dependencies = sorted(_collect_dependencies(repo_path))
    frameworks = sorted({FRAMEWORK_DEPENDENCIES[dep.lower()] for dep in dependencies if dep.lower() in FRAMEWORK_DEPENDENCIES})
    package_managers = _detect_package_managers(repo_path)
    notable_files = [str(path.relative_to(repo_path)) for path in files if path.name in _notable_file_names()]
    top_directories = sorted({path.relative_to(repo_path).parts[0] for path in files if len(path.relative_to(repo_path).parts) > 1})
    entry_points = _detect_entry_points(repo_path)

    return RepoAnalysis(
        root=repo_path,
        name=config.project_name or _project_name(repo_path),
        languages=dict(language_counts.most_common()),
        frameworks=frameworks,
        package_managers=package_managers,
        dependencies=dependencies,
        notable_files=sorted(notable_files),
        top_directories=top_directories,
        entry_points=entry_points,
    )


def _project_name(repo_path: Path) -> str:
    pyproject = repo_path / "pyproject.toml"
    if pyproject.exists():
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
            name = data.get("project", {}).get("name")
            if name:
                return str(name)
        except tomllib.TOMLDecodeError:
            pass
    package = repo_path / "package.json"
    if package.exists():
        try:
            data = json.loads(package.read_text(encoding="utf-8"))
            if data.get("name"):
                return str(data["name"])
        except json.JSONDecodeError:
            pass
    return repo_path.name


def _collect_dependencies(repo_path: Path) -> set[str]:
    deps: set[str] = set()
    pyproject = repo_path / "pyproject.toml"
    if pyproject.exists():
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
            for dep in data.get("project", {}).get("dependencies", []):
                deps.add(_normalize_dependency(dep))
            for group in data.get("project", {}).get("optional-dependencies", {}).values():
                for dep in group:
                    deps.add(_normalize_dependency(dep))
        except tomllib.TOMLDecodeError:
            pass
    requirements = repo_path / "requirements.txt"
    if requirements.exists():
        for line in requirements.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                deps.add(_normalize_dependency(line))
    package = repo_path / "package.json"
    if package.exists():
        try:
            data = json.loads(package.read_text(encoding="utf-8"))
            for section in ("dependencies", "devDependencies"):
                deps.update(data.get(section, {}).keys())
        except json.JSONDecodeError:
            pass
    return {dep for dep in deps if dep}


def _normalize_dependency(value: str) -> str:
    for marker in ("[", "=", "<", ">", "~", "!", ";"):
        value = value.split(marker, 1)[0]
    return value.strip()


def _detect_package_managers(repo_path: Path) -> list[str]:
    markers = {
        "pyproject.toml": "Python packaging",
        "requirements.txt": "pip requirements",
        "setup.py": "setuptools",
        "package.json": "npm",
        "pnpm-lock.yaml": "pnpm",
        "yarn.lock": "Yarn",
        "Cargo.toml": "Cargo",
        "go.mod": "Go modules",
    }
    return [label for file_name, label in markers.items() if (repo_path / file_name).exists()]


def _detect_entry_points(repo_path: Path) -> list[str]:
    candidates = ["src", "app", "main.py", "manage.py", "server.js", "index.js", "package.json"]
    return [candidate for candidate in candidates if (repo_path / candidate).exists()]


def _notable_file_names() -> set[str]:
    return {
        "pyproject.toml",
        "setup.py",
        "requirements.txt",
        "package.json",
        "Dockerfile",
        "docker-compose.yml",
        "Makefile",
        "README.md",
        ".repodoc.yml",
    }
