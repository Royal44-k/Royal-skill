#!/usr/bin/env python3
"""Read-only asset inventory with hashes and PNG/GIF/JPEG header dimensions.

Does not decode images, validate licenses, inspect secrets, or follow reparse points.
"""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import sys

EXCLUDED = {".git", "node_modules", "__pycache__", ".cache"}
IMAGE_EXTENSIONS = {".png": "png", ".gif": "gif", ".jpg": "jpeg", ".jpeg": "jpeg"}


def image_dimensions(header):
    if len(header) >= 24 and header[:8] == b"\x89PNG\r\n\x1a\n" and header[12:16] == b"IHDR":
        width, height = struct.unpack(">II", header[16:24])
        return ("png", width, height) if width and height else None
    if len(header) >= 10 and header[:6] in (b"GIF87a", b"GIF89a"):
        width, height = struct.unpack("<HH", header[6:10])
        return ("gif", width, height) if width and height else None
    if header[:2] == b"\xff\xd8":
        offset = 2
        sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
        while offset + 4 <= len(header):
            if header[offset] != 0xFF:
                return None
            while offset < len(header) and header[offset] == 0xFF:
                offset += 1
            if offset >= len(header):
                return None
            marker = header[offset]
            offset += 1
            if marker in (0xD9, 0xDA):
                return None
            if marker == 0x01 or 0xD0 <= marker <= 0xD8:
                continue
            if offset + 2 > len(header):
                return None
            length = struct.unpack(">H", header[offset:offset + 2])[0]
            if length < 2 or offset + length > len(header):
                return None
            if marker in sof and length >= 8:
                height, width = struct.unpack(">HH", header[offset + 3:offset + 7])
                return ("jpeg", width, height) if width and height else None
            offset += length
    return None


def is_link(path):
    info = path.lstat()
    return path.is_symlink() or bool(getattr(info, "st_file_attributes", 0) &
                                     getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def audit(folder):
    folder = Path(folder).absolute()
    if not folder.is_dir() or is_link(folder):
        raise ValueError("Asset root must be an existing directory, not a symlink/reparse point")
    root = folder.resolve()
    files, skipped, issues = [], [], []
    hashes = defaultdict(list)
    scan_errors = []
    for current, dirs, names in os.walk(root, followlinks=False, onerror=scan_errors.append):
        current = Path(current)
        safe_dirs = []
        for name in sorted(dirs):
            path = current / name
            relative = path.relative_to(root).as_posix()
            try:
                if name in EXCLUDED or is_link(path):
                    skipped.append(relative)
                else:
                    safe_dirs.append(name)
            except OSError:
                issues.append({"path": relative, "reason": "directory_unreadable"})
        dirs[:] = safe_dirs
        for name in sorted(names):
            path = current / name
            relative = path.relative_to(root).as_posix()
            try:
                if is_link(path) or not path.is_file():
                    skipped.append(relative)
                    continue
                if not path.resolve().is_relative_to(root):
                    skipped.append(relative)
                    continue
                digest, size = hashlib.sha256(), 0
                with path.open("rb") as stream:
                    header = stream.read(65536)
                    digest.update(header)
                    size += len(header)
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(chunk)
                        size += len(chunk)
                dimensions = image_dimensions(header)
                record = {"path": relative, "bytes": size, "sha256": digest.hexdigest(),
                          "extension": path.suffix.lower(), "image_header": None}
                if dimensions:
                    record["image_header"] = {"format": dimensions[0], "width": dimensions[1], "height": dimensions[2]}
                if size == 0:
                    issues.append({"path": relative, "reason": "empty_file"})
                expected = IMAGE_EXTENSIONS.get(path.suffix.lower())
                if expected and (not dimensions or dimensions[0] != expected):
                    issues.append({"path": relative, "reason": "image_header_unreadable_or_extension_mismatch"})
                files.append(record)
                hashes[record["sha256"]].append(relative)
            except OSError:
                issues.append({"path": relative, "reason": "file_unreadable"})
    for error in scan_errors:
        error_path = Path(error.filename) if error.filename else root
        relative = error_path.relative_to(root).as_posix() if error_path.is_relative_to(root) else "unknown"
        issues.append({"path": relative, "reason": "directory_scan_error"})
    files.sort(key=lambda item: item["path"])
    return {
        "schema_version": 1,
        "root_name": root.name,
        "file_count": len(files),
        "total_bytes": sum(item["bytes"] for item in files),
        "inventory_ok": not issues,
        "files": files,
        "duplicate_groups": sorted(sorted(paths) for paths in hashes.values() if len(paths) > 1),
        "skipped": sorted(skipped),
        "issues": issues,
        "limitations": ["Header inspection only, not full image decoding.",
                        "No copyright, licensing or secret-data assessment.",
                        "Symlinks/reparse points and dependency/cache directories are skipped.",
                        "Inventory is not an atomic snapshot; audit a quiescent source."],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--output", type=Path, help="New JSON file outside the scanned root; never overwrites")
    args = parser.parse_args()
    try:
        if args.output and args.output.resolve().is_relative_to(args.root.resolve()):
            raise ValueError("Output must be outside the audited root to avoid self-inclusion")
        report = audit(args.root)
        result = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(result)
        else:
            print(result, end="")
        return 0 if report["inventory_ok"] else 1
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
