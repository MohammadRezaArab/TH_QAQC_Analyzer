import pandas as pd
from Core.censored_detector import (
    is_censored_value,
    build_censored_summary,
    exclude_censored_for_numeric
)


df = pd.DataFrame({
    'Sample_ID': ['S1', 'S2', 'S3', 'S4', 'S5'],
    'Au': ['0.12', '<0.01', 'ND', '0.18', '>10'],
    'Cu': ['120', '130', 'BDL', '<5', '150']
})

columns = ['Au', 'Cu']

print('Single value tests:')
print('<0.01:', is_censored_value('<0.01'))
print('ND:', is_censored_value('ND'))
print('0.12:', is_censored_value('0.12'))

print('')
print('Censored summary:')
print(build_censored_summary(df, columns))

numeric_df, mask, summary = exclude_censored_for_numeric(df, columns)

print('')
print('Numeric df:')
print(numeric_df)

print('')
print('Mask:')
print(mask)
