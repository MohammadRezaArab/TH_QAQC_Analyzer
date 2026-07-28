from pathlib import Path

import pandas as pd


SAMPLE_DIR = Path("Sample_Data")
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)


ELEMENTS = [
    "Au", "Ag", "Cu", "Pb", "Zn", "As",
    "Sb", "Mo", "W", "Bi", "Co", "Ni"
]


BASE_VALUES = {
    "Au": 0.08,
    "Ag": 1.20,
    "Cu": 95.0,
    "Pb": 35.0,
    "Zn": 80.0,
    "As": 12.0,
    "Sb": 1.50,
    "Mo": 4.00,
    "W": 2.50,
    "Bi": 0.35,
    "Co": 18.0,
    "Ni": 45.0,
}


def round_value(element, value):
    if element in ["Au", "Bi"]:
        return round(value, 4)

    if element in ["Ag", "Sb", "Mo", "W"]:
        return round(value, 3)

    return round(value, 2)


def build_duplicate_sample_data():
    rows = []

    offset_cycle = [
        0.02, -0.05, 0.08, 0.15,
        -0.25, 0.35, 0.00, -0.12,
        0.28, -0.04, 0.18, -0.32
    ]

    for i in range(1, 21):
        row = {
            "Sample_ID": f"S{i:03d}",
            "Duplicate_ID": f"D{i:03d}"
        }

        sample_multiplier = 1 + (i * 0.11)

        for element_index, element in enumerate(ELEMENTS):
            base_value = BASE_VALUES[element]
            original = base_value * sample_multiplier

            offset = offset_cycle[(i + element_index) % len(offset_cycle)]
            duplicate = original * (1 + offset)

            row[element] = round_value(element, original)
            row[f"{element}_DUP"] = round_value(element, duplicate)

        rows.append(row)

    df = pd.DataFrame(rows)
    df = df.astype("object")

    # Intentional censored examples in original and duplicate columns.
    df.loc[2, "Au"] = "<0.01"
    df.loc[3, "Ag_DUP"] = "ND"
    df.loc[4, "Cu"] = ">10000"
    df.loc[5, "Pb"] = "BDL"
    df.loc[6, "Zn_DUP"] = "below detection"
    df.loc[7, "As"] = "<=0.5"
    df.loc[8, "W_DUP"] = ">=500"
    df.loc[9, "Bi"] = "N.D."
    df.loc[10, "Sb_DUP"] = "<0.05"

    # Intentional zero-difference pair for log-plot exclusion demonstration.
    df.loc[11, "Mo_DUP"] = df.loc[11, "Mo"]

    return df


def build_crm_reference_data():
    crm_multipliers = {
        "CRM_LOW": 0.75,
        "CRM_MID": 1.25,
        "CRM_HIGH": 2.50
    }

    rows = []

    for crm_id, multiplier in crm_multipliers.items():
        for element in ELEMENTS:
            certified_value = BASE_VALUES[element] * multiplier
            standard_deviation = max(certified_value * 0.05, 0.001)

            rows.append({
                "CRM_ID": crm_id,
                "Element": element,
                "Certified_Value": round_value(element, certified_value),
                "Standard_Deviation": round_value(element, standard_deviation)
            })

    return pd.DataFrame(rows)


def build_crm_sample_data(reference_df):
    crm_ids = ["CRM_LOW", "CRM_MID", "CRM_HIGH"]

    z_cycle = [
        0.4, -1.1, 2.4, -2.6,
        3.0, -3.4, 4.1, 0.0,
        1.7, -0.2, 2.1, -3.0
    ]

    lookup = {}

    for _, row in reference_df.iterrows():
        lookup[(row["CRM_ID"], row["Element"])] = (
            float(row["Certified_Value"]),
            float(row["Standard_Deviation"])
        )

    rows = []

    for i in range(1, 16):
        crm_id = crm_ids[(i - 1) % len(crm_ids)]

        row = {
            "Sample_ID": f"CRM_RUN_{i:03d}",
            "CRM_ID": crm_id
        }

        for element_index, element in enumerate(ELEMENTS):
            certified_value, standard_deviation = lookup[(crm_id, element)]

            z_value = z_cycle[(i + element_index) % len(z_cycle)]
            measured_value = certified_value + (z_value * standard_deviation)

            row[element] = round_value(element, measured_value)

        rows.append(row)

    df = pd.DataFrame(rows)
    df = df.astype("object")

    # Intentional censored measured CRM values.
    df.loc[1, "Au"] = "<0.01"
    df.loc[3, "Cu"] = ">10000"
    df.loc[5, "Ag"] = "ND"
    df.loc[7, "Zn"] = "BDL"
    df.loc[9, "As"] = "below detection"
    df.loc[11, "W"] = ">=500"

    return df


