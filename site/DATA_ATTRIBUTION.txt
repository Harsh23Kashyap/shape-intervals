# Dataset attribution

Athanasios Tsanas and Angeliki Xifara (2012), **Energy Efficiency**, UCI Machine Learning Repository. https://doi.org/10.24432/C51307 . Official dataset page: https://archive.ics.uci.edu/dataset/242/energy+efficiency . Licensed CC BY4.0 as stated on that page: https://creativecommons.org/licenses/by/4.0/ .

The original768records are simulations of building-design parameters, not observed meter readings. The official variable table leaves physical units blank; this project reports dataset units. We converted numeric workbook cells to JSON, retained original Excel row numbers and both target columns, and ignored528pureblank spreadsheet rows. No numeric values were imputed or altered. The study uses HeatingLoad only and introduces declared train/calibration/test splits, models, uncertainty intervals and derived metrics. These additions are independent and imply no source-author endorsement.

Raw/parsed input hashes and acquisition details are in DATA_INTAKE.json. The source paper's PDF and figure images are not redistributed. This notice describes the dataset licence; it does not claim a separate upstream software licence.
