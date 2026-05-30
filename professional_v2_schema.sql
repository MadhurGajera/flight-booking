CREATE TABLE users(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 full_name TEXT NOT NULL,
 email TEXT UNIQUE NOT NULL,
 mobile TEXT UNIQUE,
 password_hash TEXT NOT NULL,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE bookings(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 pnr TEXT UNIQUE,
 user_id INTEGER,
 flight_no TEXT,
 from_city TEXT,
 to_city TEXT,
 travel_date TEXT,
 amount REAL,
 status TEXT DEFAULT 'BOOKED'
);

CREATE TABLE payments(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 booking_id INTEGER,
 payment_method TEXT,
 amount REAL,
 payment_status TEXT,
 transaction_ref TEXT
);
