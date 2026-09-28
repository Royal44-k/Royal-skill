"""Behavior tests for the bundled, offline-only utilities."""
import copy
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

import audit_assets
import unit_economics

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "assets/examples/unit-economics-demo.json"


class EconomicsTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_demo_contribution_and_break_even(self):
        result = unit_economics.calculate(self.data)
        self.assertEqual(result["variable_cost_per_order"], "550.00")
        self.assertEqual(result["contribution_before_cac"], "210.00")
        self.assertEqual(result["contribution_after_cac"], "120.00")
        self.assertEqual(result["break_even_orders"], 1000)

    def test_nonpositive_contribution_is_not_break_even(self):
        for cac in (210, 211):
            with self.subTest(cac=cac):
                self.data["cac_per_order"] = cac
                result = unit_economics.calculate(self.data)
                self.assertIsNone(result["break_even_orders"])
                self.assertEqual(result["status"], "not_viable_on_first_order")

    def test_fractional_break_even_rounds_up(self):
        self.data["fixed_launch_cost"] = 121
        self.assertEqual(unit_economics.calculate(self.data)["break_even_orders"], 2)

    def test_zero_revenue_has_no_margin_ratio(self):
        self.data["expected_net_revenue_per_order"] = 0
        self.assertIsNone(unit_economics.calculate(self.data)["contribution_margin_after_cac_pct"])

    def test_rejects_missing_and_unknown_costs(self):
        for change in ("missing", "unknown"):
            value = copy.deepcopy(self.data)
            if change == "missing":
                del value["costs_per_order"]["channel"]
            else:
                value["costs_per_order"]["chanell"] = 9
            with self.subTest(change=change), self.assertRaises(ValueError):
                unit_economics.calculate(value)

    def test_rejects_negative_nonfinite_boolean_or_nonnumber(self):
        for bad in (-1, float("nan"), float("inf"), True, "bad", None):
            value = copy.deepcopy(self.data)
            value["cac_per_order"] = bad
            with self.subTest(value=bad), self.assertRaises(ValueError):
                unit_economics.calculate(value)

    def test_rejects_unknown_schema_and_misspelled_fields(self):
        self.data["schema_version"] = 2
        with self.assertRaises(ValueError):
            unit_economics.calculate(self.data)
        self.data["schema_version"] = 1
        self.data["net_revenue"] = 999
        with self.assertRaises(ValueError):
            unit_economics.calculate(self.data)

    def test_cli_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "result.json"
            output.write_text("keep me", encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "scripts/unit_economics.py"),
                                     str(EXAMPLE), "--output", str(output)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "keep me")


class AssetTests(unittest.TestCase):
    def test_hashes_and_duplicate_groups_without_modifying_files(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "a.txt").write_bytes(b"abc")
            (root / "b.txt").write_bytes(b"abc")
            report = audit_assets.audit(root)
            self.assertEqual(report["file_count"], 2)
            self.assertEqual(report["files"][0]["sha256"],
                             "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
            self.assertEqual(report["duplicate_groups"], [["a.txt", "b.txt"]])
            self.assertEqual((root / "a.txt").read_bytes(), b"abc")

    def test_empty_and_invalid_image_are_flagged(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "empty.txt").touch()
            (root / "bad.png").write_bytes(b"not png")
            report = audit_assets.audit(root)
            self.assertFalse(report["inventory_ok"])
            self.assertEqual(len(report["issues"]), 2)

    def test_header_dimensions_not_full_decode(self):
        png_header = b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", 640, 480)
        self.assertEqual(audit_assets.image_dimensions(png_header), ("png", 640, 480))
        self.assertEqual(audit_assets.image_dimensions(b"GIF89a" + struct.pack("<HH", 2, 3)),
                         ("gif", 2, 3))
        self.assertIsNone(audit_assets.image_dimensions(b"short"))

    def test_jpeg_dimensions_and_truncated_segment(self):
        header = b"\xff\xd8\xff\xc0\x00\x08\x08\x01\xe0\x02\x80\x00"
        self.assertEqual(audit_assets.image_dimensions(header), ("jpeg", 640, 480))
        self.assertIsNone(audit_assets.image_dimensions(header[:-2]))

    def test_excludes_dependency_and_git_folders(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / ".git").mkdir()
            (root / ".git" / "secret").write_bytes(b"x")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "dependency").write_bytes(b"x")
            (root / "real.png").write_bytes(b"bad")
            self.assertEqual(audit_assets.audit(root)["file_count"], 1)

    def test_rejects_missing_root(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                audit_assets.audit(Path(folder) / "missing")

    def test_does_not_follow_symlinks_when_supported(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            root = base / "assets"
            root.mkdir()
            (base / "private").write_bytes(b"do not read")
            try:
                (root / "link").symlink_to(base / "private")
            except OSError:
                self.skipTest("OS does not permit creating a symlink")
            result = audit_assets.audit(root)
            self.assertEqual(result["file_count"], 0)
            self.assertTrue(result["skipped"])

    def test_cli_refuses_report_inside_audited_root(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "a.txt").write_bytes(b"abc")
            output = root / "manifest.json"
            result = subprocess.run([sys.executable, str(ROOT / "scripts/audit_assets.py"),
                                     str(root), "--output", str(output)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
