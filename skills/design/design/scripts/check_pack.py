"""Verify Design's local links, module index and pinned files with Python 3.9+."""

import hashlib
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[[^\]\n]+\]\(([^)\n]+)\)")
SHA256 = re.compile(r"`([a-f0-9]{64})`")
SNAPSHOTS = ("anthropic", "anthropic-creative")


def local_targets(document, content):
    for destination in LINK.findall(content):
        url = urlsplit(destination.strip("<>"))
        if not url.scheme and not url.netloc and url.path:
            yield (document.parent / unquote(url.path)).resolve()


def check_snapshot(manifest, errors):
    tracked = set()
    for line in manifest.read_text(encoding="utf-8-sig").splitlines():
        digest = SHA256.search(line)
        if not line.startswith("|") or not digest:
            continue
        path = next(local_targets(manifest, line), None)
        if path is None or not path.is_relative_to(manifest.parent):
            errors.append(f"Invalid manifest entry in {manifest}: {line}")
            continue
        if path in tracked:
            errors.append(f"Duplicate manifest entry: {path}")
        tracked.add(path)
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest[1]:
            errors.append(f"Missing file or changed SHA-256: {path}")
    files = {path for path in manifest.parent.rglob("*") if path.is_file()}
    for extra in sorted(files - tracked - {manifest}):
        errors.append(f"Unlisted snapshot file: {extra}")
    if not tracked:
        errors.append(f"No file hashes in {manifest}")
    return len(tracked)


def main():
    errors = []
    entry = ROOT / "SKILL.md"
    modules = sorted((ROOT / "modules").glob("*.md"))
    manifests = [ROOT / "upstream" / name / "SNAPSHOT.md" for name in SNAPSHOTS]
    required = [entry, ROOT / "agents/openai.yaml", ROOT / "EVALS.md", *manifests]
    missing = [path for path in required if not path.is_file()]
    if missing:
        sys.exit("Missing required files: " + ", ".join(map(str, missing)))

    routed = set(local_targets(entry, entry.read_text(encoding="utf-8-sig")))
    for module in modules:
        if module not in routed:
            errors.append(f"Module missing from the skill entry: {module.name}")
    if not modules:
        errors.append("No design modules found")

    documents = [*ROOT.glob("*.md"), *modules, *manifests]
    for document in documents:
        for path in local_targets(document, document.read_text(encoding="utf-8-sig")):
            if not path.is_relative_to(ROOT) or not path.is_file():
                errors.append(f"Invalid local file link in {document.name}: {path}")

    file_count = sum(check_snapshot(manifest, errors) for manifest in manifests)
    if errors:
        sys.exit("\n".join(errors))
    print(f"OK: {len(modules)} routed modules, local file links, {file_count} snapshot hashes.")


if __name__ == "__main__":
    main()
