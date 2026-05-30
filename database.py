import sqlite3

DB_NAME = "travel_plan.db"


# =========================
# CONNECTION FUNCTION
# =========================
def get_connection():
    conn = sqlite3.connect(DB_NAME, timeout=30)
    return conn


# =========================
# CREATE TABLES (AUTO RUN)
# =========================
def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id TEXT,
        user_email TEXT NOT NULL,
        flight_no TEXT,
        from_city TEXT,
        to_city TEXT,
        travel_date TEXT,
        amount REAL,
        status TEXT DEFAULT 'BOOKED'
    )
    """)

    conn.commit()
    conn.close()


# =========================
# INSERT BOOKING
# =========================
def insert_booking(user_email, flight_no, from_city, to_city, travel_date, amount):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO bookings (
            user_email, flight_no, from_city, to_city,
            travel_date, amount, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user_email,
        flight_no,
        from_city,
        to_city,
        travel_date,
        amount,
        "BOOKED"
    ))

    conn.commit()
    conn.close()


# =========================
# GET USER BOOKINGS
# =========================
def get_bookings(user_email):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT * FROM bookings
        WHERE user_email=?
        ORDER BY id DESC
    """, (user_email,))

    rows = cur.fetchall()
    conn.close()

    return rows


# =========================
# CANCEL BOOKING
# =========================
def cancel_booking(booking_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE bookings
        SET status='CANCELLED'
        WHERE id=?
    """, (booking_id,))

    conn.commit()
    conn.close()


# =========================
# AUTO CREATE TABLE ON IMPORT
# =========================
create_tables()