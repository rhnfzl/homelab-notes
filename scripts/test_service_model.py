import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ServiceModelTest(unittest.TestCase):
    def setUp(self):
        fixture = TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        self.root = Path(fixture.name)
        for directory in ("catalogue", "docs/diagrams", "reference", "scripts"):
            (self.root / directory).mkdir(parents=True, exist_ok=True)
        for source in (
            "catalogue/README.md",
            "docs/architecture.md",
            "reference/services.json",
            "scripts/service_model.py",
        ):
            shutil.copyfile(ROOT / source, self.root / source)
        shutil.copytree(
            ROOT / "docs/diagrams", self.root / "docs/diagrams", dirs_exist_ok=True
        )

    def check(self):
        return subprocess.run(
            [sys.executable, self.root / "scripts/service_model.py", "--check"],
            capture_output=True,
            text=True,
        )

    def test_catalogue_row_cannot_disappear_silently(self):
        baseline = self.check()
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        path = self.root / "catalogue/README.md"
        lines = path.read_text().splitlines(keepends=True)
        path.write_text(
            "".join(line for line in lines if not line.startswith("| Uptime Kuma |"))
        )
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("catalogue/README.md is stale", result.stderr)

    def test_diagram_rejects_missing_service(self):
        path = self.root / "reference/services.json"
        model = json.loads(path.read_text())
        model["views"]["energy-flow"]["nodes"]["grafana"] = "missing-service"
        path.write_text(json.dumps(model))
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unknown entity missing-service", result.stderr)

    def test_preview_cannot_change_without_an_export_receipt(self):
        path = self.root / "docs/diagrams/energy-flow-dark.png"
        path.write_bytes(path.read_bytes() + b"changed")
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("docs/diagrams/previews.json is stale", result.stderr)

    def test_scene_and_model_must_agree_on_arrow_direction(self):
        path = self.root / "reference/services.json"
        model = json.loads(path.read_text())
        model["views"]["energy-flow"]["arrows"]["writes"].reverse()
        path.write_text(json.dumps(model))
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("arrow writes points to a different box", result.stderr)
