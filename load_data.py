import pandas as pd
from sqlalchemy import create_engine

# Connect to database
engine = create_engine('postgresql://postgres:harini2325@localhost/finance_tracker')

# Load CSV
df = pd.read_csv(r'D:\harinii\finance_project\data\personal_transactions.csv')

# Preview the data
print(df.head())
print("\nColumns:", df.columns.tolist())
print("\nShape:", df.shape)