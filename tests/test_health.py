import unittest

from pyscope.scanner.health import compute_health


class TestHealthScore(unittest.TestCase):
    def test_basic_score_ranges(self):
        analysis = {
            "has_venv": True,
            "has_requirements": True,
            "has_pyproject": False,
            "has_pipfile": False,
            "has_poetry_lock": False,
            "has_readme": True,
            "has_git": True,
            "has_tests": True,
            "has_dockerfile": False,
            "has_docker_compose": False,
            "file_count": 20,
            "python_file_count": 5,
            "has_env_file": True,
            "has_env_example": False,
        }
        score, status = compute_health(analysis, "projet FastAPI", "main.py", [])
        self.assertGreaterEqual(score, 70)
        self.assertIn(status, {"Bon", "Excellent"})

    def test_anomalies_penalize(self):
        analysis = {
            "has_venv": False,
            "has_requirements": False,
            "has_pyproject": False,
            "has_pipfile": False,
            "has_poetry_lock": False,
            "has_readme": False,
            "has_git": False,
            "has_tests": False,
            "has_dockerfile": False,
            "has_docker_compose": False,
            "file_count": 2,
            "python_file_count": 1,
            "has_env_file": False,
            "has_env_example": False,
        }
        anomalies = [
            {"message": "x", "severity": "high"},
            {"message": "y", "severity": "medium"},
        ]
        score, status = compute_health(analysis, "projet inconnu", None, anomalies)
        self.assertLessEqual(score, 30)
        self.assertIn(status, {"Faible", "À revoir"})


if __name__ == "__main__":
    unittest.main()
