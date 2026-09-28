"""Synthetic fixture tests; never execute a repository or use real credentials."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("inspect_project.py")


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def put(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def scan(self, *args):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPT), str(self.root), *args],
            capture_output=True, text=True, encoding="utf-8", check=True,
        )
        return json.loads(result.stdout)

    def test_empty_is_not_safe_certification(self):
        report = self.scan()
        self.assertEqual(report["findings"], [])
        self.assertIn("not a security audit", report["limitations"])

    def test_transports_and_destructive_seed_are_separate_signals(self):
        self.put("frontend/src/http.ts", "const api = axios.create({baseURL:'/api'});\nfetch('/api/chat');")
        self.put("database/seed.sql", "DELETE FROM sleep_record WHERE user_id IN (1, 2);")
        report = self.scan()
        signals = {x["signal"] for x in report["findings"]}
        self.assertTrue({"axios-client", "native-fetch", "destructive-sql"} <= signals)
        self.assertTrue(all("line" in x and "path" in x for x in report["findings"]))

    def test_never_echo_source_secret_or_read_env(self):
        self.put("backend/.env", "API_KEY=SYNTHETIC_SECRET_DO_NOT_ECHO")
        self.put("backend/src/main/resources/application.properties", "spring.datasource.password=SYNTHETIC_SECRET_DO_NOT_ECHO")
        self.put("backend/src/Auth.java", 'String x = "SYNTHETIC_SECRET_DO_NOT_ECHO"; MessageDigest.getInstance("SHA-256");')
        output = json.dumps(self.scan())
        self.assertNotIn("SYNTHETIC_SECRET_DO_NOT_ECHO", output)
        self.assertIn("credential-config-present", output)
        self.assertIn("general-digest-review", output)

    def test_dependencies_and_lock_versions_are_distinct(self):
        self.put("frontend/package.json", json.dumps({"dependencies": {"vue": "^3.5.0"}, "scripts": {"build": "fake --token=SYNTHETIC_SECRET"}}))
        self.put("frontend/package-lock.json", json.dumps({"packages": {"node_modules/vue": {"version": "3.5.9"}}}))
        report = self.scan()
        self.assertEqual(report["dependencies"][0]["version"], "^3.5.0")
        self.assertEqual(report["locked_dependencies"][0]["version"], "3.5.9")
        self.assertNotIn("SYNTHETIC_SECRET", json.dumps(report))

    def test_ignored_directories_and_file_limit(self):
        self.put("node_modules/x/test.ts", "fetch('/ignored')")
        self.put(".git/config", "ignored")
        self.put("src/a.ts", "fetch('/a')")
        self.put("src/b.ts", "fetch('/b')")
        report = self.scan("--max-files", "1")
        self.assertTrue(report["truncated"])
        self.assertEqual(report["scanned_files"], 1)
        self.assertTrue(all("node_modules" not in x["path"] for x in report["findings"]))

    def test_invalid_package_json_is_reported(self):
        self.put("frontend/package.json", "{broken")
        report = self.scan()
        self.assertEqual(report["parse_errors"], ["frontend/package.json"])

    def test_nonexistent_root_fails_cleanly(self):
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root / "missing")], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn(b"Traceback", result.stderr)

    def test_no_writes_to_scanned_repository(self):
        self.put("src/a.java", "@Transactional\nclass Demo {}")
        before = {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.scan()
        after = {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_output_cannot_modify_repository(self):
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root), "--output", str(self.root / "report.json")], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.root / "report.json").exists())

    def test_output_cannot_overwrite_existing_file(self):
        with tempfile.TemporaryDirectory() as destination:
            target = Path(destination) / "report.json"
            target.write_text("KEEP", encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), str(self.root), "--output", str(target)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(target.read_text(encoding="utf-8"), "KEEP")


if __name__ == "__main__":
    unittest.main()
