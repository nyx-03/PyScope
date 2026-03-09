import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pyscope.ai.context_builder import build_explanation_context


class TestExplanationContext(unittest.TestCase):
    def test_context_hash_stable(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("Demo project", encoding="utf-8")
            (root / "main.py").write_text("print('hello')", encoding="utf-8")

            analysis = {
                "name": "demo",
                "project_type": "script Python",
                "probable_entrypoint": "main.py",
                "has_git": False,
                "has_venv": True,
                "has_tests": False,
                "has_requirements": False,
                "has_pyproject": False,
                "has_pipfile": False,
                "has_package_json": False,
                "has_readme": True,
            }
            deps = [{"name": "requests", "raw": "requests==2.0", "source": "requirements.txt"}]

            context1, hash1 = build_explanation_context(root, analysis, deps, max_chars=2000)
            context2, hash2 = build_explanation_context(root, analysis, deps, max_chars=2000)

            self.assertEqual(hash1, hash2)
            self.assertIn("Project name", context1)


if __name__ == "__main__":
    unittest.main()
