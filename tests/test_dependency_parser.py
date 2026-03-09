import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pyscope.scanner.dependency_parser import parse_dependencies


class TestDependencyParser(unittest.TestCase):
    def test_parse_multiple_sources(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "requirements.txt").write_text("requests==2.31\n# comment\n")
            (root / "pyproject.toml").write_text(
                """
[project]
dependencies = ["fastapi>=0.110"]
[tool.poetry.dependencies]
python = ">=3.10"
uvicorn = "^0.29"
"""
            )
            (root / "poetry.lock").write_text(
                """
[[package]]
name = "pydantic"
version = "2.6.1"
"""
            )
            (root / "environment.yml").write_text(
                """
name: test
dependencies:
  - numpy
  - pandas==2.2
"""
            )
            (root / "setup.cfg").write_text(
                """
[options]
install_requires =
    flask
    click==8.1.0
"""
            )
            (root / "package.json").write_text(
                """
{"dependencies": {"react": "18.2.0"}}
"""
            )

            deps = parse_dependencies(root)
            names = {d["name"] for d in deps}
            self.assertIn("requests", names)
            self.assertIn("fastapi", names)
            self.assertIn("uvicorn", names)
            self.assertIn("pydantic", names)
            self.assertIn("numpy", names)
            self.assertIn("flask", names)
            self.assertIn("react", names)


if __name__ == "__main__":
    unittest.main()
