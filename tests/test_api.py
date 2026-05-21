from pathlib import Path

from repodoc.api import scan_python_api
from repodoc.config import RepoDocConfig


def test_scan_python_api_extracts_docstrings_and_type_hints(tmp_path: Path) -> None:
    module = tmp_path / "sample.py"
    module.write_text(
        '''"""Sample module."""

def add(left: int, right: int = 1) -> int:
    """Add two numbers."""
    return left + right

class Greeter:
    """Greeting helper."""

    def hello(self, name: str) -> str:
        """Return a greeting."""
        return f"Hi {name}"
''',
        encoding="utf-8",
    )

    modules = scan_python_api(tmp_path, RepoDocConfig())

    assert len(modules) == 1
    assert modules[0].docstring == "Sample module."
    assert modules[0].functions[0].signature == "add(left: int, right: int = 1)"
    assert modules[0].functions[0].returns == "int"
    assert modules[0].classes[0].methods[0].signature == "hello(self, name: str)"
