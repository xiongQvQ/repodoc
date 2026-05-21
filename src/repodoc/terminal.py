try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
except ModuleNotFoundError:  # pragma: no cover - only used without optional runtime deps installed
    class Console:
        def print(self, value: object = "") -> None:
            print(str(value).replace("[bold]", "").replace("[/bold]", "").replace("[green]", "").replace("[/green]", ""))

    class Panel:
        @classmethod
        def fit(cls, value: object, title: str = "") -> str:
            return f"{title}\n{value}" if title else str(value)

    class Table:
        def __init__(self, title: str = "") -> None:
            self.title = title
            self.columns: list[str] = []
            self.rows: list[tuple[str, ...]] = []

        def add_column(self, name: str, **_: object) -> None:
            self.columns.append(name)

        def add_row(self, *values: str) -> None:
            self.rows.append(tuple(values))

        def __str__(self) -> str:
            lines = [self.title] if self.title else []
            if self.columns:
                lines.append(" | ".join(self.columns))
                lines.append(" | ".join("---" for _ in self.columns))
            lines.extend(" | ".join(row) for row in self.rows)
            return "\n".join(lines)