def build_censored_sample_data():
    rows = [
        {
            "Sample_ID": "CEN_001",
            "Au": "<0.01",
            "Ag": 0.12,
            "Cu": 95,
            "Pb": 22,
            "Zn": 80,
            "As": "ND",
            "Sb": 1.2,
            "Mo": 3.4,
            "W": 2.1,
            "Bi": 0.12,
            "Co": 14,
            "Ni": 35,
            "Comment": "Left-censored Au and non-detect As"
        },
        {
            "Sample_ID": "CEN_002",
            "Au": "<=0.02",
            "Ag": "N.D.",
            "Cu": 110,
            "Pb": 25,
            "Zn": 82,
            "As": 13,
            "Sb": "BDL",
            "Mo": 4.1,
            "W": 2.5,
            "Bi": 0.15,
            "Co": 16,
            "Ni": 38,
            "Comment": "Multiple non-detect formats"
        },
        {
            "Sample_ID": "CEN_003",
            "Au": 0.05,
            "Ag": 0.18,
            "Cu": ">10000",
            "Pb": 32,
            "Zn": 90,
            "As": 14,
            "Sb": 1.4,
            "Mo": 4.3,
            "W": 2.8,
            "Bi": 0.18,
            "Co": 17,
            "Ni": 40,
            "Comment": "Right-censored Cu"
        },
        {
            "Sample_ID": "CEN_004",
            "Au": 0.06,
            "Ag": 0.22,
            "Cu": 140,
            "Pb": "below detection",
            "Zn": 95,
            "As": "<0.5",
            "Sb": 1.8,
            "Mo": 4.7,
            "W": ">=500",
            "Bi": 0.22,
            "Co": 19,
            "Ni": 42,
            "Comment": "Left and right censored values"
        },
        {
            "Sample_ID": "CEN_005",
            "Au": 0.08,
            "Ag": 0.25,
            "Cu": 160,
            "Pb": 40,
            "Zn": "BDL",
            "As": 16,
            "Sb": "<0.05",
            "Mo": 5.2,
            "W": 3.2,
            "Bi": "N.D.",
            "Co": 20,
            "Ni": 45,
            "Comment": "Censored Zn, Sb, Bi"
        },
        {
            "Sample_ID": "CEN_006",
            "Au": 0.10,
            "Ag": 0.30,
            "Cu": 180,
            "Pb": 45,
            "Zn": 100,
            "As": 18,
            "Sb": 2.2,
            "Mo": "ND",
            "W": 3.8,
            "Bi": 0.30,
            "Co": ">1000",
            "Ni": 48,
            "Comment": "Censored Mo and Co"
        },
        {
            "Sample_ID": "CEN_007",
            "Au": "below detection",
            "Ag": 0.35,
            "Cu": 210,
            "Pb": 50,
            "Zn": 110,
            "As": 20,
            "Sb": 2.6,
            "Mo": 6.0,
            "W": 4.1,
            "Bi": 0.35,
            "Co": 24,
            "Ni": ">=800",
            "Comment": "Censored Au and Ni"
        },
        {
            "Sample_ID": "CEN_008",
            "Au": 0.15,
            "Ag": "<0.01",
            "Cu": 240,
            "Pb": 55,
            "Zn": 120,
            "As": 22,
            "Sb": 3.0,
            "Mo": 6.5,
            "W": 4.6,
            "Bi": 0.40,
            "Co": 26,
            "Ni": 55,
            "Comment": "Left-censored Ag"
        }
    ]

    return pd.DataFrame(rows)


def save_table(df, base_name):
    csv_path = SAMPLE_DIR / f"{base_name}.csv"
    xlsx_path = SAMPLE_DIR / f"{base_name}.xlsx"

    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    df.to_excel(xlsx_path, index=False)

    print(f"Created: {csv_path}")
    print(f"Created: {xlsx_path}")


def write_sample_data_readme():
    readme_text = """# TH_QAQC Analyzer Sample Data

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
"""

    path = SAMPLE_DIR / "README_sample_data.md"
    path.write_text(readme_text, encoding="utf-8")

    print(f"Created: {path}")

def main():
    duplicate_df = build_duplicate_sample_data()
    crm_reference_df = build_crm_reference_data()
    crm_data_df = build_crm_sample_data(crm_reference_df)
    censored_df = build_censored_sample_data()

    save_table(duplicate_df, "duplicate_qaqc_sample")
    save_table(crm_data_df, "crm_data_sample")
    save_table(crm_reference_df, "crm_reference_sample")
    save_table(censored_df, "censored_qaqc_sample")

    write_sample_data_readme()

print("")
print("Sample data generation completed successfully.")

if __name__ == "__main__":
    main()