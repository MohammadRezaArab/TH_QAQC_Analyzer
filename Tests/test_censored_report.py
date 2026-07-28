import pandas as pd
from pathlib import Path

from Reports.censored_report import export_censored_report


df = pd.DataFrame({
    'Sample_ID': ['S1', 'S2', 'S3', 'S4', 'S5', 'S6'],
    'Au': ['0.12', '<0.01', '0.15', 'ND', '0.20', '0.50'],
    'Cu': ['120', '130', '>10000', '125', '<5', '200'],
    'Zn': ['45', 'BDL', '50', '52', '55', 'below detection'],
    'Comment': ['ok', 'check', 'right censored', 'non detect', 'low cu', 'low zn']
})

report_path = export_censored_report(
    df=df,
    output_path=str(Path('Outputs') / 'Censored_Report_With_Plot.xlsx'),
    candidate_columns=['Au', 'Cu', 'Zn'],
    input_file='test_censored_dataframe',
    sample_id_col='Sample_ID',
    include_plot=True
)

print('')
print('Censored report created:')
print(report_path)

print('')
print('Expected plot folder:')
print(Path('Outputs') / 'Censored_Report_With_Plot_plots')
