from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Union

from .config import RepoDocConfig, is_excluded


@dataclass
class FunctionDoc:
    name: str
    signature: str
    docstring: str
    returns: Optional[str]
    lineno: int
    decorators: list[str] = field(default_factory=list)


@dataclass
class ClassDoc:
    name: str
    docstring: str
    lineno: int
    bases: list[str] = field(default_factory=list)
    methods: list[FunctionDoc] = field(default_factory=list)


@dataclass
class ModuleDoc:
    path: Path
    module_name: str
    docstring: str
    classes: list[ClassDoc] = field(default_factory=list)
    functions: list[FunctionDoc] = field(default_factory=list)


def scan_python_api(repo_path: Path, config: RepoDocConfig) -> list[ModuleDoc]:
    modules: list[ModuleDoc] = []
    for path in sorted(repo_path.rglob("*.py")):
        if is_excluded(path, repo_path, config):
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (SyntaxError, UnicodeDecodeError):
            continue
        modules.append(_module_doc(repo_path, path, tree))
    return modules


def _module_doc(repo_path: Path, path: Path, tree: ast.Module) -> ModuleDoc:
    classes: list[ClassDoc] = []
    functions: list[FunctionDoc] = []

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            methods = [_function_doc(child) for child in node.body if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))]
            classes.append(ClassDoc(
                name=node.name,
                docstring=ast.get_docstring(node) or "",
                lineno=node.lineno,
                bases=[_unparse(base) for base in node.bases],
                methods=methods,
            ))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(_function_doc(node))

    return ModuleDoc(
        path=path.relative_to(repo_path),
        module_name=_module_name(repo_path, path),
        docstring=ast.get_docstring(tree) or "",
        classes=classes,
        functions=functions,
    )


def _function_doc(node: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> FunctionDoc:
    prefix = "async " if isinstance(node, ast.AsyncFunctionDef) else ""
    return FunctionDoc(
        name=node.name,
        signature=f"{prefix}{node.name}{_signature(node.args)}",
        docstring=ast.get_docstring(node) or "",
        returns=_unparse(node.returns) if node.returns else None,
        lineno=node.lineno,
        decorators=[_unparse(decorator) for decorator in node.decorator_list],
    )


def _signature(args: ast.arguments) -> str:
    parts: list[str] = []
    defaults = [None] * (len(args.args) - len(args.defaults)) + list(args.defaults)
    for arg, default in zip(args.args, defaults):
        parts.append(_format_arg(arg, default))
    if args.vararg:
        parts.append("*" + _format_arg(args.vararg, None))
    elif args.kwonlyargs:
        parts.append("*")
    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        parts.append(_format_arg(arg, default))
    if args.kwarg:
        parts.append("**" + _format_arg(args.kwarg, None))
    return f"({', '.join(parts)})"


def _format_arg(arg: ast.arg, default: Optional[ast.expr]) -> str:
    rendered = arg.arg
    if arg.annotation:
        rendered += f": {_unparse(arg.annotation)}"
    if default:
        rendered += f" = {_unparse(default)}"
    return rendered


def _module_name(repo_path: Path, path: Path) -> str:
    rel = path.relative_to(repo_path).with_suffix("")
    parts = list(rel.parts)
    if parts and parts[0] == "src":
        parts = parts[1:]
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts) or path.stem


def _unparse(node: ast.AST) -> str:
    try:
        return ast.unparse(node)
    except Exception:
        return "..."
