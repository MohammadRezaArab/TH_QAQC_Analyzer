# TH_QAQC Analyzer - v1.0.0 Decisions

## Scope Freeze

Version: 1.0.0

This version is feature-frozen around three modules:

1. Duplicate QA/QC
2. CRM QA/QC using Z-score
3. Censored QA Report

## Duplicate QA/QC

Main purpose:
- Evaluate analytical precision using duplicate pairs.
- Core calculations:
  - Mean = (X1 + X2) / 2
  - Absolute Difference = |X1 - X2|
  - RPD %
  - RSD %
  - Thompson & Howarth log-log plot

Important:
- Duplicate QA/QC evaluates precision, not accuracy.

## CRM QA/QC

Main purpose:
- Evaluate CRM performance using Z-score.

Core formula:
Z = (Measured Value - Certified Value) / Standard Deviation

Important:
- CRM QA/QC evaluates accuracy/bias, not duplicate precision.

## Censored Data Policy

Censored values include examples such as:
- <0.01
- >10000
- ND
- N.D.
- BDL
- below detection

Policy for v1.0.0:
- Detect censored values
- Flag censored values
- Exclude censored values from numeric calculations requiring exact numeric values
- Report counts and percentages
- Keep original values in output
- Do not replace, correct, impute, or transform censored values

Explicitly NOT included in v1.0.0:
- ROS
- MLE
- LOD/2
- 3/4 LOD
- 4/3 ULOD
- Any censored-data correction method

## Dependencies

Minimum dependencies:
- PySide6
- numpy
- pandas
- matplotlib
- openpyxl

Packaging:
- PyInstaller
- onedir output preferred for v1.0.0

## Architecture Rule

GUI must not contain scientific calculation logic.

Correct flow:
GUI -> Core -> Reports -> Outputs

Wrong flow:
GUI contains QA/QC calculations directly.

## Execution Environment

Default execution environment:
- Windows PowerShell

