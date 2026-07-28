import pandas as pd
from pathlib import Path

from Core.duplicate_qaqc import run_duplicate_qaqc
from Reports.relative_error_plot import export_relative_error_plot


df = pd.DataFrame({
    'Sample_ID': ['S1', 'S2', 'S3', 'S4', 'S5', 'S6'],
    'Duplicate_ID': ['D1', 'D2', 'D3', 'D4', 'D5', 'D6'],

    'Au': ['0.12', '<0.01', '0.15', 'ND', '0.20', '0.50'],
    'Au_DUP': ['0.13', '0.02', '0.30', '0.18', '0.21', '0.50'],

    'Cu': ['120', '130', '>10000', '125', '140', '200'],
    'Cu_DUP': ['122', '160', '110', '<5', '141', '200'],

    'Zn': ['45', '48', '50', '52', '55', '60'],
    'Zn_DUP': ['46', '47', '55', '53', '54', '63']
})

output = run_duplicate_qaqc(
    df=df,
    sample_id_col='Sample_ID',
    duplicate_id_col='Duplicate_ID',
    element_columns=['Au', 'Cu', 'Zn'],
    rpd_limit=20
)

plot_result = export_relative_error_plot(
    output=output,
    output_path=str(Path('Outputs') / 'Plots' / 'Relative_Error_Mean_RPD.png'),
    value_column='Mean RPD %',
    threshold_percent=10
)

print('')
print('Relative error plot result:')
print(plot_result)
