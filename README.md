# TH_QAQC Analyzer

**TH_QAQC Analyzer** is a lightweight desktop tool for practical laboratory QA/QC reporting in geochemical exploration datasets.

It provides three main QA/QC workflows:

1. Duplicate QA/QC
2. CRM Z-score QA/QC
3. Censored Data QA Report

The tool is designed for exploration geologists, geochemists, and QA/QC reviewers who need transparent, repeatable, and report-ready quality-control outputs without manually rebuilding the same Excel plots over and over again like civilization has learned nothing.

---

## Current Status

**Target release:** v1.0.0  
**Status:** Feature frozen  
**License:** MIT

Version 1.0.0 is focused on a stable standalone desktop workflow.  
No additional statistical methods or major new features are planned before the v1.0.0 release.

---

## Main Features

### Duplicate QA/QC

- Wide-format duplicate input support
- Original / duplicate element pair detection using `_DUP` suffix
- Relative Percent Difference, RPD %
- Relative Standard Deviation, RSD %
- User-defined RPD pass/fail limit
- Element-level duplicate summary
- Censored value exclusion from numeric calculations
- Thompson & Howarth plots
- Automatic log-log axis layout for T&H plots
- T&H visual zone classification:
  - Inside 90% limit
  - Between 90% and 99% limit
  - Outside 99% limit
- Ranked Mean RPD % plot
- Excel report with embedded plots

---

### CRM Z-score QA/QC

- Multi-CRM support
- Multi-element support
- Wide-format CRM input support
- Separate CRM reference table
- Z-score calculation
- CRM status classification:
  - Acceptable
  - Warning
  - Fail
- CRM Z-score plots
- Excel report with embedded plots
- Censored value exclusion from numeric calculations

---

### Censored QA Report

- Detects common censored value formats
- Reports censored counts and percentages by element
- Reports detailed censored cells
- Classifies common censored value types:
  - Left-censored
  - Right-censored
  - Non-detect
- Censored percent plot
- Excel report with embedded plot

---

## Censored Data Policy

In v1.0.0, censored values are:

- Flagged
- Reported
- Excluded from numeric QA/QC calculations that require exact values

Censored values are **not**:

- Deleted from the original dataset
- Replaced
- Corrected
- Estimated
- Imputed

No ROS, AROS, MLE, half detection limit, or 3/4 detection limit replacement is included in v1.0.0.

This conservative approach keeps the original laboratory values visible and avoids undocumented numeric substitution.

---

## Supported Censored Value Examples

The tool detects values such as:

