#!/usr/bin/env python3
"""Read-only, standard-library repository inventory. Findings are review hints.

No network, imports from repository, execution of builds, or source snippets in output.
Optional --output writes only the generated report to an explicitly selected path.
"""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

SKIP = {".git", ".codex", ".agents", "node_modules", "target", "dist", "build", ".venv", "venv", "__pycache__", ".next", "coverage"}
EXTENSIONS = {".java", ".xml", ".json", ".ts", ".tsx", ".js", ".jsx", ".vue", ".sql", ".properties", ".yml", ".yaml", ".conf"}
PACKAGES = {"vue", "react", "vite", "typescript", "pinia", "vue-router", "tailwindcss", "axios", "next"}
SIGNALS = [
    ("axios-client", r"\baxios\.create\s*\("),
    ("native-fetch", r"\bfetch\s*\("),
    ("browser-storage", r"\blocalStorage\b"),
    ("sse-path", r"text/event-stream|TEXT_EVENT_STREAM_VALUE|ServerSentEvent|SseEmitter"),
    ("transaction-boundary", r"@Transactional\b"),
    ("scheduled-task", r"@Scheduled\b"),
    ("thread-local-context", r"\bThreadLocal\s*[<(]"),
    ("ai-tool", r"@Tool\b"),
    ("general-digest-review", r'MessageDigest\.getInstance\s*\(\s*"(?:SHA-256|MD5|SHA-1)"'),
    ("credential-config-present", r"(?i)\b(?:password|api[-_.]?key|secret)\s*[=:]"),
    ("test-bypass-review", r"-DskipTests|maven\.test\.skip"),
    ("security-framework", r"spring-boot-starter-security|SecurityFilterChain"),
    ("migration-tool", r"flyway|liquibase"),
    ("container-test", r"testcontainers"),
]
PATTERNS = [(label, re.compile(pattern)) for label, pattern in SIGNALS]


def inside(path, root):
    try:
        return path.resolve().is_relative_to(root)
    except (OSError, RuntimeError):
        return False


def version_only(value):
    # Do not echo arbitrary package URLs, scripts, credentials or property strings.
    return value if isinstance(value, str) and len(value) <= 80 and re.fullmatch(r"[0-9A-Za-z.^~*+<>=| _-]+", value) else "[non-version value omitted]"


def inspect(root, max_files=20000):
    report = {
        "schema_version": 1, "root": str(root), "scanned_files": 0,
        "truncated": False, "skipped_large_or_unreadable": [], "parse_errors": [],
        "dependencies": [], "locked_dependencies": [], "build_files": [],
        "test_files": [], "findings": [],
        "limitations": "Heuristic static inventory; not a security audit. Absence of findings is not proof of safety. Does not infer runtime settings or execute tests. Comments can match. Source values and .env contents are not reported.",
    }
    for directory, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not (Path(directory) / d).is_symlink() and not getattr(Path(directory) / d, "is_junction", lambda: False)() and inside(Path(directory) / d, root))
        for name in sorted(names):
            path = Path(directory) / name
            if name.startswith(".env") or path.is_symlink() or not inside(path, root):
                continue
            if path.suffix not in EXTENSIONS and name not in {"Dockerfile", "Dockerfile.vercel"}:
                continue
            if report["scanned_files"] >= max_files:
                report["truncated"] = True
                return report
            relative = path.relative_to(root).as_posix()
            try:
                if path.stat().st_size > 2_000_000:
                    report["skipped_large_or_unreadable"].append(relative)
                    continue
                content = path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                report["skipped_large_or_unreadable"].append(relative)
                continue
            report["scanned_files"] += 1
            if name in {"pom.xml", "package.json", "Dockerfile", "Dockerfile.vercel", "vercel.json"}:
                report["build_files"].append(relative)
            if "/src/test/" in "/" + relative or re.search(r"\.(?:spec|test)\.[jt]sx?$", name):
                report["test_files"].append(relative)
            if name in {"package.json", "package-lock.json"}:
                try:
                    package = json.loads(content)
                    if not isinstance(package, dict):
                        raise ValueError("invalid package root")
                    if name == "package.json":
                        for group in ("dependencies", "devDependencies"):
                            data = package.get(group, {})
                            if not isinstance(data, dict):
                                raise ValueError("invalid dependencies")
                            for key in sorted(PACKAGES & data.keys()):
                                report["dependencies"].append({"path": relative, "name": key, "version": version_only(data[key])})
                    else:
                        data = package.get("packages", {})
                        if not isinstance(data, dict):
                            raise ValueError("invalid lock packages")
                        for key in sorted(PACKAGES):
                            item = data.get("node_modules/" + key, {})
                            if isinstance(item, dict) and "version" in item:
                                report["locked_dependencies"].append({"path": relative, "name": key, "version": version_only(item["version"])})
                except (ValueError, TypeError):
                    report["parse_errors"].append(relative)
            elif name == "pom.xml":
                try:
                    xml = ET.fromstring(content)
                    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
                    for query, label in [("m:parent/m:version", "parent-version"), ("m:properties/m:java.version", "java.version"), ("m:properties/m:spring-ai.version", "spring-ai.version")]:
                        element = xml.find(query, ns)
                        if element is not None and element.text:
                            report["dependencies"].append({"path": relative, "name": label, "version": version_only(element.text.strip())})
                except ET.ParseError:
                    report["parse_errors"].append(relative)
            for line_number, line in enumerate(content.splitlines(), 1):
                for label, pattern in PATTERNS:
                    if pattern.search(line):
                        report["findings"].append({"path": relative, "line": line_number, "signal": label})
                if path.suffix == ".sql" and re.search(r"\b(?:DELETE\s+FROM|TRUNCATE|DROP\s+(?:TABLE|DATABASE))\b", line, re.I):
                    report["findings"].append({"path": relative, "line": line_number, "signal": "destructive-sql"})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path)
    parser.add_argument("--max-files", type=int, default=20000)
    parser.add_argument("--output", type=Path, help="optional explicit generated JSON report path (outside scanned repository)")
    args = parser.parse_args()
    root = args.repository.resolve()
    if not root.is_dir():
        parser.error("repository must be an existing directory")
    if args.max_files < 1:
        parser.error("--max-files must be positive")
    if args.output and inside(args.output, root):
        parser.error("--output must be outside the scanned repository")
    payload = json.dumps(inspect(root, args.max_files), ensure_ascii=False, indent=2)
    if args.output:
        try:
            # Refuse silent replacement of a pre-existing user file.
            with args.output.open("x", encoding="utf-8") as output:
                output.write(payload + "\n")
        except OSError as error:
            parser.error(f"cannot create output report: {error.strerror or type(error).__name__}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(payload)


if __name__ == "__main__":
    main()
