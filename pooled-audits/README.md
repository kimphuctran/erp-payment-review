# When should an ERP payment review list change? Evidence from pooled audits and limits on cyber losses

**Kim Phuc Tran** · **Under review**

[Download the interactive interface](https://github.com/kimphuctran/erp-payment-review/raw/refs/heads/master/pooled-audits/index.html) · [Audit results](results/heterogeneity.csv) · [Incident limits](results/guard.csv) · [Data source](SOURCES.csv)

Open the downloaded `index.html` in a browser. The dashboard works offline without a server or Python. It compares the cost of checking a payment with the incident loss that the check can prevent.

![A verification gap can reverse the preferred review decision. The first panel shows the break-even point at 19.49 percentage points. The second compares two policies across simulated scenarios.](gap.svg)

## Explore the decision

1. **One exchange** — Move the slider from −40 to +40 percentage points. The pooled success rate stays at 70%, but the net gain of switching moves from €580 to −€200.
2. **Audit results** — Select a different pair of true group success rates. With equal rates assumed, the same 473 changes have different consequences. Compare the pooled evidence with group-specific audits.
3. **Incident limits** — Set a bound on additional expected incident loss. Switch between generated amounts and a public expenditure series. The two panels use separate currency assumptions.

The first view evaluates an equation directly. The other views read simulation summaries embedded in the HTML. Both result tables can be exported as CSV. All incident labels, review effects, group membership and costs are simulated. The public-amount exercise uses only the month and positive net amount of each included ledger entry.

## Reproduce the study

Use Python 3.12 from this directory. The earlier study at the repository root has its own scripts.

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

The full run regenerates the two simulation designs, sensitivity analyses, paired comparisons, numerical checks and vector figures. Generated tables go to `results/`. The static interface retains the published simulation snapshot until it is refreshed. Run `python refresh_interface.py` after regenerating the CSV files to update the embedded results.

For a shorter numerical check, run `python check_route.py`. The tests compare six optimizer variants with exhaustive enumeration and check the polygon method against linear programming. Run `node interface.test.cjs` to check the standalone interface with no third-party JavaScript dependencies.

## Research files

| File | Purpose |
| --- | --- |
| [route.py](route.py) | Shared verification rates, pooled audit regions and constrained list search |
| [audited.py](audited.py) | Incident tiers, audit sizes and changes in verification effectiveness |
| [heterogeneity.py](heterogeneity.py) | Paired scenarios with identical pooled evidence |
| [guard.py](guard.py) | Security limits, cost structure and capacity |
| [common_tiers.py](common_tiers.py) | Sensitivity to a common incident probability within a risk tier |
| [threshold.py](threshold.py) | Threshold calibration and independent evaluation |
| [contrasts_extra.py](contrasts_extra.py) | Paired differences and break-even audit costs |
| [experiment.py](experiment.py) and [feedback.py](feedback.py) | Continuous-risk benchmark and audit updates |
| [outputs.csv](outputs.csv) | Map between experiments, figures and numerical outputs |

The reported confidence bounds concern conditional means under the stated sampling and stability assumptions. The demonstration does not authorize transactions or connect to an ERP service.
