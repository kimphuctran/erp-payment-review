# When should an ERP payment review list change? Evidence from pooled audits and limits on cyber losses

**English** · [Français](README.fr.md) · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran** · **Under review**

[Download the interactive dashboard](https://github.com/kimphuctran/erp-payment-review/raw/refs/heads/master/pooled-audits/index.html) · [Model results](results/score_limits.csv) · [Paired comparison](results/score_paired.csv) · [Audit results](results/heterogeneity.csv) · [Incident limits](results/guard.csv)

A treasury team has already assigned eight review slots to 48 payments. Would it be worth transferring a slot to another payment? The dashboard separates the cost of a review from the expected incident loss it prevents. A switch can save money while exposing the firm to a larger loss from fraud.

Open the downloaded `index.html` in a browser. All four views work offline. Select a model, vary the success gap, or change the allowed increase in expected incident loss. The simulator cannot approve a payment.

[![Interactive comparison of six risk models over 4,000 batches. The selected pair bound shows 162 revisions and €20.35 mean gain per batch.](dashboard.jpg)](https://github.com/kimphuctran/erp-payment-review/raw/refs/heads/master/pooled-audits/index.html)

## Risk models and payment selection

The six methods below all target zero increase in expected incident loss. Each uses the same 4,000 simulated batches in 40 independent replications. The last two methods use the same correctly specified logistic model.

| Method | Revised lists | Higher expected incident loss | Higher total expected cost | Mean gain per batch |
| --- | ---: | ---: | ---: | ---: |
| Five bands | 1,097 | 477 | 368 | €37.47 |
| Ten bands | 107 | 25 | 20 | €8.14 |
| Twenty bands | 1 | 0 | 0 | €0.19 |
| Omitted interaction | 0 | 0 | 0 | €0.00 |
| Individual bounds | 17 | 0 | 0 | €2.75 |
| Pair bound | 162 | 0 | 0 | €20.35 |

The five-band policy increases expected incident loss in 477 of its 1,097 revisions (43.5%). The optimizer adds payments with lower risk than their band averages and removes payments with higher risk. Finer bands leave fewer observations for estimation.

For a proposed exchange, both payments depend on the same fitted parameters. The pair bound uses this shared error to evaluate their risk ratio. It compares all feasible single swaps with the best list found under separate intervals. The paired improvement in mean gain is €17.61 per batch, with a 95% Monte Carlo interval of €9.97 to €25.24. Gains include unchanged batches. No increase in expected incident loss was observed in the 162 revisions. This finding depends on the model and on stable audit conditions.

## Three other views

- **One exchange** holds pooled success at 70%. As the success gap ranges from −40 to +40 percentage points, gain falls from €580 to −€200. With equal success rates the exchange saves €190 overall but increases expected incident loss by €70. Try changing the limit from €0 to €100.
- **Audit results** compares six policies across three group-specific verification scenarios. The same 473 decisions under the equality assumption can produce positive or negative mean gain.
- **Incident limits** compares generated payments with a separate stress test using [219 public payment amounts](SOURCES.csv). All incidents, review processes and outcomes are simulated. The ledger contributes amounts and months only. The euro and pound results refer to different designs.

The audit and incident-limit experiments use 80 independent replications. The dashboard calculates the one-exchange example directly. Its other views use embedded results and allow CSV export.

## Run the experiments

From this directory, use Python 3.12 in a clean environment.

```bash
python -m pip install -r requirements.txt
python reproduce.py
python refresh_interface.py
```

The first command installs the pinned dependencies. The experiments then run locally. The repository includes summary CSVs and the replication-level model comparison. A full run regenerates all 43 result files and six figures. Timings depend on the machine. Run the refresh script to embed any new results in the offline dashboard. The earlier simulator at the repository root remains independent.

For quick checks using the supplied results, run `python check_pair.py` and `node interface.test.cjs`. The latter uses Node.js built-ins. The Python check recomputes the paired difference from 40 replications, evaluates 100,000 risk-ratio inequalities and tests 250 selected swaps at 256 draws each.

| Files | Purpose |
| --- | --- |
| [continuous_limits.py](continuous_limits.py), [check_pair.py](check_pair.py) | Simultaneous likelihood bounds, paired comparisons and numerical tests |
| [route.py](route.py), [check_route.py](check_route.py) | Constrained search and checks against enumeration and linear programming |
| [audited.py](audited.py), [heterogeneity.py](heterogeneity.py), [guard.py](guard.py) | Audit design, group differences and incident limits |
| [common_tiers.py](common_tiers.py), [exact_tier.py](exact_tier.py) | Shared tier risks, rescoring and global optimization |
| [robustness.py](robustness.py), [extended.py](extended.py) | Cost uncertainty, low incidence, pooled audits and coverage |
| [threshold.py](threshold.py), [paired_limits.py](paired_limits.py) | Held-out cutoffs and matched incident limits |
| [matched_timing.py](matched_timing.py), [milp_checks.py](milp_checks.py) | Paired runtime measurements and solver verification |
| [outputs.csv](outputs.csv), [SOURCES.csv](SOURCES.csv) | Map of experiments to outputs and origin of the public amounts |
