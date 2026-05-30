import sqlite3

DB_NAME = "travel_plan.db"

try:
    conn = sqlite3.connect(DB_NAME, timeout=30)
    cursor = conn.cursor()
except Exception as e:
    print("Database Connection Error:", e)
    conn = None
    cursor = None
