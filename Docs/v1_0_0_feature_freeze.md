# TH_QAQC Analyzer v1.0.0 Feature Freeze

## Status

This document defines the frozen scope of **TH_QAQC Analyzer v1.0.0**.

Version 1.0.0 is focused on practical laboratory QA/QC reporting for geochemical exploration data.  
The goal is to provide a lightweight standalone desktop tool for duplicate QA/QC, CRM QA/QC, and censored data reporting.

No additional analytical methods or major new features should be added to v1.0.0 after this point.  
Only bug fixes, documentation improvements, sample data improvements, packaging fixes, and minor UI text improvements are allowed.

---

## Product Goal

TH_QAQC Analyzer is designed to help exploration geologists and geochemists perform transparent, explainable, and report-ready QA/QC checks on laboratory data.

The software is not intended to replace professional judgment.  
It is a decision-support and reporting tool.

---

## v1.0.0 Included Modules

Version 1.0.0 includes three main modules:

1. Duplicate QA/QC
2. CRM Z-score QA/QC
3. Censored QA Report

---

# 1. Duplicate QA/QC Module

## Purpose

The Duplicate QA/QC module evaluates analytical precision using original and duplicate sample pairs.

It calculates:

- Relative Percent Difference, RPD %
- Relative Standard Deviation, RSD %
- Pass / Fail status based on user-defined RPD limit
- Element-level summary statistics
- Thompson & Howarth plots
- Ranked Mean RPD % plot

---

## Expected Input Format

Duplicate data must be provided in wide format.

Example:


Sample_ID,Duplicate_ID,Au,Au_DUP,Cu,Cu_DUP,Zn,Zn_DUP
S001,D001,0.12,0.13,120,125,45,47
S002,D002,0.20,0.18,150,160,50,52
````

Required columns:

* Sample_ID
* Duplicate_ID
* Element columns
* Matching duplicate columns using the `_DUP` suffix

Example element pairs:


Au / Au_DUP
Cu / Cu_DUP
Zn / Zn_DUP
```

---

## Duplicate Calculations

### Relative Percent Difference, RPD %


RPD % = |Original - Duplicate| / ((Original + Duplicate) / 2) * 100
```

### Relative Standard Deviation, RSD %

For duplicate pairs, RSD is calculated using the two paired measurements.

---

## Duplicate Status Classification

The Duplicate module uses a user-defined RPD limit.

Default:


RPD Limit = 20%
```

Classification:


RPD <= limit  → Pass
RPD > limit   → Fail
```

Excluded pairs are not classified as Pass or Fail.

---

## Thompson & Howarth Plots

The module creates Thompson & Howarth plots for each element.

Plot axes:


X-axis = Mean of original and duplicate values
Y-axis = Absolute difference between original and duplicate values
```

The plot uses log-log scaling and automatic axis layout.

The automatic axis layout is a key feature of v1.0.0.
It is designed to reduce manual formatting work when preparing duplicate precision plots for technical reports.

---

## Thompson & Howarth Visual Zones

The T&H plot visually classifies valid plotted duplicate pairs relative to the 10% precision envelope:


Inside 90% limit          → acceptable visual zone
Between 90% and 99%       → warning visual zone
Outside 99% limit         → critical visual zone
```

This visual classification is separate from the main Duplicate Pass / Fail status.

The main Duplicate Pass / Fail status is still based on the selected RPD limit.

---

## Duplicate Outputs

The Duplicate module exports:

* Duplicate summary table
* Duplicate detailed results
* Censored summary
* Plot summary
* Metadata
* References
* Ranked Mean RPD % plot
* Thompson & Howarth plots

---

# 2. CRM Z-score QA/QC Module

## Purpose

The CRM module evaluates analytical accuracy using Certified Reference Materials.

It calculates Z-scores by comparing measured CRM values against certified reference values.

---

## Expected CRM Data Format

CRM sample data must be provided in wide format.

Example:


Sample_ID,CRM_ID,Au,Cu,Zn
CRM_RUN_001,OREAS_45,0.52,120,85
CRM_RUN_002,OREAS_45,0.49,118,88
```

Required columns:

* Sample_ID
* CRM_ID
* Element columns

---

## Expected CRM Reference Format

The CRM reference table must contain:


CRM_ID,Element,Certified_Value,Standard_Deviation
OREAS_45,Au,0.50,0.03
OREAS_45,Cu,120,5
OREAS_45,Zn,90,4
```

