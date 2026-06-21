import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="finance_tracker",
    user="postgres",
    password="harini2325"  # ← replace with your PostgreSQL password
)

print("✅ Connected to finance_tracker successfully!")
conn.close()