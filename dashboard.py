import streamlit as st
import pandas as pd
import psycopg2
from sqlalchemy import create_engine

import os
from dotenv import load_dotenv
load_dotenv()

engine = create_engine(f'postgresql://postgres:{os.getenv("DB_PASSWORD")}@localhost/finance_tracker')

st.set_page_config(page_title="Finance Dashboard", layout="wide")
st.title("💰 Personal Finance Dashboard")

# Load data
df = pd.read_sql('SELECT * FROM transactions', engine)
df['transaction_date'] = pd.to_datetime(df['transaction_date'])

# ── SIDEBAR FILTERS ──
st.sidebar.header("🔍 Filters")

min_date = df['transaction_date'].min().date()
max_date = df['transaction_date'].max().date()
start_date, end_date = st.sidebar.date_input(
    "Date Range",
    value=[min_date, max_date],
    min_value=min_date,
    max_value=max_date
)

txn_type = st.sidebar.multiselect(
    "Transaction Type",
    options=['debit', 'credit'],
    default=['debit', 'credit']
)

show_anomalies = st.sidebar.checkbox("Show Anomalies Only", value=False)

# Apply filters
mask = (
    (df['transaction_date'].dt.date >= start_date) &
    (df['transaction_date'].dt.date <= end_date) &
    (df['transaction_type'].isin(txn_type))
)
if show_anomalies:
    mask = mask & (df['is_anomaly'] == True)

filtered_df = df[mask]

# ── KPI CARDS ──
expenses     = filtered_df[filtered_df['transaction_type'] == 'debit']
income       = filtered_df[filtered_df['transaction_type'] == 'credit']
total_spent  = expenses['amount'].sum()
total_income = income['amount'].sum()
savings_rate = ((total_income - total_spent) / total_income * 100) if total_income > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Spent",  f"${total_spent:,.0f}")
col2.metric("Total Income", f"${total_income:,.0f}")
col3.metric("Savings Rate", f"{savings_rate:.1f}%")
col4.metric("Anomalies",    f"{int(filtered_df['is_anomaly'].sum())} txns")

st.divider()

# ── CHARTS ──
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📊 Spending by Category")
    cat_spend = expenses.groupby('category_id')['amount'].sum().sort_values(ascending=False)
    st.bar_chart(cat_spend)

with col_right:
    st.subheader("📈 Monthly Spending Trend")
    exp2 = expenses.copy()
    exp2['month'] = exp2['transaction_date'].dt.to_period('M').astype(str)
    monthly = exp2.groupby('month')['amount'].sum()
    st.line_chart(monthly)

st.divider()

# ── TOP MERCHANTS ──
st.subheader("🏪 Top 10 Merchants by Spend")
top_merchants = expenses.groupby('merchant')['amount'].sum().sort_values(ascending=False).head(10)
st.bar_chart(top_merchants)

st.divider()

# ── TRANSACTIONS TABLE ──
st.subheader(f"📋 Transactions ({len(filtered_df)} rows)")
st.dataframe(
    filtered_df[['transaction_date','merchant','amount','transaction_type','is_anomaly']]
    .sort_values('transaction_date', ascending=False),
    use_container_width=True
)

csv = filtered_df.to_csv(index=False)
st.download_button("⬇️ Download CSV", data=csv, file_name='transactions.csv', mime='text/csv')

st.divider()

# ── ADD NEW TRANSACTION ──
st.subheader("➕ Add New Transaction")

with st.form("add_transaction"):
    col1, col2 = st.columns(2)

    with col1:
        merchant    = st.text_input("Merchant Name", placeholder="e.g. Amazon, Swiggy")
        amount      = st.number_input("Amount (USD)", min_value=0.01, step=0.01)
        txn_type_in = st.selectbox("Transaction Type", ["debit", "credit"])

    with col2:
        txn_date    = st.date_input("Transaction Date")
        category    = st.selectbox("Category", [
            (1,  "Shopping"),
            (3,  "Food"),
            (4,  "Rent"),
            (5,  "Transport"),
            (6,  "Entertainment"),
            (7,  "Healthcare"),
            (9,  "Utilities"),
            (10, "Other")
        ], format_func=lambda x: x[1])
        description = st.text_input("Description (optional)")

    submitted = st.form_submit_button("💾 Save Transaction")

    if submitted:
        if merchant and amount > 0:
            conn = psycopg2.connect(
                host="localhost",
                database="finance_tracker",
                user="postgres",
                password="harini2325"
            )
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO transactions
                (category_id, merchant, amount, currency, transaction_date,
                 description, transaction_type, is_anomaly)
                VALUES (%s, %s, %s, 'USD', %s, %s, %s, %s)
            """, (
                category[0],
                merchant,
                amount,
                txn_date,
                description,
                txn_type_in,
                bool(amount > df['amount'].mean() * 2)
            ))
            conn.commit()
            cur.close()
            conn.close()
            st.success(f"✅ Saved: {merchant} — ${amount:.2f}")
            st.rerun()
        else:
            st.error("❌ Please fill Merchant and Amount!")