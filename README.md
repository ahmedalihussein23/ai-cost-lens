# AI Cost Lens

An offline Python CLI that calculates transparent LLM usage estimates from user-supplied token records and a dated local price sheet. It reports input and output cost separately, preserves exact decimal arithmetic, and flags unpriced models instead of guessing.

## Why this tool

Platforms such as [Langfuse](https://github.com/langfuse/langfuse) and [Helicone](https://github.com/Helicone/helicone) provide broader LLM observability, dashboards, integrations, and cost tracking. AI Cost Lens addresses a smaller offline workflow: calculate and audit a one-time usage export without provider credentials, telemetry upload, a service deployment, or a bundled price catalog. It does not replace those observability platforms; no comparative benchmark is claimed.

## Features

- Deterministic cost calculation from explicit per-million input/output rates.
- Decimal arithmetic with validation of finite, non-negative rates and whole token counts.
- Per-model request, token, input-cost, output-cost, and total-cost breakdown.
- Explicit list of models and records without a supplied price.
- Carries the local price sheet's `as_of` metadata into the report.
- No provider calls, automatic pricing updates, API keys, or network activity.

## Install

Requires Python 3.11 or newer.

```bash
git clone https://github.com/ahmedalihussein23/ai-cost-lens.git
cd ai-cost-lens
python -m pip install .
```

## Run the example

```bash
ai-cost-lens examples/usage.json examples/prices.json
```

The sample rates are illustrative. Replace them with rates checked against the provider's official pricing page and update `_metadata.as_of` before using the result for budget decisions. The tool does not fetch or independently verify rates.

Usage records are JSON objects with a `model`, `input_tokens`, and `output_tokens`. The price file maps each model to `input_usd_per_million` and `output_usd_per_million` decimal values. Unknown model prices appear in `unpriced_models` and are excluded from the total rather than being estimated.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests cover arithmetic and per-model breakdown, missing prices, invalid and fractional token counts, incomplete rates, malformed data containers, and empty input.

## Limits and privacy

- Estimates depend entirely on the supplied price sheet and usage export; they are not provider invoices.
- Taxes, discounts, cached-token tiers, image/audio billing, and provider-specific pricing rules are not implemented.
- Input JSON files are read locally and are not uploaded by this program. Protect the files and avoid placing credentials in usage exports.
- No performance comparison against observability services has been run.

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## License

MIT. See [LICENSE](LICENSE).
