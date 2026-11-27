import ast
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[2] / "app"


def _collect_imports(directory: Path) -> dict[str, set[str]]:
    imports_by_file: dict[str, set[str]] = {}
    for file_path in sorted(directory.rglob("*.py")):
        tree = ast.parse(file_path.read_text(encoding="utf-8"))
        found: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    found.add(alias.name)
            elif isinstance(node, ast.ImportFrom) and node.module:
                found.add(node.module)
        imports_by_file[str(file_path.relative_to(APP_ROOT))] = found
    return imports_by_file


def test_domain_layer_has_no_external_framework_or_outer_layer_imports() -> None:
    forbidden_prefixes = (
        "fastapi",
        "starlette",
        "uvicorn",
        "pydantic",
        "sqlalchemy",
        "psycopg",
        "alembic",
        "torch",
        "torchvision",
        "sklearn",
        "cv2",
        "PIL",
        "numpy",
        "pandas",
        "app.application",
        "app.infrastructure",
        "app.presentation",
    )
    imports_by_file = _collect_imports(APP_ROOT / "domain")
    for rel_path, imported in imports_by_file.items():
        violations = [
            mod
            for mod in imported
            if any(mod == prefix or mod.startswith(f"{prefix}.") for prefix in forbidden_prefixes)
        ]
        assert not violations, f"Clean Architecture violation in {rel_path}: {violations}"


def test_application_layer_does_not_depend_on_infrastructure_or_presentation() -> None:
    forbidden_prefixes = (
        "fastapi",
        "starlette",
        "uvicorn",
        "sqlalchemy",
        "psycopg",
        "alembic",
        "torch",
        "torchvision",
        "cv2",
        "PIL",
        "app.infrastructure",
        "app.presentation",
    )
    imports_by_file = _collect_imports(APP_ROOT / "application")
    for rel_path, imported in imports_by_file.items():
        violations = [
            mod
            for mod in imported
            if any(mod == prefix or mod.startswith(f"{prefix}.") for prefix in forbidden_prefixes)
        ]
        assert not violations, f"Clean Architecture violation in {rel_path}: {violations}"
