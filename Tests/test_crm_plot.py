import pandas as pd
from pathlib import Path

from Core.crm_zscore import run_crm_zscore
from Reports.crm_plot import export_crm_zscore_plots


crm_data = pd.DataFrame({
    'Sample_ID': [
        'S1', 'S2', 'S3', 'S4', 'S5',
        'S6', 'S7', 'S8', 'S9', 'S10'
    ],
    'CRM_ID': [
        'CRM_A', 'CRM_A', 'CRM_A', 'CRM_A', 'CRM_A',
        'CRM_B', 'CRM_B', 'CRM_B', 'CRM_B', 'CRM_B'
    ],
    'Au': [
        0.30, 0.32, 0.38, 0.45, '<0.01',
        1.10, 1.18, 1.35, 0.95, 1.70
    ],
    'Cu': [
        125, 130, 141, 160, 118,
        220, 235, 250, '<5', 300
    ]
})

crm_reference = pd.DataFrame({
    'CRM_ID': [
        'CRM_A', 'CRM_A',
        'CRM_B', 'CRM_B'
    ],
    'Element': [
        'Au', 'Cu',
        'Au', 'Cu'
    ],
    'Certified_Value': [
        0.30, 125,
        1.10, 220
    ],
    'Standard_Deviation': [
        0.03, 5,
        0.08, 10
    ]
})

output = run_crm_zscore(
    df=crm_data,
    reference_df=crm_reference,
    sample_id_col='Sample_ID',
    crm_id_col='CRM_ID',
    element_columns=['Au', 'Cu']
)

plot_summary = export_crm_zscore_plots(
    output=output,
    output_dir=str(Path('Outputs') / 'CRM_Plots')
)

print('')
print('CRM plot summary:')
print(plot_summary)
