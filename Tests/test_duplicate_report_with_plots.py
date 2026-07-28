import pandas as pd
from pathlib import Path

from Core.duplicate_qaqc import run_duplicate_qaqc
from Reports.duplicate_report import export_duplicate_report


df = pd.DataFrame({
    'Sample_ID': ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8'],
    'Duplicate_ID': ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8'],

    'Au': ['0.12', '<0.01', '0.15', 'ND', '0.20', '0.50', '0.80', '1.20'],
    'Au_DUP': ['0.13', '0.02', '0.30', '0.18', '0.21', '0.50', '0.82', '1.50'],

    'Cu': ['120', '130', '>10000', '125', '140', '200', '250', '300'],
    'Cu_DUP': ['122', '160', '110', '<5', '141', '200', '270', '315'],

    'Zn': ['45', '48', '50', '52', '55', '60', '65', '70'],
    'Zn_DUP': ['46', '47', '55', '53', '54', '63', '66', '75'],

    'Pb': ['20', '22', '25', '28', '30', '32', '35', '40'],
    'Pb_DUP': ['21', '23', '30', '29', '33', '31', '44', '41']
})

output = run_duplicate_qaqc(
    df=df,
    sample_id_col='Sample_ID',
    duplicate_id_col='Duplicate_ID',
    element_columns=['Au', 'Cu', 'Zn', 'Pb'],
    rpd_limit=20
)

report_path = export_duplicate_report(
    output=output,
    output_path=str(Path('Outputs') / 'Duplicate_Report_With_Plots.xlsx'),
    input_file='test_dataframe',
    rpd_limit=20,
    include_plots=True,
    mean_rpd_threshold=10
)

print('')
print('Duplicate report with plots created:')
print(report_path)

print('')
print('Expected plot folder:')
print(Path('Outputs') / 'Duplicate_Report_With_Plots_plots')
