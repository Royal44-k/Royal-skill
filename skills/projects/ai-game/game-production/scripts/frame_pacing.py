"""Summarize one continuous, ordered game frame-time capture (UTF-8 CSV)."""

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def positive_number(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError("expected a finite number greater than zero")
    return number


def load_capture(path):
    frames = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        headers = rows.fieldnames or []
        if "frame_ms" not in headers or len(headers) != len(set(headers)):
            raise ValueError("CSV needs unique headers including frame_ms")
        for index, row in enumerate(rows, start=1):
            if None in row or None in row.values():
                raise ValueError(f"record {index}: wrong number of columns")
            try:
                duration = positive_number(row["frame_ms"])
            except ValueError as exc:
                raise ValueError(f"record {index}, frame_ms: {exc}") from exc
            phase = row.get("phase", "").strip()
            if "phase" in row and not phase:
                raise ValueError(f"record {index}: missing phase")
            frames.append((index, duration, phase))
    if not frames:
        raise ValueError("capture contains no frames")
    return frames


def summarize(frames, budget):
    durations = sorted(duration for _, duration, _ in frames)
    count = len(frames)
    over = run = longest = start = longest_start = previous = 0
    for index, duration, _ in frames:
        if duration > budget:
            over += 1
            if run == 0 or index != previous + 1:
                start, run = index, 0
            run += 1
            if run > longest:
                longest, longest_start = run, start
        else:
            run = 0
        previous = index
    worst_index, worst_ms, phase = max(frames, key=lambda frame: frame[1])
    return {
        "frames": count,
        "p95_ms": durations[math.ceil(0.95 * count) - 1],
        "p99_ms": durations[math.ceil(0.99 * count) - 1],
        "worst": {"record": worst_index, "ms": worst_ms, "phase": phase or None},
        "over_budget_frames": over,
        "longest_over_budget_run": {
            "frames": longest,
            "first_record": longest_start or None,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path, help="ordered CSV with frame_ms and optional phase")
    parser.add_argument("--budget-ms", required=True, type=positive_number,
                        help="project's frame-time budget in milliseconds")
    args = parser.parse_args()
    try:
        frames = load_capture(args.capture)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    report = {"budget_ms": args.budget_ms, "overall": summarize(frames, args.budget_ms)}
    by_phase = defaultdict(list)
    for frame in frames:
        if frame[2]:
            by_phase[frame[2]].append(frame)
    if by_phase:
        report["by_phase"] = {name: summarize(group, args.budget_ms)
                              for name, group in by_phase.items()}
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
