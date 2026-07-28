# test_core_connection.py

import pandas as pd
from Core.duplicate_qaqc import run_duplicate_qaqc
from Core.crm_zscore import run_crm_zscore


df = pd.DataFrame({
    "Sample_ID": ["S1", "S2", "S3", "S4"],
    "CRM_ID": ["CRM1", "CRM1", "CRM1", "CRM1"],
    "Au": ["0.12", "<0.01", "0.15", "ND"],
    "Cu": ["120", "130", ">10000", "125"]
})

element_columns = ["Au", "Cu"]

duplicate_output = run_duplicate_qaqc(
    df=df,
    original_sample_col="Sample_ID",
    duplicate_sample_col="Sample_ID",
    element_columns=element_columns
)

print("Duplicate censored summary:")
print(duplicate_output["censored_summary"])


crm_output = run_crm_zscore(
    df=df,
    crm_id_col="CRM_ID",
    element_columns=element_columns,
    certified_values={
        "Au": 0.13,
        "Cu": 125
    },
    standard_deviations={
        "Au": 0.02,
        "Cu": 5
    }
)

print("\nCRM Z-score results:")
print(crm_output["zscore_results"])

print("\nCRM censored summary:")
print(crm_output["censored_summary"])