```text
<0.01
<=0.01
>10000
>=10000
ND
N.D.
BDL
below detection
Input Formats

The tool supports:

.csv
.xlsx

Legacy .xls files should be converted to .xlsx or .csv before use.

Input Data Structure
1. Duplicate QA/QC Input

Duplicate data must be provided in wide format.

Example:

Sample_ID,Duplicate_ID,Au,Au_DUP,Cu,Cu_DUP,Zn,Zn_DUP
S001,D001,0.12,0.13,120,125,45,47
S002,D002,0.20,0.18,150,160,50,52

Required columns:

Sample_ID
Duplicate_ID
Element columns
Matching duplicate columns with _DUP suffix

Example element pairs:

Au / Au_DUP
Cu / Cu_DUP
Zn / Zn_DUP
2. CRM Data Input

CRM sample data must be provided in wide format.

Example:

Sample_ID,CRM_ID,Au,Cu,Zn
CRM_RUN_001,OREAS_45,0.52,120,85
CRM_RUN_002,OREAS_45,0.49,118,88

Required columns:

Sample_ID
CRM_ID
Element columns
3. CRM Reference Input

CRM reference data must contain certified values and standard deviations.

Example:

CRM_ID,Element,Certified_Value,Standard_Deviation
OREAS_45,Au,0.50,0.03
OREAS_45,Cu,120,5
OREAS_45,Zn,90,4

Required columns:

CRM_ID
Element
Certified_Value
Standard_Deviation
Calculations
Duplicate RPD %
RPD % = |Original - Duplicate| / ((Original + Duplicate) / 2) * 100

Duplicate status:

RPD <= limit  → Pass
RPD > limit   → Fail

Default RPD limit:

20%
CRM Z-score
Z = (Measured Value - Certified Value) / Standard Deviation

CRM classification:

|Z| <= 2       → Acceptable
2 < |Z| < 3    → Warning
|Z| >= 3       → Fail

Boundary rule:

|Z| = 3 is classified as Fail
Thompson & Howarth Plots

The Duplicate module creates Thompson & Howarth plots using:

X-axis = Mean of original and duplicate values
Y-axis = Absolute difference between original and duplicate values

The plots use log-log scaling and automatic axis layout.

The automatic axis layout is one of the key features of the tool because it reduces manual formatting work when preparing duplicate precision plots for technical reports.

Outputs

Each module exports an Excel report.

Reports may include:

Summary sheets
Detailed result sheets
Censored summary sheets
Plot summary sheets
Metadata sheets
References sheets
Embedded plot sheets

Plots are also exported as PNG files in a dedicated plot folder beside the Excel report.

Example:

Duplicate_QAQC_Report.xlsx
Duplicate_QAQC_Report_plots/
Project Structure
TH_QAQC_Analyzer/
│
├── main.py
├── requirements.txt
├── LICENSE
├── README.md
│
├── Core/
│   ├── censored_detector.py
│   ├── crm_zscore.py
│   ├── data_loader.py
│   └── duplicate_qaqc.py
│
├── GUI/
│   └── main_window.py
│
├── Reports/
│   ├── chart_style.py
│   ├── censored_report.py
│   ├── crm_plot.py
│   ├── crm_report.py
│   ├── duplicate_plot.py
│   ├── duplicate_report.py
│   └── relative_error_plot.py
│
├── Sample_Data/
│
├── Tests/
│
├── Docs/
│   └── v1_0_0_feature_freeze.md
│
└── Outputs/
Installation From Source
1. Create and activate a Python environment

Example using an existing environment:

D:\my_envs\geo_env\Scripts\Activate.ps1

Or create a new environment using your preferred Python workflow.

2. Install dependencies
pip install -r requirements.txt

Main dependencies:

PySide6
pandas
numpy
matplotlib
openpyxl
3. Run the application
python main.py
Running Tests

From the project root:

python -m Tests.test_censored_detector
python -m Tests.test_data_loader
python -m Tests.test_duplicate_qaqc
python -m Tests.test_duplicate_plot
python -m Tests.test_relative_error_plot
python -m Tests.test_duplicate_report_with_plots
python -m Tests.test_crm_zscore
python -m Tests.test_crm_plot
python -m Tests.test_crm_report_with_plots
python -m Tests.test_censored_report
Building a Standalone EXE

The project is intended to be packaged as a Windows standalone desktop application.

If build_onedir.bat is available, run:

.\build_onedir.bat

The expected build mode is PyInstaller onedir, which is generally more reliable for PySide6 desktop applications than onefile.

Documentation

Additional documentation:

Docs/v1_0_0_feature_freeze.md

This file defines the frozen scope of v1.0.0, including included features, excluded features, and the censored-data policy.

Limitations in v1.0.0

The following features are intentionally excluded from v1.0.0:

ROS replacement
AROS replacement
MLE censored-data estimation
Half detection limit substitution
3/4 detection limit substitution
Automatic correction of censored values
Automatic deletion of rows from the original dataset
Advanced statistical outlier testing
Batch processing of multiple files
Database connection
GIS integration
QGIS plugin version
Cloud processing
User-defined plot themes
Automatic interpretation of QA/QC results
Development Philosophy

TH_QAQC Analyzer follows a conservative QA/QC philosophy:

Preserve original data
Flag problematic values
Avoid undocumented numeric substitution
Keep calculations transparent
Keep the geologist in control

The software is a decision-support and reporting tool.
It does not replace professional geological or geochemical judgment.

License

This project is licensed under the MIT License.

Copyright (c) 2026 Mohammad Reza Arab

See the LICENSE file for details.

Author

Mohammad Reza Arab

Exploration geology / geochemical QA/QC / exploration decision-support tools.
