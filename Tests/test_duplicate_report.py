import pandas as pd
from pathlib import Path

from Core.duplicate_qaqc import run_duplicate_qaqc
from Reports.duplicate_report import export_duplicate_report


df = pd.DataFrame({
    'Sample_ID': ['S1', 'S2', 'S3', 'S4', 'S5'],
    'Duplicate_ID': ['D1', 'D2', 'D3', 'D4', 'D5'],
    'Au': ['0.12', '<0.01', '0.15', 'ND', '0.20'],
    'Au_DUP': ['0.13', '0.02', '0.30', '0.18', '0.21'],
    'Cu': ['120', '130', '>10000', '125', '140'],
    'Cu_DUP': ['122', '160', '110', '<5', '141']
})

output = run_duplicate_qaqc(
    df=df,
    sample_id_col='Sample_ID',
    duplicate_id_col='Duplicate_ID',
    element_columns=['Au', 'Cu'],
    rpd_limit=20
)

output_path = Path('Outputs') / 'duplicate_qaqc_test_report.xlsx'

saved_path = export_duplicate_report(
    output=output,
    output_path=str(output_path),
    input_file='internal_test_dataframe',
    rpd_limit=20
)

print('Duplicate report exported successfully:')
print(saved_path)
