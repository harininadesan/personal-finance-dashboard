# 💰 Personal Finance Dashboard

An end-to-end data analytics project built with Python, PostgreSQL, and Streamlit.

## 📊 Features
- Analyzes 806 real financial transactions (2018–2019)
- Interactive filters by date, type, and anomalies
- KPI metrics: Total Spent, Income, Savings Rate
- Anomaly detection (flags unusual transactions)
- Add new transactions directly from the dashboard
- Download filtered data as CSV

## 🛠️ Tech Stack
- **Python** — pandas, SQLAlchemy, psycopg2
- **PostgreSQL** — relational database with 3 tables
- **Streamlit** — interactive web dashboard

## 📈 Key Insights
- Total Spent: $96,084
- Total Income: $124,270
- Savings Rate: 22.7%
- Anomalies Detected: 112 transactions

## 🚀 How to Run
1. Clone the repo
2. Install: `pip install -r requirements.txt`
3. Set up PostgreSQL and run `schema.sql`
4. Add your DB password to `.env`
5. Run: `python -m streamlit run dashboard.py`