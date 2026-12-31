# Shape Intervals

A building-design stress test of residual-CDF recalibration, with an interactive interval review bench.

[Open the review](https://harsh23kashyap.github.io/shape-intervals/) · [Protocol](PROTOCOL.md) · [Findings](FINDINGS.md) · [Reading ledger](SOURCE_READING.md)

Across all ten geometry-holdout splits, held-out CDF recalibration had a **90% mean interval score 18.3338 dataset units higher** than normalized split conformal; lower is better. Seven splits were higher and three lower. Held-out recalibration covered **30.26%** of repeated test appearances in geometry mode, versus **88.54%** under random-row splitting. Conformal covered **70.21%** in geometry mode and also missed the nominal 90% target. These are reused-data, conditional results; no population confidence interval is claimed.

The source is Kuleshov, Fenner and Ermon, [Accurate Uncertainties for Deep Learning Using Calibrated Regression](https://proceedings.mlr.press/v80/kuleshov18a.html), ICML 2018. The paper already states its i.i.d. condition and warns about distribution shift. This audit uses a different dataset, fixed Gaussian-ridge proxy and declared standardized-residual interpolation. It does not reproduce the source model/tables, discover shift as a new issue, or establish a generally better calibrator.

## Dataset and application

[UCI Energy Efficiency](https://doi.org/10.24432/C51307), Tsanas and Xifara 2012, CC BY 4.0. The dataset contains 768 Ecotect-simulated designs. Units are unspecified in the official variable table; all results use dataset units. [Attribution and conversion notice](DATA_ATTRIBUTION.md). Numeric rows are converted from the licensed workbook; no PDFs or paper figures are redistributed.

The review bench exposes all 20 splits, 192 test designs per split, 4 interval arms and 4 levels. Inspect a compactness group, compare each interval with the simulated target and export the case with group membership, notes, controls, hashes and limits. It fits no model in the browser and uploads nothing. Full-split diagnostics and all ten primary differences remain accessible beside the stronger controls. Notes are local; exports let a reviewer carry an inspection record away.

## Verification and reproduction

Python 3.12+ standard library, no model API or GPU. The prospective private protocol/input/code freeze was committed at 2d28358 before fitting; the curated public history starts after the terminal run, not before it. Preserve first outputs.

```sh
python3 authored_checks.py
# For an independent refit, copy the results without the saved receipt.
# Then run: python3 verify.py /path/to/copied-results
python3 validate_release.py
node --check site/app.js
python3 scripts/build_site.py
python3 -m http.server 4717 --directory site
```

`verify.py` writes a new receipt and intentionally rejects overwriting the saved receipt. To recheck it, copy the result files to a new directory excluding `independent-validation.json`, then pass that directory. The checker independently refits all 20 models through Cholesky, checks 15,360 predictions, 61,440 intervals, 320 summaries, 2,400 geometry summaries and 60 CDF curves and the registered primary. `validate_release.py` checks 29 scientific seals and binds all 3,840 public cases to these exact outputs. The workflow validates saved results; it never reruns the model to deploy.

To run a genuinely fresh study, use a **new output directory** with `python3 study.py NEW_DIRECTORY`; it must not replace `first-results`. The inputs and fixed settings remain in FREEZE.json and PROTOCOL.md. Do not treat reproduction as permission to retune after reading results.

Native review covered desktop/phone/tablet, interval/filter/boundary controls, actual JSON/Markdown export readback, notes Undo, large-text overflow repair, missing/corrupt evidence recovery and editor Cancel/rebind. Spoken screen reader, real device/full browser zoom, OS reduced motion, denied storage and comprehensive contrast/performance audits remain untested. No scores are invented. See UI_SPEC.md for design intent.

The own software additions are MIT licensed. The dataset retains CC BY 4.0 and separate attribution. This independent study implies no affiliation or endorsement.
