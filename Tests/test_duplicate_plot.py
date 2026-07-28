import pandas as pd
from pathlib import Path

from Core.duplicate_qaqc import run_duplicate_qaqc
from Reports.duplicate_plot import export_thompson_howarth_plots


df = pd.DataFrame({
    'Sample_ID': ['S1', 'S2', 'S3', 'S4', 'S5', 'S6'],
    'Duplicate_ID': ['D1', 'D2', 'D3', 'D4', 'D5', 'D6'],
    'Au': ['0.12', '<0.01', '0.15', 'ND', '0.20', '0.50'],
    'Au_DUP': ['0.13', '0.02', '0.30', '0.18', '0.21', '0.50'],
    'Cu': ['120', '130', '>10000', '125', '140', '200'],
    'Cu_DUP': ['122', '160', '110', '<5', '141', '200']
})

output = run_duplicate_qaqc(
    df=df,
    sample_id_col='Sample_ID',
    duplicate_id_col='Duplicate_ID',
    element_columns=['Au', 'Cu'],
    rpd_limit=20
)

plot_summary = export_thompson_howarth_plots(
    output=output,
    output_dir=str(Path('Outputs') / 'Plots')
)

print('')
print('Thompson & Howarth plot summary:')
print(plot_summary)
