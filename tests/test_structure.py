"""Smoke test: folder, file, and syntax (does not run Spark)."""
from pathlib import Path
import ast
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]

class TestStructure(unittest.TestCase):
    def test_required_paths(self):
        for path in ["README.md", "LICENSE", "requirements.txt", ".gitignore", "config", "data/README.md", "data/sample", "src", "notebooks", "scripts", "tests", "results", "docs"]:
            self.assertTrue((ROOT / path).exists(), path)

    def test_python_syntax(self):
        for folder in ["src", "scripts"]:
            for p in (ROOT / folder).rglob("*.py"):
                ast.parse(p.read_text(encoding="utf-8"), filename=str(p))

    def test_clean_notebook(self):
        notebooks = list((ROOT / "notebooks").glob("*.ipynb"))
        self.assertTrue(notebooks)
        for p in notebooks:
            data = json.loads(p.read_text(encoding="utf-8"))
            for cell in data["cells"]:
                if cell["cell_type"] == "code":
                    self.assertFalse(cell["outputs"])
                    self.assertIsNone(cell["execution_count"])

if __name__ == "__main__":
    unittest.main()
