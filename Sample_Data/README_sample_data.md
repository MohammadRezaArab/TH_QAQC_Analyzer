# TH_QAQC Analyzer Sample Data

This folder contains demonstration datasets for TH_QAQC Analyzer v1.0.0.

The datasets are synthetic and intentionally include normal values, failed QA/QC cases, warning cases, and censored values.

They are designed to test and demonstrate the software behavior, not to represent a real exploration project.

---

## Files

### Duplicate QA/QC

Files:

```text
duplicate_qaqc_sample.csv
duplicate_qaqc_sample.xlsx

Purpose:

Demonstrates wide-format duplicate QA/QC input.
Includes many elements.
Includes Pass and Fail duplicate pairs.
Includes censored values in both original and duplicate columns.
Includes one zero-difference duplicate pair for log-plot exclusion demonstration.

Required schema:

Sample_ID, Duplicate_ID, Element, Element_DUP

Example:

Au / Au_DUP
Cu / Cu_DUP
Zn / Zn_DUP
CRM Z-score QA/QC

Files:

crm_data_sample.csv
crm_data_sample.xlsx
crm_reference_sample.csv
crm_reference_sample.xlsx

Purpose:

Demonstrates multi-CRM and multi-element Z-score QA/QC.
Includes Acceptable, Warning, and Fail CRM results.
Includes boundary cases where |Z| = 3, classified as Fail.
Includes censored measured CRM values that should be excluded from numeric Z-score calculation.

CRM data schema:

Sample_ID, CRM_ID, Au, Ag, Cu, ...

CRM reference schema:

CRM_ID, Element, Certified_Value, Standard_Deviation
Censored QA Report

Files:

censored_qaqc_sample.csv
censored_qaqc_sample.xlsx

Purpose:

Demonstrates censored value detection and reporting.
Includes left-censored values.
Includes right-censored values.
Includes non-detect formats.

Included censored examples:

<0.01
<=0.02
>10000
>=500
ND
N.D.
BDL
below detection
Elements Included

The sample files include:

Au, Ag, Cu, Pb, Zn, As, Sb, Mo, W, Bi, Co, Ni
Important Notes

These datasets are synthetic.

They are meant for:

Testing
Demonstration
GUI workflow validation
Report export validation
Plot export validation

They should not be used for geological interpretation.
