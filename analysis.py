import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt

engine = create_engine('postgresql://postgres:harini2325@localhost/finance_tracker')

# Load data from database
df = pd.read_sql('SELECT * FROM transactions', engine)
df['transaction_date'] = pd.to_datetime(df['transaction_date'])

# ── Chart 1: Spending by Category ──
expenses = df[df['transaction_type'] == 'debit']
category_spend = expenses.groupby('category_id')['amount'].sum().sort_values(ascending=False)

plt.figure(figsize=(10, 5))
category_spend.plot(kind='bar', color='steelblue')
plt.title('Total Spending by Category')
plt.xlabel('Category ID')
plt.ylabel('Amount (USD)')
plt.tight_layout()
plt.savefig(r'D:\harinii\finance_project\category_spend.png')
plt.show()
print("✅ Chart 1 saved!")

# ── Chart 2: Monthly Spending Trend ──
expenses['month'] = expenses['transaction_date'].dt.to_period('M')
monthly = expenses.groupby('month')['amount'].sum()

plt.figure(figsize=(12, 5))
monthly.plot(kind='line', marker='o', color='coral')
plt.title('Monthly Spending Trend')
plt.xlabel('Month')
plt.ylabel('Amount (USD)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(r'D:\harinii\finance_project\monthly_trend.png')
plt.show()
print("✅ Chart 2 saved!")

# ── Chart 3: Anomalies ──
anomalies = df[df['is_anomaly'] == True]
print(f"\n🚨 Anomalies detected: {len(anomalies)}")
print(anomalies[['transaction_date', 'merchant', 'amount']].head(10))

# ── KPI Summary ──
total_spent = expenses['amount'].sum()
total_income = df[df['transaction_type'] == 'credit']['amount'].sum()
savings_rate = ((total_income - total_spent) / total_income * 100) if total_income > 0 else 0

print(f"\n📊 KPI SUMMARY")
print(f"Total Spent  : ${total_spent:,.2f}")
print(f"Total Income : ${total_income:,.2f}")
print(f"Savings Rate : {savings_rate:.1f}%")
print(f"Anomalies    : {len(anomalies)} transactions")