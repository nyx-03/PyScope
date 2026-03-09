import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pyscope.scanner.analyzer import analyze_project
from pyscope.scanner.project_classifier import classify_project


class TestProjectClassifier(unittest.TestCase):
    def test_detect_django_structure(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manage.py").write_text("print('x')")
            (root / "settings.py").write_text("SECRET_KEY='x'")
            (root / "urls.py").write_text("from django.urls import path")
            analysis = analyze_project(root)
            project_type, entry = classify_project(root, analysis)
            self.assertEqual(project_type, "projet Django")
            self.assertEqual(entry, "manage.py")

    def test_detect_fastapi(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.py").write_text("from fastapi import FastAPI\napp = FastAPI()")
            analysis = analyze_project(root)
            project_type, _ = classify_project(root, analysis)
            self.assertEqual(project_type, "projet FastAPI")

    def test_detect_data_project(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "notebooks").mkdir()
            (root / "analysis.py").write_text("import pandas as pd")
            analysis = analyze_project(root)
            project_type, _ = classify_project(root, analysis)
            self.assertEqual(project_type, "projet data / IA")


if __name__ == "__main__":
    unittest.main()
