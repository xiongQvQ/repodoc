# repodoc

`repodoc` is a Python CLI tool that generates practical documentation from an existing code repository. It scans the real file tree, detects common languages and frameworks, extracts Python docstrings and type hints, and builds a single-file HTML documentation site.

## Install

From this repository:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

For runtime-only installation:

```bash
pip install -e .
```

## Commands

Generate starter repository docs:

```bash
repodoc init
```

This writes:

- `README.md`
- `ARCHITECTURE.md`
- `CONTRIBUTING.md`

Scan Python source files and generate API documentation:

```bash
repodoc scan
```

By default this writes `docs/API.md`. It extracts:

- module docstrings
- class docstrings and base classes
- function and method docstrings
- type hints
- default values
- return annotations
- decorators

Build a single HTML documentation site:

```bash
repodoc build
```

By default this writes `site/index.html` from the generated markdown docs.

## Examples

Run against the current repository:

```bash
repodoc init
repodoc scan
repodoc build
open site/index.html
```

Run against another repository:

```bash
repodoc init --repo /path/to/project
repodoc scan --repo /path/to/project --output /path/to/project/docs
repodoc build --repo /path/to/project
```

Write generated starter docs somewhere else:

```bash
repodoc init --output /tmp/repodoc-preview
```

## Configuration

Create `.repodoc.yml` in the repository root:

```yaml
docs_dir: docs
site_dir: site
project_name: My Project
exclude:
  - .git
  - .venv
  - node_modules
  - dist
  - build
  - site
```

## Language and Framework Detection

`repodoc init` detects languages from file extensions and frameworks from common dependency metadata:

- Python: `pyproject.toml`, `requirements.txt`, `setup.py`
- Node.js: `package.json`, lockfiles
- Other common languages by source extension

Detected dependencies such as `django`, `flask`, `fastapi`, `click`, `rich`, `react`, `next`, `vue`, and `express` are summarized in generated docs.

## Development

Run tests:

```bash
pytest
```

Run the CLI without installing:

```bash
python -m repodoc --help
```

The package is configured in `pyproject.toml`, with a small `setup.py` shim so editable installs work with common Python tooling.
