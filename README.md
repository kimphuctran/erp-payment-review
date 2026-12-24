# ERP Payment Review

**English** · [Français](README.fr.md) · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran · 2026**

Research implementation and interactive simulator for *When Should an ERP
Payment Review List Change? Human Verification, Supplier Continuity and the
Value of Revising Cyber-Risk Decisions*.

The tool allocates additional human verification slots after mandatory
controls. It compares an incumbent list against feasible revisions. A joint
change is recommended only when a model-based lower bound on the expected
gain is positive under the specified shared uncertainty budget. Review capacity,
replacement limits and protection of critical suppliers are enforced.

## Interface preview

Screenshot of the running simulator with the default synthetic batch.

![ERP review-list comparison, uncertainty budget and conditional gain](docs/images/payment-review.png)

## Interactive simulation

Open `index.html` in a modern browser, or serve this directory with
`python -m http.server 8000`. The app uses a 48-record synthetic batch with
eight review slots, and permits changes to the uncertainty budget, replacement
limit and assumed verification response. No network service is required.

The initial example replaces records 11 and 16 with 24 and 38:
the nominal gain is €549.36, uncertainty allowance €452.52 and conditional
lower bound €96.84. No single replacement passes at the same uncertainty budget.
The critical-supplier count stays at one. These are illustrative model values,
not measured savings.

## Research code

```bash
python -m pip install -r requirements.txt
python verify.py
python reproduce.py
```

`verify.py` compares the optimization with exhaustive enumeration on small
instances. `reproduce.py` regenerates the synthetic study and paired contrasts;
it is much more computationally expensive than the browser case.

- `experiment.py`: synthetic risk, independent fitting/calibration, decision
  rules and evaluation.
- `feedback.py`: verification-response estimation experiment.
- `figures.py`: figures from generated CSV data.
- `js/model.js`: browser-side decision rule.
- `js/example.js`: synthetic demonstration data.

```bash
node tests/model.test.js
```

The Python exhaustive checks and the browser-side numerical example have been
executed independently. No production ERP integration, payment approval,
bank identifier or real transaction data is included. The lower bound is
conditional on the stated uncertainty set; it is not an unconditional guarantee.

[Explore the separate study on pooled audits](pooled-audits/README.md).