Required columns:

* CRM_ID
* Element
* Certified_Value
* Standard_Deviation

---

## Z-score Calculation


Z = (Measured Value - Certified Value) / Standard Deviation
```

---

## CRM Status Classification

The CRM module uses the following classification:


|Z| <= 2       → Acceptable
2 < |Z| < 3    → Warning
|Z| >= 3       → Fail
```

Boundary rule:


|Z| = 3 is classified as Fail
```

---

## CRM Outputs

The CRM module exports:

* CRM summary table
* CRM Z-score detailed results
* Censored summary
* Plot summary
* Metadata
* References
* CRM Z-score plots

---

# 3. Censored QA Report Module

## Purpose

The Censored QA Report module detects and reports censored values in geochemical data.

It is intended to make censored values visible before numerical QA/QC calculations are performed.

---

## Supported Censored Value Types

The module detects values such as:


<0.01
<=0.01
>10000
>=10000
ND
N.D.
BDL
below detection
```

---

## Censored Data Policy

In v1.0.0, censored values are:


Flagged
Reported
Excluded from numeric QA/QC calculations requiring exact values
```

Censored values are not:


Physically deleted
Replaced
Corrected
Estimated
Imputed
```

The original input values are preserved in the source data and report outputs.

---

## Left-censored and Right-censored Values

The module reports both left-censored and right-censored values.

Examples:


<0.01     → Left-censored
ND        → Left-censored / non-detect
>10000    → Right-censored
```

Right-censored values are reported as censored values only.
They are not corrected or replaced in v1.0.0.

---

## Censored Outputs

The Censored module exports:

* Censored summary table
* Censored detailed table
* Plot summary
* Metadata
* References
* Censored percent plot

---

# Shared Reporting Features

## Excel Reports

Each module exports an Excel report.

Reports may include:

* Summary sheets
* Detailed result sheets
* Censored summary sheets
* Plot summary sheets
* Metadata sheets
* References sheets
* Embedded plot sheets

---

## Plot Export

Plots are exported as PNG files and embedded into Excel reports.

Each report creates a dedicated plot folder beside the Excel file.

Example:


Duplicate_QAQC_Report.xlsx
Duplicate_QAQC_Report_plots/
```

---

## Centralized Chart Styling

Chart styling is centralized in:


Reports/chart_style.py
```

This file controls shared visual settings such as:

* Colors
* Markers
* Transparency
* Grid style
* Line widths
* Figure saving DPI

This helps keep the visual language consistent across all report plots.

---

# v1.0.0 Explicitly Excluded Features

The following features are intentionally excluded from v1.0.0:

* ROS replacement
* AROS replacement
* MLE censored-data estimation
* Half detection limit substitution
* 3/4 detection limit substitution
* Automatic correction of censored values
* Automatic removal of rows from the original dataset
* Advanced statistical outlier testing
* Batch processing of multiple files
* Database connection
* GIS integration
* QGIS plugin version
* Cloud processing
* User-defined plot themes
* Automatic interpretation of QA/QC results

These may be considered for future versions only after v1.0.0 is released and tested.

---

# Allowed Changes After Feature Freeze

After this feature freeze, the following changes are allowed:

* Bug fixes
* Typo fixes
* Documentation improvements
* Sample data improvements
* Minor UI label improvements
* Packaging fixes
* Installer or PyInstaller fixes
* Test improvements that do not change calculation logic

---

# Not Allowed After Feature Freeze

The following changes should not be made before v1.0.0 release:

* New statistical methods
* New QA/QC modules
* New plot types
* Major GUI redesign
* Changes to calculation formulas
* Changes to censored data policy
* Changes to input schemas without strong reason

---

# Current v1.0.0 Technical Status

At the time of this feature freeze:


Duplicate QA/QC core                  Complete
CRM Z-score core                      Complete
Censored detector                     Complete
Excel report exports                  Complete
Embedded plots                        Complete
GUI export workflow                   Complete
Centralized chart styling             Complete
Automated tests                       Passing
ZIP checkpoint backup                 Created
```

---

# Development Philosophy

The tool follows a conservative QA/QC philosophy:


Preserve original data
Flag problematic values
Avoid undocumented numeric substitution
Keep calculations transparent
Keep the geologist in control
```

TH_QAQC Analyzer is intended to support technical judgment, not replace it.

---

# Version


Target release: v1.0.0
Status: Feature frozen
```

