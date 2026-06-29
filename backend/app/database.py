import os
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import random

# Path to the SQLite database file
DB_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
DB_PATH = os.path.join(DB_DIR, "sales.db")

def get_db_connection():
    """Returns a connection to the SQLite database."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(force_reseed=False):
    """Initializes the database schema and seeds sample enterprise data."""
    os.makedirs(DB_DIR, exist_ok=True)
    
    if os.path.exists(DB_PATH) and not force_reseed:
        print(f"Database already exists at {DB_PATH}. Skipping seeding.")
        return
        
    print("Initializing SQLite database with enterprise-grade sample data...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Drop existing tables if re-seeding
    cursor.execute("DROP TABLE IF EXISTS sales;")
    cursor.execute("DROP TABLE IF EXISTS inventory;")
    cursor.execute("DROP TABLE IF EXISTS marketing_campaigns;")
    
    # 2. Create tables
    cursor.execute("""
    CREATE TABLE sales (
        sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_date TEXT NOT NULL,
        region TEXT NOT NULL,
        product_category TEXT NOT NULL,
        product_name TEXT NOT NULL,
        revenue REAL NOT NULL,
        quantity INTEGER NOT NULL,
        customer_segment TEXT NOT NULL
    );
    """)
    
    cursor.execute("""
    CREATE TABLE inventory (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT NOT NULL,
        product_category TEXT NOT NULL,
        stock_level INTEGER NOT NULL,
        warehouse_location TEXT NOT NULL,
        unit_price REAL NOT NULL
    );
    """)
    
    cursor.execute("""
    CREATE TABLE marketing_campaigns (
        campaign_id INTEGER PRIMARY KEY AUTOINCREMENT,
        campaign_name TEXT NOT NULL,
        spend REAL NOT NULL,
        region TEXT NOT NULL,
        start_date TEXT NOT NULL,
        end_date TEXT NOT NULL,
        leads_generated INTEGER NOT NULL
    );
    """)
    
    # 3. Seed Inventory
    products = {
        "Electronics": [
            ("Quantum Laptop", 1200.00),
            ("Nebula Smartphone", 800.00),
            ("Aero Tablet", 450.00),
            ("Titan Monitor", 300.00),
            ("Pulse Smartwatch", 150.00)
        ],
        "Furniture": [
            ("Ergo Office Chair", 250.00),
            ("Apex Standing Desk", 600.00),
            ("Mod Sofa", 850.00),
            ("Oak Bookshelf", 180.00),
            ("Glass Coffee Table", 120.00)
        ],
        "Office Supplies": [
            ("Eco Notebook", 8.00),
            ("Premium Pen Set", 25.00),
            ("Heavy-duty Stapler", 15.00),
            ("Magnetic Whiteboard", 45.00),
            ("Desktop Organizer", 20.00)
        ]
    }
    
    warehouses = ["Chicago-East", "Dallas-South", "Seattle-West", "NewYork-North"]
    
    inventory_records = []
    for cat, prod_list in products.items():
        for prod_name, price in prod_list:
            stock = random.randint(50, 500)
            wh = random.choice(warehouses)
            cursor.execute(
                "INSERT INTO inventory (product_name, product_category, stock_level, warehouse_location, unit_price) VALUES (?, ?, ?, ?, ?)",
                (prod_name, cat, stock, wh, price)
            )
            inventory_records.append({
                "name": prod_name,
                "category": cat,
                "price": price
            })
            
    # 4. Seed Sales (Generating data over the last 18 months, up to today)
    regions = ["North", "South", "East", "West"]
    segments = ["Enterprise", "Mid-Market", "SMB"]
    
    start_date = datetime.now() - timedelta(days=540) # 1.5 years ago
    current_date = start_date
    today = datetime.now()
    
    sales_count = 0
    while current_date <= today:
        # Generate random number of transactions per day (between 2 and 15)
        daily_transactions = random.randint(3, 12)
        
        # We can simulate seasonality or regional performance shifts
        # E.g., Q4 has higher sales, North is stronger in Electronics
        month = current_date.month
        seasonality_factor = 1.3 if month in [11, 12] else (0.8 if month in [1, 2] else 1.0)
        
        for _ in range(int(daily_transactions * seasonality_factor)):
            region = random.choice(regions)
            segment = random.choices(segments, weights=[0.2, 0.4, 0.4])[0]
            
            # Select random category & product
            category = random.choice(list(products.keys()))
            prod_info = random.choice(products[category])
            prod_name = prod_info[0]
            unit_price = prod_info[1]
            
            # Quantities: SMB buys small, Enterprise buys large
            if segment == "Enterprise":
                quantity = random.randint(10, 50)
            elif segment == "Mid-Market":
                quantity = random.randint(3, 15)
            else: # SMB
                quantity = random.randint(1, 5)
                
            # Apply volume discount if buying in bulk
            discount = 0.9 if quantity >= 20 else (0.95 if quantity >= 10 else 1.0)
            revenue = round(quantity * unit_price * discount, 2)
            
            # Formulate sale date with random hour/minute
            h = random.randint(8, 19)
            m = random.randint(0, 59)
            sale_dt_str = current_date.replace(hour=h, minute=m).strftime("%Y-%m-%d %H:%M:%S")
            
            cursor.execute(
                "INSERT INTO sales (sale_date, region, product_category, product_name, revenue, quantity, customer_segment) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (sale_dt_str, region, category, prod_name, revenue, quantity, segment)
            )
            sales_count += 1
            
        current_date += timedelta(days=1)
        
    # 5. Seed Marketing Campaigns
    campaigns = [
        ("Q1 Digital Transformation Expo", 25000.00, "North", "2025-01-15", "2025-02-15", 350),
        ("SaaS Expansion Launch", 40000.00, "West", "2025-03-01", "2025-04-15", 620),
        ("Summer Office Reboot Promo", 15000.00, "South", "2025-06-01", "2025-07-31", 210),
        ("E-Commerce Flash Drive", 30000.00, "East", "2025-09-10", "2025-10-10", 490),
        ("EOY Enterprise Tech Drive", 55000.00, "West", "2025-11-01", "2025-12-15", 890),
        ("Q1 2026 Innovation Summit", 35000.00, "North", "2026-02-01", "2026-03-01", 520)
    ]
    
    for camp in campaigns:
        cursor.execute(
            "INSERT INTO marketing_campaigns (campaign_name, spend, region, start_date, end_date, leads_generated) VALUES (?, ?, ?, ?, ?, ?)",
            camp
        )
        
    conn.commit()
    conn.close()
    print(f"Database seeded successfully with {sales_count} sales transactions.")

def get_schema_info():
    """Returns a textual schema representation for the LLM prompt, and a structured representation for the UI."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = [row[0] for row in cursor.fetchall()]
    
    schema_text = ""
    schema_structured = {}
    
    for table in tables:
        cursor.execute(f"PRAGMA table_info({table});")
        cols = cursor.fetchall()
        
        col_details = []
        col_struct = []
        for col in cols:
            # col: (cid, name, type, notnull, dflt_value, pk)
            col_name = col[1]
            col_type = col[2]
            is_pk = "PRIMARY KEY" if col[5] else ""
            not_null = "NOT NULL" if col[3] else ""
            col_details.append(f"{col_name} {col_type} {is_pk} {not_null}".strip())
            col_struct.append({
                "name": col_name,
                "type": col_type,
                "primary_key": bool(col[5]),
                "nullable": not bool(col[3])
            })
            
        schema_text += f"Table: {table}\nColumns:\n"
        for detail in col_details:
            schema_text += f"  - {detail}\n"
            
        # Add sample data for schema context to help the LLM generate accurate joins or queries
        df_sample = pd.read_sql_query(f"SELECT * FROM {table} LIMIT 3", conn)
        schema_text += f"Sample Data:\n{df_sample.to_string(index=False)}\n\n"
        
        schema_structured[table] = col_struct
        
    conn.close()
    return schema_text, schema_structured

if __name__ == "__main__":
    # If run directly, force seed the database
    init_db(force_reseed=True)
    txt, struct = get_schema_info()
    print("\nDatabase Schema Info:")
    print(txt)
