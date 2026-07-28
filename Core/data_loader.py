import pandas as pd
from pathlib import Path


def load_table(file_path: str) -> pd.DataFrame:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f'File not found: {file_path}')

    suffix = path.suffix.lower()

    if suffix == '.csv':
        return pd.read_csv(path)

    if suffix == '.xlsx':
        return pd.read_excel(path, engine='openpyxl')

    if suffix == '.xls':
        raise ValueError('Unsupported .xls file. Please save the file as .xlsx or .csv for v1.0.0.')

    raise ValueError(f'Unsupported file type: {suffix}')
