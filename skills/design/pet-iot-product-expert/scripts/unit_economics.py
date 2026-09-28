#!/usr/bin/env python3
"""Offline first-order contribution model. No tax or market assumptions are inferred."""
import argparse
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP
import json
from pathlib import Path
import re
import sys

COST_FIELDS = {
    "hardware_packaging", "fulfillment", "payment", "channel",
    "returns_handling", "warranty_reserve", "support", "cloud_reserve",
}
FIELDS = {
    "schema_version", "scenario", "currency", "expected_net_revenue_per_order",
    "costs_per_order", "cac_per_order", "fixed_launch_cost",
}


def amount(value, field):
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{field} must be a finite non-negative number")
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field} must be a finite non-negative number") from None
    if not number.is_finite() or number < 0 or number > Decimal("1e15"):
        raise ValueError(f"{field} must be between 0 and 1e15")
    return number


def money(value):
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def calculate(data):
    if not isinstance(data, dict) or set(data) != FIELDS:
        raise ValueError("Input must contain exactly the documented schema fields")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("Only schema_version 1 is supported")
    if not isinstance(data["scenario"], str) or not data["scenario"].strip():
        raise ValueError("scenario must be a non-empty label")
    if not isinstance(data["currency"], str) or not re.fullmatch(r"[A-Z]{3}", data["currency"]):
        raise ValueError("currency must be a three-letter uppercase currency code")
    costs = data["costs_per_order"]
    if not isinstance(costs, dict) or set(costs) != COST_FIELDS:
        raise ValueError("costs_per_order must contain all eight documented cost fields, no extras")
    revenue = amount(data["expected_net_revenue_per_order"], "expected_net_revenue_per_order")
    total = sum((amount(value, field) for field, value in costs.items()), Decimal(0))
    cac = amount(data["cac_per_order"], "cac_per_order")
    fixed = amount(data["fixed_launch_cost"], "fixed_launch_cost")
    before, after = revenue - total, revenue - total - cac
    return {
        "schema_version": 1,
        "scenario": data["scenario"],
        "currency": data["currency"],
        "expected_net_revenue_per_order": money(revenue),
        "variable_cost_per_order": money(total),
        "contribution_before_cac": money(before),
        "contribution_after_cac": money(after),
        "contribution_margin_after_cac_pct": money(after / revenue * 100) if revenue else None,
        "break_even_orders": int((fixed / after).to_integral_value(rounding=ROUND_CEILING)) if after > 0 else None,
        "status": "positive_first_order_contribution" if after > 0 else "not_viable_on_first_order",
        "limitations": [
            "Decision model, not audited accounts or a forecast.",
            "Net revenue must already reflect the chosen tax, refund and cancellation treatment.",
            "Do not count refunded revenue or recovered stock twice.",
            "Excludes timing, financing, inventory cash flow and subscription cohorts.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON input following the bundled example")
    parser.add_argument("--output", type=Path, help="New JSON file; never overwrites")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"), parse_float=Decimal)
        result = json.dumps(calculate(data), ensure_ascii=False, indent=2) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(result)
        else:
            print(result, end="")
        return 0
    except (OSError, ValueError, InvalidOperation) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
