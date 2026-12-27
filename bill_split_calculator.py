"""Calculate a shared bill with exact cent rounding and allocation."""
from __future__ import annotations

import argparse
import sys
from decimal import Decimal, DecimalException, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def calculate(subtotal: str, people: int, tax_rate: str = "0", tip_rate: str = "0") -> dict[str, object]:
    if people < 1:
        raise ValueError("people must be at least 1")
    try:
        base = Decimal(subtotal)
        tax_pct = Decimal(tax_rate)
        tip_pct = Decimal(tip_rate)
    except InvalidOperation as exc:
        raise ValueError("amounts and rates must be valid decimal numbers") from exc
    if not all(value.is_finite() for value in (base, tax_pct, tip_pct)):
        raise ValueError("amounts and rates must be finite numbers")
    if base < 0 or tax_pct < 0 or tip_pct < 0:
        raise ValueError("subtotal and rates must not be negative")
    try:
        tax = money(base * tax_pct / Decimal(100))
        tip = money(base * tip_pct / Decimal(100))
        total = money(base) + tax + tip
        total_cents = int(total * 100)
        each, extra = divmod(total_cents, people)
        shares = tuple(Decimal(each + (1 if index < extra else 0)) / 100 for index in range(people))
    except DecimalException as exc:
        raise ValueError("amounts exceed supported decimal precision") from exc
    return {"subtotal": money(base), "tax": tax, "tip": tip, "total": total, "shares": shares}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Split a bill using exact Decimal arithmetic")
    parser.add_argument("subtotal", help="amount before tax and tip")
    parser.add_argument("people", type=int)
    parser.add_argument("--tax-rate", default="0", help="percentage applied to subtotal")
    parser.add_argument("--tip-rate", default="0", help="percentage applied to subtotal")
    args = parser.parse_args(argv)
    try:
        result = calculate(args.subtotal, args.people, args.tax_rate, args.tip_rate)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for field in ("subtotal", "tax", "tip", "total"):
        print(f"{field.capitalize()}: {result[field]:.2f}")
    for number, share in enumerate(result["shares"], 1):
        print(f"Person {number}: {share:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
