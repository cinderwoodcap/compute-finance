# Compute Finance

A small, reproducible capital markets research project comparing three ways to secure GPU capacity: debt-financed ownership, equipment leasing, and a third-party capacity contract with a minimum purchase obligation.

The question: **how much demand certainty is required to justify locking up capital in compute?**

This is an independent illustrative model, not a representation of any company's actual contracts, pricing or financing. All inputs are hypothetical and in USD.

## Run locally

Python 3.8+; no third-party packages.

```sh
python3 model.py
python3 -m unittest -v
python3 model.py --assumptions examples/assumptions.json --out custom_case
```

The model produces a monthly cash flow schedule, amortization, utilization scenarios and a two-dimensional demand/pricing sensitivity.

## Base case

256 GPUs, 36 months, 70% utilization, $2.50 revenue per utilized GPU-hour, 15% annual effective discount rate.

| Metric | Owned / debt | Equipment lease | Capacity contract |
|---|---:|---:|---:|
| Initial equity | $2.304M | $0 | $0 |
| Monthly revenue | $327k | $327k | $327k |
| Monthly recurring cash flow after debt service | $86k | $50k | $105k |
| Equity cash flow NPV | $981k | $1.462M | $3.060M |
| Cash break-even utilization | 49.9% | 58.4% | 34.0% |
| Base case DSCR | 1.50x | n/a | n/a |
| 35% utilization NPV | -$3.417M | -$2.936M | $137k |

These outcomes reflect the assumed contract terms, not a universal ranking. At full utilization, ownership and leasing produce higher NPV than third-party capacity under these assumptions.

## Model mechanics

- Available GPU-hours = GPU count × hours per month.
- Sold GPU-hours = available hours × utilization.
- Revenue = sold hours × realized price.
- Owned: installed cost is funded with an equity down payment and a fully amortizing fixed-rate loan; operating costs include fixed and variable costs, and equipment is sold at the assumed residual value at maturity.
- Lease: fixed monthly lease payment plus variable operating costs; no residual value or upfront deposit assumed.
- Capacity: payment for the greater of sold GPU-hours or minimum committed hours, at the contracted rate.
- Cash flow = revenue less modeled operating costs and cash debt service, plus terminal asset sale proceeds where applicable.
- DSCR = modeled cash available for debt service / scheduled debt service. Not a covenant-compliant calculation.
- NPV discounts monthly post-debt cash flow, less upfront equity, using the same illustrative discount rate for comparison.
- Cash break-even solves for zero recurring cash flow; it does not imply positive NPV or adequate liquidity.

## Files

- `model.py` — calculations and command-line interface
- `test_model.py` — reconciliation, amortization and scenario tests
- `examples/assumptions.json` — editable inputs
- `examples/scenarios.csv` — utilization sensitivity
- `examples/price_utilization.csv` — pricing × utilization sensitivity
- `examples/*_monthly.csv` — base case cash flow and debt schedule
- `MEMO.md` — investment recommendation and diligence questions

## Limits

This is a simplified pre-tax capacity-level model, not a full company forecast or underwriting recommendation. It excludes ramp timing, downtime, deposits and collateral, working capital, tax, networking, separately metered storage, contractual penalties, refinancing risk and other operating overhead. Lease deposits and guarantees are assumed zero solely for illustration. Contract pricing and owned cost assumptions must be normalized for equivalent GPU type, performance, uptime, support, region and network capabilities before procurement decisions. The output does not account for accounting lease treatment or residual value uncertainty beyond the input assumption.

Built as an independent research prototype with AI-assisted development.
