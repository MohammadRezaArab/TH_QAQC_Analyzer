# Changelog

All notable changes to **TH_QAQC Analyzer** will be documented in this file.

This project follows a simple versioned release structure.

---

## [1.0.0] - 2026-08-10

### Status

Feature-frozen initial stable release.

This version establishes the first complete standalone workflow for:

- Duplicate QA/QC
- CRM Z-score QA/QC
- Censored Data QA Report

Additional v1.0.0 release polish was completed for plot readability, Excel report usability, GUI feedback, and Windows packaging.
---

## Added

### Duplicate QA/QC

- Added wide-format duplicate QA/QC workflow.
- Added support for original / duplicate element pairs using `_DUP` suffix.
- Added Relative Percent Difference, RPD %, calculation.
- Added Relative Standard Deviation, RSD %, calculation.
- Added user-defined RPD limit for Pass / Fail classification.
- Added element-level duplicate summary.
- Added detailed duplicate results table.
- Added censored-value exclusion from numeric duplicate calculations.
- Added Thompson & Howarth plots.
- Added automatic log-log axis layout for Thompson & Howarth plots.
- Added T&H visual zone classification:
  - Inside 90% limit
  - Between 90% and 99% limit
  - Outside 99% limit
- Added marker and color distinction for T&H visual zones.
- Added annotation of selected Outside 99% duplicate pairs.
- Added ranked Mean RPD % plot.
- Added Duplicate Excel report with embedded plots.
- Added Duplicate GUI export workflow with selectable export directory.

---

### CRM Z-score QA/QC

- Added CRM Z-score calculation workflow.
- Added multi-CRM support.
- Added multi-element CRM support.
- Added wide-format CRM data input.
- Added separate CRM reference table input.
- Added CRM summary table.
- Added detailed CRM Z-score results table.
- Added Z-score classification:
  - Acceptable
  - Warning
  - Fail
- Added boundary rule: `|Z| = 3` is classified as Fail.
- Added CRM Z-score plots.
- Added marker and color distinction for CRM statuses.
- Added censored-value exclusion from numeric CRM calculations.
- Added CRM Excel report with embedded plots.
- Added CRM GUI export workflow with selectable export directory.

---

### Censored QA Report

- Added censored value detection workflow.
- Added detection of common censored formats:
  - `<value`
  - `<=value`
  - `>value`
  - `>=value`
  - `ND`
  - `N.D.`
  - `BDL`
  - `below detection`
- Added censored summary table.
- Added censored details table.
- Added censored type classification:
  - Left-censored
  - Right-censored
  - Left-censored / non-detect
- Added censored percent plot.
- Added Censored QA Excel report with embedded plot.
- Added Censored GUI export workflow with selectable export directory.

---

### Reports and Plotting

- Added Excel report export for all three main modules.
- Added embedded PNG plots inside Excel reports.
- Added dedicated plot folders beside exported Excel reports.
- Added report metadata sheets.
- Added report reference sheets.
- Added plot summary sheets.
- Added centralized chart styling in `Reports/chart_style.py`.
- Added shared visual language for:
  - CRM plots
  - Censored plots
  - Relative Error plots
  - Thompson & Howarth plots
- Added adaptive horizontal layouts for Relative Error and Censored Percent plots when many elements are present.
- Added improved Relative Error plot legend explaining acceptable and above-threshold bars.
- Added improved Thompson & Howarth annotation logic to reduce label overlap.
- Added improved CRM Z-score plot layout for large CRM datasets.
- Added full Sample ID / CRM ID labels on CRM plot X-axis.
- Added direct annotations for CRM Warning and Fail points.
- Added CRM legend placement below the plot and above the footer for improved readability.
- Added improved plot spacing to reduce overlap between titles, legends, axis labels, and footers.
- Added Excel sheet reordering so plot sheets appear first in exported reports.
---

### GUI

- Added PySide6 desktop GUI.
- Added three main tabs:
  - Duplicate QA/QC
  - CRM Z-score
  - Censored QA Report
- Added file loading workflow.
- Added export directory selection workflow.
- Added report export buttons.
- Added GUI status messages and error handling.
- Added global progress feedback for long-running analysis and export operations.
- Added About tab with application name, version, author, license, and GitHub link.
---

### Documentation

- Added MIT License.
- Added GitHub-ready README.
- Added v1.0.0 feature freeze document.
- Added requirements file.
- Added changelog.

---

### Sample Data

- Added comprehensive synthetic sample datasets for v1.0.0.
- Added Duplicate QA/QC sample data in both CSV and XLSX formats.
- Added CRM sample data and CRM reference data in both CSV and XLSX formats.
- Added Censored QA Report sample data in both CSV and XLSX formats.
- Added sample data README documentation.
- Added sample data generator script.
- Included demonstration cases for:
  - Duplicate Pass and Fail results
  - CRM Acceptable, Warning, and Fail results
  - CRM boundary Fail case where |Z| = 3
  - Left-censored values
  - Right-censored values
  - Non-detect values
  - Multiple elements for plot and report demonstration
- Added CRM stress-test data generator for validating large CRM plots and Warning / Fail annotations.
---

### Tests

- Added tests for censored detector.
- Added tests for data loader.
- Added tests for Duplicate QA/QC core.
- Added tests for Duplicate plots.
- Added tests for Duplicate report with embedded plots.
- Added tests for CRM Z-score core.
- Added tests for CRM plots.
- Added tests for CRM report with embedded plots.
- Added tests for Censored report with embedded plot.
- Added visual stress testing workflow for CRM plots with large synthetic datasets.
- Confirmed Duplicate, CRM, and Censored report tests after release polish updates.

---

## Censored Data Policy

In v1.0.0, censored values are:

- Flagged
- Reported
- Excluded from numeric QA/QC calculations that require exact values

Censored values are not:

- Physically deleted
- Replaced
- Corrected
- Estimated
- Imputed

The following methods are intentionally not included in v1.0.0:

- ROS replacement
- AROS replacement
- MLE censored-data estimation
- Half detection limit substitution
- 3/4 detection limit substitution

---

## Not Included in v1.0.0

The following features are intentionally excluded from this release:

- Batch processing of multiple files
- GIS integration
- QGIS plugin version
- Cloud processing
- Database connection
- User-defined plot themes
- Advanced statistical outlier testing
- Automatic interpretation of QA/QC results
- Automatic correction or replacement of censored values

---

## Technical Notes

- Main GUI framework: PySide6
- Main data libraries: pandas, numpy
- Plotting library: matplotlib
- Excel export: openpyxl
- Intended packaging mode: PyInstaller onedir
- Target platform: Windows desktop
- Windows onedir build was validated using Python 3.10.11 and PyInstaller.
- Generated build folders and release artifacts are excluded from Git tracking.
---

## License

MIT License

Copyright (c) 2026 Mohammad Reza Arab
