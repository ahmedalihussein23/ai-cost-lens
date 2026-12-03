from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any


def _amount(value: Any, label: str) -> Decimal:
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a valid decimal number") from exc
    if not amount.is_finite() or amount < 0:
        raise ValueError(f"{label} must be finite and non-negative")
    return amount


def _tokens(value: Any, label: str) -> int:
    amount = _amount(value, label)
    if amount != amount.to_integral_value():
        raise ValueError(f"{label} must be a whole number")
    return int(amount)


def calculate(records: list[dict], prices: dict[str, dict]) -> dict:
    """Calculate an offline estimate using only caller-provided usage and rates."""
    if not isinstance(records, list) or not isinstance(prices, dict):
        raise ValueError("usage must be a list and prices must be an object")

    totals: dict[str, dict[str, Any]] = {}
    missing: set[str] = set()
    unpriced_records = 0
    for index, row in enumerate(records):
        if not isinstance(row, dict):
            raise ValueError(f"usage row {index + 1} must be an object")
        model = row.get("model")
        if not isinstance(model, str) or not model.strip():
            model = "<missing>"
        input_tokens = _tokens(row.get("input_tokens", 0), f"row {index + 1} input_tokens")
        output_tokens = _tokens(row.get("output_tokens", 0), f"row {index + 1} output_tokens")
        rate = prices.get(model)
        if not isinstance(rate, dict):
            missing.add(model)
            unpriced_records += 1
            continue
        try:
            input_rate = _amount(rate["input_usd_per_million"], f"{model} input rate")
            output_rate = _amount(rate["output_usd_per_million"], f"{model} output rate")
        except KeyError as exc:
            raise ValueError(f"incomplete pricing for {model}: missing {exc.args[0]}") from exc

        current = totals.setdefault(model, {
            "requests": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "input_cost_usd": Decimal("0"),
            "output_cost_usd": Decimal("0"),
        })
        current["requests"] += 1
        current["input_tokens"] += input_tokens
        current["output_tokens"] += output_tokens
        current["input_cost_usd"] += Decimal(input_tokens) * input_rate / Decimal(1_000_000)
        current["output_cost_usd"] += Decimal(output_tokens) * output_rate / Decimal(1_000_000)

    serialized: dict[str, dict[str, Any]] = {}
    total = Decimal("0")
    for model, row in sorted(totals.items()):
        model_total = row["input_cost_usd"] + row["output_cost_usd"]
        total += model_total
        serialized[model] = {
            "requests": row["requests"],
            "input_tokens": row["input_tokens"],
            "output_tokens": row["output_tokens"],
            "input_cost_usd": str(row["input_cost_usd"].quantize(Decimal("0.000001"))),
            "output_cost_usd": str(row["output_cost_usd"].quantize(Decimal("0.000001"))),
            "total_cost_usd": str(model_total.quantize(Decimal("0.000001"))),
        }
    return {
        "currency": "USD",
        "source_date": prices.get("_metadata", {}).get("as_of") if isinstance(prices.get("_metadata", {}), dict) else None,
        "models": serialized,
        "total_usd": str(total.quantize(Decimal("0.000001"))),
        "unpriced_models": sorted(missing),
        "unpriced_records": unpriced_records,
    }
