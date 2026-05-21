# API Reference

## `setup`

Path: `setup.py`

## `repodoc`

Path: `src/repodoc/__init__.py`

Repository documentation generator.

## `repodoc.__main__`

Path: `src/repodoc/__main__.py`

## `repodoc.api`

Path: `src/repodoc/api.py`

### Class `FunctionDoc`

Defined at line 12.

### Class `ClassDoc`

Defined at line 22.

### Class `ModuleDoc`

Defined at line 31.

### `scan_python_api(repo_path: Path, config: RepoDocConfig)`

Defined at line 39.

Returns: `list[ModuleDoc]`

### `_module_doc(repo_path: Path, path: Path, tree: ast.Module)`

Defined at line 52.

Returns: `ModuleDoc`

### `_function_doc(node: Union[ast.FunctionDef, ast.AsyncFunctionDef])`

Defined at line 78.

Returns: `FunctionDoc`

### `_signature(args: ast.arguments)`

Defined at line 90.

Returns: `str`

### `_format_arg(arg: ast.arg, default: Optional[ast.expr])`

Defined at line 106.

Returns: `str`

### `_module_name(repo_path: Path, path: Path)`

Defined at line 115.

Returns: `str`

### `_unparse(node: ast.AST)`

Defined at line 125.

Returns: `str`

## `repodoc.cli`

Path: `src/repodoc/cli.py`

### `cli()`

Defined at line 17.

Decorators: `click.group()`, `click.version_option()`

Returns: `None`

Generate practical documentation from a code repository.

### `init(repo_path: Path, output_dir: Optional[Path])`

Defined at line 24.

Decorators: `cli.command()`, `click.option('--repo', 'repo_path', type=click.Path(path_type=Path), default=Path.cwd(), help='Repository path.')`, `click.option('--output', 'output_dir', type=click.Path(path_type=Path), default=None, help='Documentation output directory.')`

Returns: `None`

Generate README.md, ARCHITECTURE.md, and CONTRIBUTING.md.

### `scan(repo_path: Path, output_dir: Optional[Path])`

Defined at line 46.

Decorators: `cli.command()`, `click.option('--repo', 'repo_path', type=click.Path(path_type=Path), default=Path.cwd(), help='Repository path.')`, `click.option('--output', 'output_dir', type=click.Path(path_type=Path), default=None, help='Directory for API markdown.')`

Returns: `None`

Scan Python files and generate API markdown documentation.

### `build(repo_path: Path, docs_dir: Optional[Path], output_dir: Optional[Path])`

Defined at line 70.

Decorators: `cli.command()`, `click.option('--repo', 'repo_path', type=click.Path(path_type=Path), default=Path.cwd(), help='Repository path.')`, `click.option('--docs', 'docs_dir', type=click.Path(path_type=Path), default=None, help='Markdown docs directory.')`, `click.option('--output', 'output_dir', type=click.Path(path_type=Path), default=None, help='HTML site output directory.')`

Returns: `None`

Build a single-file HTML documentation site from markdown docs.

### `_print_analysis_summary(analysis)`

Defined at line 82.

Returns: `None`

## `repodoc.config`

Path: `src/repodoc/config.py`

### Class `RepoDocConfig`

Defined at line 9.

### `load_config(repo_path: Path)`

Defined at line 26.

Returns: `RepoDocConfig`

### `is_excluded(path: Path, repo_path: Path, config: RepoDocConfig)`

Defined at line 47.

Returns: `bool`

## `repodoc.docs`

Path: `src/repodoc/docs.py`

### `write_initial_docs(repo_path: Path, target: Path, analysis: RepoAnalysis, config: RepoDocConfig)`

Defined at line 12.

Returns: `list[Path]`

### `write_api_docs(repo_path: Path, docs_dir: Path, modules: list[ModuleDoc])`

Defined at line 27.

Returns: `Path`

### `build_site(repo_path: Path, docs_dir: Path, site_dir: Path, config: RepoDocConfig)`

Defined at line 34.

Returns: `Path`

### `_markdown_sources(repo_path: Path, docs_dir: Path)`

Defined at line 47.

Returns: `list[Path]`

### `_readme(analysis: RepoAnalysis, config: RepoDocConfig)`

Defined at line 61.

Returns: `str`

### `_architecture(analysis: RepoAnalysis)`

Defined at line 114.

Returns: `str`

### `_contributing(analysis: RepoAnalysis)`

Defined at line 142.

Returns: `str`

### `_api_markdown(modules: list[ModuleDoc])`

Defined at line 174.

Returns: `str`

### `_append_function(lines: list[str], function, heading: str)`

Defined at line 196.

Returns: `None`

### `_bullet_list(values: list[str])`

Defined at line 206.

Returns: `str`

### `_markdown_to_html(markdown: str)`

Defined at line 210.

Returns: `str`

### `_inline_markdown(text: str)`

Defined at line 249.

Returns: `str`

### `_html_document(title: str, body: str)`

Defined at line 254.

Returns: `str`

## `repodoc.repo`

Path: `src/repodoc/repo.py`

### Class `RepoAnalysis`

Defined at line 54.

### `analyze_repository(repo_path: Path, config: RepoDocConfig)`

Defined at line 66.

Returns: `RepoAnalysis`

### `_project_name(repo_path: Path)`

Defined at line 94.

Returns: `str`

### `_collect_dependencies(repo_path: Path)`

Defined at line 115.

Returns: `set[str]`

### `_normalize_dependency(value: str)`

Defined at line 145.

Returns: `str`

### `_detect_package_managers(repo_path: Path)`

Defined at line 151.

Returns: `list[str]`

### `_detect_entry_points(repo_path: Path)`

Defined at line 165.

Returns: `list[str]`

### `_notable_file_names()`

Defined at line 170.

Returns: `set[str]`

## `repodoc.terminal`

Path: `src/repodoc/terminal.py`

## `tests.test_api`

Path: `tests/test_api.py`

### `test_scan_python_api_extracts_docstrings_and_type_hints(tmp_path: Path)`

Defined at line 7.

Returns: `None`

## `tests.test_repo_docs`

Path: `tests/test_repo_docs.py`

### `test_analyze_repository_detects_python_project(tmp_path: Path)`

Defined at line 8.

Returns: `None`

### `test_write_docs_and_build_site(tmp_path: Path)`

Defined at line 28.

Returns: `None`
