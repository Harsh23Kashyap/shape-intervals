# Shape Intervals — prospective geometry-holdout interval audit

Freeze this protocol, independent implementation/checkers, dataset/split hashes and authored fixtures before any fit on the released UCI dataset. Reading the paper and inspecting source schema/groups precedes this study; no model/calibration outcome has been computed.

## Source and contribution

Kuleshov, Fenner and Ermon, Accurate Uncertainties for Deep Learning Using Calibrated Regression, ICML2018. All9pages/687layoutlines,6figures,2tablesandAlgorithm1read. The source already warns about distribution shift, distinguishes calibration from sharpness, and recommends held-out calibration. Its reported experiments reused training data for recalibration and reported no significant overfit. We neither claim those ideas as new nor allege the paper is wrong.

Independently implement the standardized-residual feature CDF option in Section3.4. The extension is a controlled building-geometry split audit, strong conformal control and an interval-review application. It is not an exact source neural/empirical-Bayes model/table reproduction, new calibration theorem or state-of-the-art predictor. No identified author code was acquired/executed; student tutorials were not used.

## Fixed licensed data and splits

Use all768numeric UCI Energy Efficiency records (Tsanas/Xifara2012,DOI10.24432/C51307,CCBY4.0), parsed/hash-bound in DATA_INTAKE/data.json. They are Ecotect-simulated designs, not observed buildings or meter readings. Units are blank in source metadata; use dataset units. OnlyHeatingLoad(Y1)is target;CoolingLoad unused. Pureblank528spreadsheet rows were excluded during schema intake; independent standard-libraryXMLcheckmatchedall7680numericcells. No imputation or outcome filtering.

Immutable SPLITS.json: seeds20261216..20261225, row andgeometry modes,448train/128calibration/192test each. Rowmode uses Random(seed) over allindices. Geometry uses Random(seed XOR0xC0712018) over12sortedRelativeCompactnessgroups,7/2/3groupsassignedtrain/calibration/test; eachgroup64rows. This is a geometry proxy, not recovered household identity. No seed or group is replaced after outcomes. All20split results remain visible. Seeds reuse this fixed dataset; no populationconfidenceinterval or independent-split pvalue is asserted.

## Base model

Fixed15-column Gaussian ridge predictive proxy: intercept,6continuousfeatures(X1..X5,X7)standardizedusingtrainingpopulationmean/std, Orientation(X6)one-hot3/4/5with2baseline, GlazingDistribution(X8)one-hot1..5with0baseline. L2penalty1onall15coefficients. CenterYbytrainingmean. A=X'X+I; beta=A^-1X'(Y−mean). Plug-in noisevariance=max(trainSSE/(448−15),1e−8). Predict mean=trainingYmean+v'beta; sigma=sqrt(noisevariance*(1+v'A^-1v)). This is a declared proxy, not a true posterior guarantee or source empirical-Bayes fit. No hyperparameter search. Save all training statistics, coefficient/covariance/noise values and predictions. Keep negative means/bounds; no test-truth-based clipping.

## Four interval arms

1.RawGaussian: mean±standardnormalcentralquantiles×sigma.
2.TrainingCDF: empiricalCDFoftrainingstandardizedresiduals(Y−mean)/sigma.
3.HeldoutCDF: same residualCDF fitted only on128calibrationrecords.
4.Normalizedsplitconformal: calibration absolute standardizedresiduals; symmetric±q with k=ceil((n+1)*coverage), computed by integerarithmetic. The usual exchangeability conditions do not automatically hold under geometry holdout or deterministic simulation designs, so no finite-samplecoverageguarantee is asserted here.

ResidualCDF is defined on sorted unique scores z with inclusive empiricalCDFvalues #<=z/n. Between knots, interpolate linearly in residual-feature space. Below minimum score, CDF0; atmaximumandabove,CDF1. InverseCDFfor0<p<1clips to minimum score below the first knot’sCDFvalue, interpolateslinearlybetweenremainingranks, andreturnsmaximumatupperedge. Exact ties collapse at their inclusive rank; no jitter. This is the source’s non-probabilistic feature option with explicit interpolation, not identical to interpolation in GaussianCDFspace. All-identical/zero-width cases remain valid observations.

Evaluate centralcoverages50/80/90/95percent. Allarmsuse the same basefit and test cases. References/testtargets do not fit feature statistics, base model, knots or conformalquantiles. Trainingreuse is an explicit comparator, not the recommended deployed practice.

## Primary, diagnostics and complete coverage

Primary: mean across all10geometry-holdouts of paired test mean90percent intervalscore difference,HeldoutCDFminusSplitConformal;lowerisbetter. For centralcoveragec,alpha=1−c:
score=(U−L)+(2/alpha)*max(L−Y,0)+(2/alpha)*max(Y−U,0).
At90percentthepenaltyfactoris20. This is the unweighted intervalscore; do not apply the optionalalpha/2weight. Formula/reference checked at https://epiforecasts.io/scoringutils/reference/interval_score.html, citingGneiting/Raftery2007. Save every split’s difference and sign; no survivalmean, parameterchange or favorablecohortreplacement.

Secondary: all20fits×4arms×4levels=61440testintervals,coverage/meanwidth/meanscore/pergeometrycounts; sharedpointRMSE. One-sidedCDFcalibrationcurvesatp=.1.. .9andEquation9sum-squaredfrequencyerror forRawGaussian/TrainingCDF/HeldoutCDFonly. SplitConformaldefinesintervals here,notafullCDF;do not fabricate itsone-sidedcurve. Report per-mode means and allsplit/group values. Repeatedrows acrosssplits remain visiblydependent. A nominal90percentintervalisnotanindividualdesign’sestimatedcorrectnessprobability.

Require all20fits/3840testdesignappearances/61440finiteorderedintervals. Anyfitfailure,missingrecord,nonfinitevalue or badintervalinvalidatesfullprimary. Preserve firstfailures;noautorerun,subsettingorchangedconfiguration. Do not claim a generallybettercalibrator if the strongcontrol or width/coverage tradeoff erases the apparentbenefit.

## Pre-execution and independent checks

Before source fits: authoredridge/CDFtie/inverse/conformalrank/intervalscoreknowncases, independentCholeskyversusGaussJordan fitting/predictions, splitdisjointness/resourcefixtures, independentterminalverifier and arithmetic corruptionfixture. Freeze inGit. Then runonce to a new outputdirectory; save fitinputs/predictions/knots/intervals/summary and filehashes before inspectingclaims.

Independentverifier may read rawnumericdata/splitsandmustrefitviaCholeskywithoutimportingmodel.py; verify predictions, calibrations, everyinterval/score/coverage/groupaggregate, fullprimary and frozenhashes. A tamperedbutrehashedintervalmustfail. No scientificoutcome filtering to pass tests. Fresh same-code runs, if later requested, are clearly separate and cannot replace first outputs.

## Application and limits

Review saved simulateddesign intervals, actual benchmarktarget, groupmembershipandcalibration/width tradeoffs; source-bound SVGschematics/charts and useful note/exportworkflow. No invented physicalunits, engineeringcertification, householdprediction, realmeterclaim, clinicaldecision, sourcepaperSOTAclaim, or arbitrary slider producing fabricated accuracy. Runtimeuses saved evidence and is independentlybound to results; no sourcePDF/figureredistribution. UI/native/responsive/recovery/export/CI/artifact/hostedproof before published_verified. No Gmail/outreach.
