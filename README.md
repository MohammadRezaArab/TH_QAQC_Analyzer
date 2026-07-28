# TH_QAQC Analyzer

A lightweight standalone QA/QC tool for applied geochemistry.

## Version

v1.0.0

## Modules

1. Duplicate QA/QC
2. CRM Z-score QA/QC
3. Censored QA Report

## Censored Data Policy

Censored values are detected, flagged, excluded from numeric calculations, and reported.

No censored-value correction or replacement is performed in v1.0.0.

## Main Dependencies

- PySide6
- numpy
- pandas
- matplotlib
- openpyxl

## Execution

Use Windows PowerShell.

Run:
python main.py

## Packaging

Preferred build:
pyinstaller --onedir --windowed main.py
## Project Structure


GUI/
Core/
Reports/
Sample_Data/
Docs/
Outputs/
Tests/
main.py
requirements.txt
README.md
build_onedir.bat


