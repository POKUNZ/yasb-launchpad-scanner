import ast
from pathlib import Path


def test_all_project_python_files_parse():
    root = Path(__file__).resolve().parents[1]
    sources = [
        path for path in root.rglob("*.py")
        if ".git" not in path.parts and "__pycache__" not in path.parts
    ]
    assert sources
    for source in sources:
        ast.parse(source.read_text(encoding="utf-8-sig"), filename=str(source))
