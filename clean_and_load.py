import pandas as pd
from sqlalchemy import create_engine

engine = create_engine('postgresql://postgres:harini2325@localhost/finance_tracker')

# Load CSV
df = pd.read_csv(r'D:\harinii\finance_project\data\personal_transactions.csv')

# Clean column names
df.columns = ['transaction_date', 'merchant', 'amount', 'transaction_type', 'category', 'account_name']

# Clean data
df['transaction_date'] = pd.to_datetime(df['transaction_date'])
df['amount'] = df['amount'].astype(float)
df['transaction_type'] = df['transaction_type'].str.lower().str.strip()
df['merchant'] = df['merchant'].str.strip()
df['category'] = df['category'].str.strip()

# Map category to category_id from our categories table
category_map = {
    'Shopping': 1, 'Food': 3, 'Restaurants': 3,
    'Mortgage & Rent': 4, 'Travel': 5, 'Entertainment': 6,
    'Movies & DVDs': 6, 'Healthcare': 7, 'Credit Card Payment': 1,
    'Utilities': 9, 'Paycheck': 1
}

df['category_id'] = df['category'].map(category_map).fillna(10).astype(int)

# Flag anomalies (amount > 2x average)
avg_amount = df['amount'].mean()
df['is_anomaly'] = df['amount'] > (avg_amount * 2)

# Keep only columns matching our transactions table
df_final = df[['category_id', 'merchant', 'amount', 'transaction_date', 
               'transaction_type', 'is_anomaly']].copy()

df_final['currency'] = 'USD'
df_final['description'] = ''

# Load into PostgreSQL
df_final.to_sql('transactions', engine, if_exists='append', index=False)

print(f"✅ Successfully loaded {len(df_final)} transactions into the database!")