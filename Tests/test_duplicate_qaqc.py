import pandas as pd

from Core.duplicate_qaqc import run_duplicate_qaqc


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

print('')
print('Measurement columns:')
print(output['measurement_columns'])

print('')
print('Duplicate results:')
print(output['duplicate_results'])

print('')
print('Duplicate summary:')
print(output['duplicate_summary'])

print('')
print('Censored summary:')
print(output['censored_summary'])
