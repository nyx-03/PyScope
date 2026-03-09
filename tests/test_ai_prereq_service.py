import unittest
from unittest.mock import patch

from pyscope.ai.prereq_service import OllamaPrereqService


class FakeClient:
    def __init__(self, available: bool, models: list[str]):
        self._available = available
        self._models = models

    def is_available(self) -> bool:
        return self._available

    def list_models(self) -> list[str]:
        return self._models


class TestOllamaPrereqService(unittest.TestCase):
    @patch("shutil.which", return_value=None)
    def test_not_installed(self, _):
        service = OllamaPrereqService(FakeClient(False, []), ["qwen2.5-coder"])
        status = service.check_status()
        self.assertFalse(status.installed)
        self.assertFalse(status.reachable)

    @patch("shutil.which", return_value="/usr/local/bin/ollama")
    def test_not_reachable(self, _):
        service = OllamaPrereqService(FakeClient(False, []), ["qwen2.5-coder"])
        status = service.check_status()
        self.assertTrue(status.installed)
        self.assertFalse(status.reachable)

    @patch("shutil.which", return_value="/usr/local/bin/ollama")
    def test_model_missing(self, _):
        service = OllamaPrereqService(FakeClient(True, ["llama3"]), ["qwen2.5-coder"])
        status = service.check_status()
        self.assertTrue(status.reachable)
        self.assertEqual(status.missing_models, ["qwen2.5-coder"])

    @patch("shutil.which", return_value="/usr/local/bin/ollama")
    def test_all_ok(self, _):
        service = OllamaPrereqService(FakeClient(True, ["qwen2.5-coder"]), ["qwen2.5-coder"])
        status = service.check_status()
        self.assertEqual(status.missing_models, [])


if __name__ == "__main__":
    unittest.main()
