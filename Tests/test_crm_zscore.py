import pandas as pd

from Core.crm_zscore import run_crm_zscore


df = pd.DataFrame({
    'Sample_ID': ['S1', 'S2', 'S3', 'S4', 'S5'],
    'CRM_ID': ['CRM_A', 'CRM_A', 'CRM_A', 'CRM_B', 'CRM_X'],
    'Au': ['0.30', '0.34', '0.40', '<0.01', '1.00'],
    'Cu': ['125', '138', '150', '12', '100']
})

reference_df = pd.DataFrame({
    'CRM_ID': ['CRM_A', 'CRM_A', 'CRM_B', 'CRM_B'],
    'Element': ['Au', 'Cu', 'Au', 'Cu'],
    'Certified_Value': [0.30, 125, 0.50, 10],
    'Standard_Deviation': [0.02, 5, 0.05, 1]
})

output = run_crm_zscore(
    df=df,
    reference_df=reference_df,
    sample_id_col='Sample_ID',
    crm_id_col='CRM_ID',
    element_columns=['Au', 'Cu']
)

print('')
print('Z-score results:')
print(output['zscore_results'])

print('')
print('CRM summary:')
print(output['crm_summary'])

print('')
print('Censored summary:')
print(output['censored_summary'])
