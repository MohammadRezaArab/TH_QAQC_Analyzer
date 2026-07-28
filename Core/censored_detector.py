import re
import pandas as pd


CENSORED_PATTERNS = [
    r'^\s*<\s*\d+(\.\d+)?\s*$',
    r'^\s*>\s*\d+(\.\d+)?\s*$',
    r'^\s*<=\s*\d+(\.\d+)?\s*$',
    r'^\s*>=\s*\d+(\.\d+)?\s*$',
    r'^\s*ND\s*$',
    r'^\s*N\.D\.\s*$',
    r'^\s*BDL\s*$',
    r'^\s*below\s+detection\s*$',
]


def is_censored_value(value) -> bool:
    if pd.isna(value):
        return False

    text = str(value).strip()

    for pattern in CENSORED_PATTERNS:
        if re.match(pattern, text, flags=re.IGNORECASE):
            return True

    return False


def detect_censored_cells(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    mask = pd.DataFrame(False, index=df.index, columns=columns)

    for col in columns:
        if col in df.columns:
            mask[col] = df[col].apply(is_censored_value)

    return mask


def build_censored_summary(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    mask = detect_censored_cells(df, columns)

    rows = []

    for col in columns:
        if col not in df.columns:
            continue

        total_count = df[col].notna().sum()
        censored_count = int(mask[col].sum())

        censored_percent = 0
        if total_count > 0:
            censored_percent = round((censored_count / total_count) * 100, 2)

        rows.append({
            'Element': col,
            'Total Count': int(total_count),
            'Censored Count': censored_count,
            'Censored Percent': censored_percent
        })

    return pd.DataFrame(rows)


def exclude_censored_for_numeric(df: pd.DataFrame, columns: list[str]):
    numeric_df = df.copy()
    mask = detect_censored_cells(df, columns)

    for col in columns:
        if col not in numeric_df.columns:
            continue

        numeric_df.loc[mask[col], col] = pd.NA
        numeric_df[col] = pd.to_numeric(numeric_df[col], errors='coerce')

    summary = build_censored_summary(df, columns)

    return numeric_df, mask, summary
