from pathlib import Path
import argparse
import numpy as np
import pandas as pd


ELEMENTS = [
    "Au",
    "Ag",
    "Cu",
    "Pb",
    "Zn",
    "Mo",
    "As",
    "Fe",
    "Mn",
    "Co",
]

CRM_IDS = [
    "OREAS_45e",
    "OREAS_501c",
    "OREAS_603",
    "CDN_ME_1812",
    "GBW_07105",
    "AMIS_0412",
]


BASE_CERTIFIED_VALUES = {
    "Au": 0.85,
    "Ag": 12.0,
    "Cu": 620.0,
    "Pb": 410.0,
    "Zn": 980.0,
    "Mo": 38.0,
    "As": 145.0,
    "Fe": 6.8,
    "Mn": 1240.0,
    "Co": 44.0,
}


RELATIVE_STD = {
    "Au": 0.08,
    "Ag": 0.07,
    "Cu": 0.06,
    "Pb": 0.06,
    "Zn": 0.06,
    "Mo": 0.08,
    "As": 0.07,
    "Fe": 0.04,
    "Mn": 0.06,
    "Co": 0.07,
}


def classify_expected_z(z_value):
    if z_value is None:
        return "Excluded - Censored"

    abs_z = abs(z_value)

    if abs_z <= 2:
        return "Acceptable"

    if abs_z < 3:
        return "Warning"

    return "Fail"


def round_by_element(element, value):
    if element == "Au":
        return round(value, 3)

    if element == "Fe":
        return round(value, 2)

    if element in ["Ag", "Mo", "As", "Co"]:
        return round(value, 2)

    return round(value, 1)


def build_reference_table(rng):
    rows = []

    for crm_index, crm_id in enumerate(CRM_IDS):
        crm_factor = 0.75 + (crm_index * 0.13)

        for element in ELEMENTS:
            certified = BASE_CERTIFIED_VALUES[element] * crm_factor
            std = certified * RELATIVE_STD[element]

            rows.append({
                "CRM_ID": crm_id,
                "Element": element,
                "Certified_Value": round_by_element(element, certified),
                "Standard_Deviation": round_by_element(element, std),
            })

    return pd.DataFrame(rows)


def choose_z_score(rng, warning_rate, fail_rate):
    random_value = rng.random()

    if random_value < fail_rate:
        return rng.choice([-1, 1]) * rng.uniform(3.15, 4.60)

    if random_value < fail_rate + warning_rate:
        return rng.choice([-1, 1]) * rng.uniform(2.15, 2.85)

    return rng.normal(0, 0.75)


def build_crm_data(
    reference_df,
    sample_count,
    warning_rate,
    fail_rate,
    censored_rate,
    seed
):
    rng = np.random.default_rng(seed)

    reference_lookup = {
        (row["CRM_ID"], row["Element"]): (
            float(row["Certified_Value"]),
            float(row["Standard_Deviation"])
        )
        for _, row in reference_df.iterrows()
    }

    data_rows = []
    expected_rows = []

    for sample_index in range(1, sample_count + 1):
        sample_id = f"CRM_STRESS_{sample_index:04d}"
        crm_id = CRM_IDS[(sample_index - 1) % len(CRM_IDS)]

        data_row = {
            "Sample_ID": sample_id,
            "CRM_ID": crm_id,
        }

        for element in ELEMENTS:
            certified, std = reference_lookup[(crm_id, element)]

            make_censored = rng.random() < censored_rate

            if make_censored:
                measured_value = rng.choice(["ND", "BDL", "<0.01"])
                expected_z = None
                expected_status = "Excluded - Censored"
            else:
                expected_z = choose_z_score(
                    rng=rng,
                    warning_rate=warning_rate,
                    fail_rate=fail_rate
                )

                measured_value = certified + (expected_z * std)

                if measured_value <= 0:
                    measured_value = certified * 0.05
                    expected_z = (measured_value - certified) / std

                measured_value = round_by_element(element, measured_value)
                expected_status = classify_expected_z(expected_z)

            data_row[element] = measured_value

            expected_rows.append({
                "Sample_ID": sample_id,
                "CRM_ID": crm_id,
                "Element": element,
                "Measured_Value": measured_value,
                "Certified_Value": certified,
                "Standard_Deviation": std,
                "Expected_Z": None if expected_z is None else round(expected_z, 3),
                "Expected_Status": expected_status,
            })

        data_rows.append(data_row)

    return pd.DataFrame(data_rows), pd.DataFrame(expected_rows)


def main():
    parser = argparse.ArgumentParser(
        description="Generate large CRM stress-test sample data for TH_QAQC Analyzer."
    )

    parser.add_argument(
        "--samples",
        type=int,
        default=80,
        help="Number of CRM sample rows to generate."
    )

    parser.add_argument(
        "--warning-rate",
        type=float,
        default=0.12,
        help="Approximate warning rate per element measurement."
    )

    parser.add_argument(
        "--fail-rate",
        type=float,
        default=0.08,
        help="Approximate fail rate per element measurement."
    )

    parser.add_argument(
        "--censored-rate",
        type=float,
        default=0.02,
        help="Approximate censored-value rate per element measurement."
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=20260809,
        help="Random seed for reproducible output."
    )

    args = parser.parse_args()

    output_dir = Path(__file__).resolve().parent
    sample_tag = f"{args.samples:03d}"

    reference_df = build_reference_table(
        rng=np.random.default_rng(args.seed)
    )

    crm_data_df, expected_df = build_crm_data(
        reference_df=reference_df,
        sample_count=args.samples,
        warning_rate=args.warning_rate,
        fail_rate=args.fail_rate,
        censored_rate=args.censored_rate,
        seed=args.seed
    )

    crm_data_csv = output_dir / f"crm_stress_data_{sample_tag}.csv"
    crm_reference_csv = output_dir / f"crm_stress_reference_{sample_tag}.csv"
    expected_csv = output_dir / f"crm_stress_expected_results_{sample_tag}.csv"

    crm_data_xlsx = output_dir / f"crm_stress_data_{sample_tag}.xlsx"
    crm_reference_xlsx = output_dir / f"crm_stress_reference_{sample_tag}.xlsx"
    expected_xlsx = output_dir / f"crm_stress_expected_results_{sample_tag}.xlsx"

    crm_data_df.to_csv(crm_data_csv, index=False)
    reference_df.to_csv(crm_reference_csv, index=False)
    expected_df.to_csv(expected_csv, index=False)

    crm_data_df.to_excel(crm_data_xlsx, index=False)
    reference_df.to_excel(crm_reference_xlsx, index=False)
    expected_df.to_excel(expected_xlsx, index=False)

    status_counts = expected_df["Expected_Status"].value_counts()

    print("CRM stress-test files created successfully.")
    print(f"CRM data CSV:       {crm_data_csv}")
    print(f"CRM reference CSV:  {crm_reference_csv}")
    print(f"Expected CSV:       {expected_csv}")
    print(f"CRM data XLSX:      {crm_data_xlsx}")
    print(f"CRM reference XLSX: {crm_reference_xlsx}")
    print(f"Expected XLSX:      {expected_xlsx}")
    print("")
    print("Expected status counts:")
    print(status_counts.to_string())
    print("")
    print("Use these two files in the CRM tab:")
    print(f"1) {crm_data_xlsx.name}")
    print(f"2) {crm_reference_xlsx.name}")
    print("")
    print("Do NOT use the expected-results file as CRM input. It is only for validation.")


if __name__ == "__main__":
    main()
