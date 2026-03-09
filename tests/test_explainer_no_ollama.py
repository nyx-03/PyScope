import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pyscope.ai.explainer import ProjectExplainer


class FakeClient:
    def is_available(self):
        return False

    def has_model(self, model_name: str) -> bool:
        return False

    def generate(self, model_name: str, prompt: str) -> str:
        return ""


class TestExplainerNoOllama(unittest.TestCase):
    def test_explainer_returns_error(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            explainer = ProjectExplainer(FakeClient(), "qwen2.5-coder", enabled=True)
            analysis = {
                "name": "demo",
                "project_type": "script Python",
                "probable_entrypoint": "main.py",
            }
            deps = []
            _, explanation = explainer.generate_explanation(1, root, analysis, deps)
            self.assertIsNotNone(explanation)
            self.assertEqual(explanation.status, "error")
            self.assertIn("Ollama", explanation.error_message)


if __name__ == "__main__":
    unittest.main()
