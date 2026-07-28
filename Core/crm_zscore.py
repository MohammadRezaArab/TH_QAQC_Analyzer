import pandas as pd
import numpy as np

from Core.censored_detector import exclude_censored_for_numeric


REQUIRED_REFERENCE_COLUMNS = [
    'CRM_ID',
    'Element',
    'Certified_Value',
    'Standard_Deviation'
]


def classify_zscore(z):
    if pd.isna(z):
        return 'Not Calculated'

    abs_z = abs(z)

    if abs_z <= 2:
        return 'Acceptable'

    if abs_z < 3:
        return 'Warning'

    return 'Fail'


def validate_reference_table(reference_df: pd.DataFrame):
    missing_columns = []

    for col in REQUIRED_REFERENCE_COLUMNS:
        if col not in reference_df.columns:
            missing_columns.append(col)

    if missing_columns:
        raise ValueError(
            'Missing required reference columns: ' + ', '.join(missing_columns)
        )


def build_reference_lookup(reference_df: pd.DataFrame) -> dict:
    validate_reference_table(reference_df)

    lookup = {}

    for _, row in reference_df.iterrows():
        crm_id = str(row['CRM_ID']).strip()
        element = str(row['Element']).strip()

        certified_value = pd.to_numeric(row['Certified_Value'], errors='coerce')
        standard_deviation = pd.to_numeric(row['Standard_Deviation'], errors='coerce')

        lookup[(crm_id, element)] = {
            'Certified_Value': certified_value,
            'Standard_Deviation': standard_deviation
        }

    return lookup


def run_crm_zscore(
    df: pd.DataFrame,
    reference_df: pd.DataFrame,
    sample_id_col: str,
    crm_id_col: str,
    element_columns: list[str]
) -> dict:
    if sample_id_col not in df.columns:
        raise ValueError(f'Missing sample ID column: {sample_id_col}')

    if crm_id_col not in df.columns:
        raise ValueError(f'Missing CRM ID column: {crm_id_col}')

    reference_lookup = build_reference_lookup(reference_df)

    numeric_df, censored_mask, censored_summary = exclude_censored_for_numeric(
        df=df,
        columns=element_columns
    )

    rows = []

    for idx, row in numeric_df.iterrows():
        sample_id = row.get(sample_id_col, '')
        crm_id = str(row.get(crm_id_col, '')).strip()

        for element in element_columns:
            if element not in numeric_df.columns:
                continue

            raw_value = df.loc[idx, element]
            measured_value = numeric_df.loc[idx, element]
            is_censored = bool(censored_mask.loc[idx, element])

            reference_key = (crm_id, element)
            reference = reference_lookup.get(reference_key)

            if reference is None:
                certified_value = np.nan
                standard_deviation = np.nan
                z_score = np.nan
                status = 'No Reference'
                exclusion_reason = 'Reference value not found'

            else:
                certified_value = reference['Certified_Value']
                standard_deviation = reference['Standard_Deviation']

                if is_censored:
                    z_score = np.nan
                    status = 'Excluded'
                    exclusion_reason = 'Censored value'

                elif pd.isna(measured_value):
                    z_score = np.nan
                    status = 'Excluded'
                    exclusion_reason = 'Missing or non-numeric measured value'

                elif pd.isna(certified_value):
                    z_score = np.nan
                    status = 'No Reference'
                    exclusion_reason = 'Certified value is missing or non-numeric'

                elif pd.isna(standard_deviation) or standard_deviation == 0:
                    z_score = np.nan
                    status = 'Invalid Reference'
                    exclusion_reason = 'Standard deviation is missing, non-numeric, or zero'

                else:
                    z_score = (measured_value - certified_value) / standard_deviation
                    status = classify_zscore(z_score)
                    exclusion_reason = ''

            rows.append({
                'Row Index': idx,
                'Sample ID': sample_id,
                'CRM ID': crm_id,
                'Element': element,
                'Measured Value Raw': raw_value,
                'Measured Value Numeric': measured_value,
                'Certified Value': certified_value,
                'Standard Deviation': standard_deviation,
                'Z-score': z_score,
                'Abs Z-score': abs(z_score) if not pd.isna(z_score) else np.nan,
                'Censored Value': is_censored,
                'Status': status,
                'Exclusion Reason': exclusion_reason
            })

    zscore_results = pd.DataFrame(rows)
    crm_summary = build_crm_summary(zscore_results)

    return {
        'zscore_results': zscore_results,
        'crm_summary': crm_summary,
        'censored_summary': censored_summary,
        'censored_mask': censored_mask,
        'element_columns': element_columns
    }


def build_crm_summary(zscore_results: pd.DataFrame) -> pd.DataFrame:
    if zscore_results.empty:
        return pd.DataFrame(columns=[
            'CRM ID',
            'Element',
            'Total Count',
            'Calculated Count',
            'Excluded Count',
            'Acceptable Count',
            'Warning Count',
            'Fail Count',
            'Mean Z-score',
            'Mean Abs Z-score',
            'Max Abs Z-score'
        ])

    rows = []

    grouped = zscore_results.groupby(['CRM ID', 'Element'])

    for (crm_id, element), group in grouped:
        total_count = len(group)

        calculated_mask = group['Z-score'].notna()
        calculated_count = int(calculated_mask.sum())
        excluded_count = total_count - calculated_count

        acceptable_count = int((group['Status'] == 'Acceptable').sum())
        warning_count = int((group['Status'] == 'Warning').sum())
        fail_count = int((group['Status'] == 'Fail').sum())

        z_values = pd.to_numeric(group['Z-score'], errors='coerce')
        abs_z_values = pd.to_numeric(group['Abs Z-score'], errors='coerce')

        rows.append({
            'CRM ID': crm_id,
            'Element': element,
            'Total Count': int(total_count),
            'Calculated Count': calculated_count,
            'Excluded Count': int(excluded_count),
            'Acceptable Count': acceptable_count,
            'Warning Count': warning_count,
            'Fail Count': fail_count,
            'Mean Z-score': round(z_values.mean(), 3) if not z_values.dropna().empty else np.nan,
            'Mean Abs Z-score': round(abs_z_values.mean(), 3) if not abs_z_values.dropna().empty else np.nan,
            'Max Abs Z-score': round(abs_z_values.max(), 3) if not abs_z_values.dropna().empty else np.nan
        })

    return pd.DataFrame(rows)
