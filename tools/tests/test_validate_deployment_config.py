import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_deployment_config import validate_repo  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
COPIED = [
    "compose.yaml",
    "helm/banking/Chart.yaml",
    "helm/banking/values.yaml",
    "helm/banking/values.schema.json",
    "helm/banking/environments/dev.yaml",
    "helm/banking/environments/stage.yaml",
    "helm/banking/environments/uat.yaml",
    "helm/banking/environments/prod.yaml",
    "apps/Account.Api/Dockerfile",
    "apps/Payment.Api/Dockerfile",
    "docs/deployment/monitoring/grafana-dashboard.json",
]


class ValidateDeploymentConfigTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for relative in COPIED:
            dest = self.root / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO_ROOT / relative, dest)

    def tearDown(self):
        self.tmp.cleanup()

    def test_real_config_passes(self):
        self.assertEqual(validate_repo(self.root), [])
        self.assertEqual(validate_repo(REPO_ROOT), [])

    def test_ingress_enabled_by_default_is_flagged(self):
        path = self.root / "helm/banking/values.yaml"
        text = path.read_text()
        path.write_text(text.replace("ingress:\n  enabled: false",
                                     "ingress:\n  enabled: true", 1))
        errors = validate_repo(self.root)
        self.assertTrue(any("ingress.enabled" in e for e in errors), errors)

    def test_missing_environment_file_is_flagged(self):
        (self.root / "helm/banking/environments/prod.yaml").unlink()
        errors = validate_repo(self.root)
        self.assertTrue(any("prod.yaml" in e for e in errors), errors)

    def test_invalid_json_is_flagged(self):
        (self.root / "helm/banking/values.schema.json").write_text("{not json")
        errors = validate_repo(self.root)
        self.assertTrue(any("invalid JSON" in e for e in errors), errors)

    def test_latest_base_image_is_flagged(self):
        path = self.root / "apps/Account.Api/Dockerfile"
        path.write_text("FROM example.invalid/runtime:latest\n")
        errors = validate_repo(self.root)
        self.assertTrue(any(":latest" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
