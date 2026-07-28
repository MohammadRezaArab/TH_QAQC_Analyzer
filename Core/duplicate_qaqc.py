import pandas as pd
import numpy as np

from Core.censored_detector import exclude_censored_for_numeric


def calculate_rpd(x1, x2):
    mean_value = (x1 + x2) / 2

    if pd.isna(mean_value) or mean_value == 0:
        return np.nan

    return abs(x1 - x2) / mean_value * 100


def calculate_rsd(x1, x2):
    mean_value = (x1 + x2) / 2

    if pd.isna(mean_value) or mean_value == 0:
        return np.nan

    return np.sqrt(((x1 - x2) ** 2) / 2) / mean_value * 100


def build_measurement_columns(
    df: pd.DataFrame,
    element_columns: list[str],
    duplicate_suffix: str = '_DUP'
) -> list[str]:
    measurement_columns = []

    for element in element_columns:
        original_col = element
        duplicate_col = f'{element}{duplicate_suffix}'

        if original_col in df.columns:
            measurement_columns.append(original_col)

        if duplicate_col in df.columns:
            measurement_columns.append(duplicate_col)

    return measurement_columns


def build_duplicate_summary(duplicate_results: pd.DataFrame) -> pd.DataFrame:
    if duplicate_results.empty:
        return pd.DataFrame(columns=[
            'Element',
            'Total Pairs',
            'Valid Pairs',
            'Excluded Pairs',
            'Censored Excluded Pairs',
            'Pass Count',
            'Fail Count',
            'Pass Percent',
            'Fail Percent',
            'Mean RPD %',
            'Median RPD %',
            'Max RPD %',
            'Mean RSD %',
            'Median RSD %',
            'Max RSD %'
        ])

    rows = []

    for element, group in duplicate_results.groupby('Element'):
        total_pairs = len(group)

        excluded_pairs = int((group['Status'] == 'Excluded').sum())
        valid_pairs = total_pairs - excluded_pairs

        censored_excluded_pairs = int(
            ((group['Status'] == 'Excluded') & (group['Censored Pair'] == True)).sum()
        )

        pass_count = int((group['Status'] == 'Pass').sum())
        fail_count = int((group['Status'] == 'Fail').sum())

        if valid_pairs > 0:
            pass_percent = round((pass_count / valid_pairs) * 100, 2)
            fail_percent = round((fail_count / valid_pairs) * 100, 2)
        else:
            pass_percent = 0
            fail_percent = 0

        rpd_values = pd.to_numeric(group['RPD %'], errors='coerce')
        rsd_values = pd.to_numeric(group['RSD %'], errors='coerce')

        rows.append({
            'Element': element,
            'Total Pairs': int(total_pairs),
            'Valid Pairs': int(valid_pairs),
            'Excluded Pairs': int(excluded_pairs),
            'Censored Excluded Pairs': int(censored_excluded_pairs),
            'Pass Count': int(pass_count),
            'Fail Count': int(fail_count),
            'Pass Percent': pass_percent,
            'Fail Percent': fail_percent,
            'Mean RPD %': round(rpd_values.mean(), 2) if not rpd_values.dropna().empty else np.nan,
            'Median RPD %': round(rpd_values.median(), 2) if not rpd_values.dropna().empty else np.nan,
            'Max RPD %': round(rpd_values.max(), 2) if not rpd_values.dropna().empty else np.nan,
            'Mean RSD %': round(rsd_values.mean(), 2) if not rsd_values.dropna().empty else np.nan,
            'Median RSD %': round(rsd_values.median(), 2) if not rsd_values.dropna().empty else np.nan,
            'Max RSD %': round(rsd_values.max(), 2) if not rsd_values.dropna().empty else np.nan
        })

    return pd.DataFrame(rows)


def run_duplicate_qaqc(
    df: pd.DataFrame,
    sample_id_col: str,
    duplicate_id_col: str,
    element_columns: list[str],
    rpd_limit: float = 20.0,
    duplicate_suffix: str = '_DUP'
) -> dict:
    measurement_columns = build_measurement_columns(
        df=df,
        element_columns=element_columns,
        duplicate_suffix=duplicate_suffix
    )

    numeric_df, censored_mask, censored_summary = exclude_censored_for_numeric(
        df=df,
        columns=measurement_columns
    )

    rows = []

    for idx, row in numeric_df.iterrows():
        sample_id = row.get(sample_id_col, '')
        duplicate_id = row.get(duplicate_id_col, '')

        for element in element_columns:
            original_col = element
            duplicate_col = f'{element}{duplicate_suffix}'

            if original_col not in numeric_df.columns:
                continue

            if duplicate_col not in numeric_df.columns:
                continue

            x1 = numeric_df.loc[idx, original_col]
            x2 = numeric_df.loc[idx, duplicate_col]

            raw_x1 = df.loc[idx, original_col]
            raw_x2 = df.loc[idx, duplicate_col]

            is_censored_pair = bool(censored_mask.loc[idx, original_col]) or bool(censored_mask.loc[idx, duplicate_col])

            if pd.isna(x1) or pd.isna(x2):
                mean_value = np.nan
                absolute_difference = np.nan
                rpd = np.nan
                rsd = np.nan
                status = 'Excluded'

                if is_censored_pair:
                    exclusion_reason = 'Censored value'
                else:
                    exclusion_reason = 'Missing or non-numeric value'

            else:
                mean_value = (x1 + x2) / 2
                absolute_difference = abs(x1 - x2)
                rpd = calculate_rpd(x1, x2)
                rsd = calculate_rsd(x1, x2)

                if rpd <= rpd_limit:
                    status = 'Pass'
                else:
                    status = 'Fail'

                exclusion_reason = ''

            rows.append({
                'Row Index': idx,
                'Sample ID': sample_id,
                'Duplicate ID': duplicate_id,
                'Element': element,
                'Original Value': raw_x1,
                'Duplicate Value': raw_x2,
                'Mean': mean_value,
                'Absolute Difference': absolute_difference,
                'RPD %': rpd,
                'RSD %': rsd,
                'RPD Limit %': rpd_limit,
                'Censored Pair': is_censored_pair,
                'Status': status,
                'Exclusion Reason': exclusion_reason
            })

    duplicate_results = pd.DataFrame(rows)
    duplicate_summary = build_duplicate_summary(duplicate_results)

    return {
        'duplicate_results': duplicate_results,
        'duplicate_summary': duplicate_summary,
        'censored_summary': censored_summary,
        'censored_mask': censored_mask,
        'measurement_columns': measurement_columns
    }
