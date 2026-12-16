# Stefano Ermon — source intake and reading

Official Stanford CS profile and personal site inspected2026-12-16. Official heading and personal current description say Associate Professor; official body retains older Assistant wording. Preserve that conflict without inventing recruitment/advising availability. No Ermon fullname/surname match in original294 owner/sheet-contacted identities or prior182campaign entries. No Gmail consulted.

Read all687layoutlines of Kuleshov, Fenner and Ermon, Accurate Uncertainties for Deep Learning Using Calibrated Regression, ICML2018/PMLR80:2796–2804. Reading ranges1–145,146–280,281–420,421–555,556–687 include all references and EOF. Nine physicalpages. Visually inspected Figures1–6, Tables1–2 and Algorithm1 on physicalpages1/2/3/4/6/7. PaperPDF/figureimages stay private. No supplement is linked on the inspected PMLRarticlepage; do not infer none exists elsewhere.

The source already:
- Requires enough i.i.d. data for its stated asymptotic calibration argument; distribution shift is explicitly a limitation in Discussion. Our group-holdout audit does not discover that limitation or disprove the paper.
- Defines calibration through forecast quantiles/CDFs, not per-case correctness; calibration and sharpness must both be inspected.
- Recommends a separate calibration set or cross-fold approach, while its reported experiments recalibrated using training data and reported no significant overfit. Comparing those choices is not a new held-out-calibration idea or proof authors were wrong.
- Gives Section3.4 feature recalibration with standardized residuals (y−mu)/sigma for non-probabilistic forecasters. This can support an independent empirical residual-CDF implementation with fully declared interpolation/tail rules.
- Evaluates Bayesian ridge and dropout/ensemble systems on eight named UCI datasets, depth, grocery forecasting and simulated inventory control. Energy Efficiency is not among Table1's eight datasets. A building-design extension must not be called an exact table reproduction or a source-model/code reproduction.

Focused paper-title/GitHub search found student tutorials, not an identified author implementation. None was copied/executed; not proof no author code exists. Our implementation will be independent and will retain source attribution.

Official UCI Energy Efficiency page inspected:768simulated designs from12building shapes,8features,heating/cooling targets,no missing values,CCBY4.0. Units column is blank; do not invent kWh or real meter observations. Citation Tsanas/Xifara2012,DOI10.24432/C51307. RawZIP/XLSX and parsed hashes in DATA_INTAKE.json. The numeric acquisition ignored528pureblank spreadsheet rows, retained all768numericrows/originalExcelindices/bothoutcomes without imputation. Relativecompactnesshas12distinctvalues,64rowseach. Schema inspection is before model/calibration outcomes.
