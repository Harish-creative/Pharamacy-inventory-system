"""
Pharmacy Inventory Management System
Database initialization and schema
"""
import sqlite3
from werkzeug.security import generate_password_hash

DB_PATH = "pharmacy.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user'
);

CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contact TEXT,
    email TEXT,
    address TEXT
);

CREATE TABLE IF NOT EXISTS medicines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    quantity INTEGER NOT NULL DEFAULT 0,
    price REAL NOT NULL,
    expiry_date TEXT NOT NULL,
    supplier_id INTEGER,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
);

CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_date TEXT NOT NULL,
    total REAL NOT NULL,
    user_id INTEGER,
    customer_name TEXT DEFAULT 'Walk-in',
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS sale_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_id INTEGER NOT NULL,
    medicine_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    FOREIGN KEY (sale_id) REFERENCES sales(id),
    FOREIGN KEY (medicine_id) REFERENCES medicines(id)
);
"""

SEED_DATA = """
INSERT OR IGNORE INTO users (username, password, role) VALUES
    ('admin', '{admin_hash}', 'admin'),
    ('pharmacist', '{user_hash}', 'user');

INSERT OR IGNORE INTO suppliers (name, contact, email, address) VALUES
    ('MedSupply Co.', '555-0101', 'contact@medsupply.com', '123 Pharma St'),
    ('HealthDist Inc.', '555-0102', 'info@healthdist.com', '456 Health Ave'),
    ('PharmaWholesale', '555-0103', 'sales@pharmawholesale.com', '789 Wholesale Blvd');

INSERT OR IGNORE INTO medicines (name, category, quantity, price, expiry_date, supplier_id) VALUES
    ('Paracetamol 500mg', 'Analgesic', 150, 2.50, '2026-06-30', 1),
    ('Amoxicillin 250mg', 'Antibiotic', 8, 12.00, '2025-03-15', 2),
    ('Ibuprofen 400mg', 'Anti-inflammatory', 75, 4.00, '2025-12-31', 1),
    ('Cetirizine 10mg', 'Antihistamine', 5, 3.50, '2025-02-28', 3),
    ('Metformin 500mg', 'Antidiabetic', 200, 6.00, '2026-09-30', 2),
    ('Omeprazole 20mg', 'Antacid', 60, 8.50, '2026-01-15', 1),
    ('Aspirin 75mg', 'Analgesic', 3, 1.50, '2025-01-10', 3),
    ('Vitamin C 500mg', 'Supplement', 120, 5.00, '2026-12-31', 2);
"""

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db()
    conn.executescript(SCHEMA)
    seed = SEED_DATA.format(
        admin_hash=generate_password_hash("admin123"),
        user_hash=generate_password_hash("user123")
    )
    conn.executescript(seed)
    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()
