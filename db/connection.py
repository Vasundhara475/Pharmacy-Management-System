import sqlite3
import os

def get_db_connection():
    """Get database connection"""
    db_path = os.path.join(os.path.dirname(__file__), '..', 'pharmacy.db')
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize database with tables and sample data"""
    db_path = os.path.join(os.path.dirname(__file__), '..', 'pharmacy.db')
    
    # Check if database already exists
    db_exists = os.path.exists(db_path)
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # If database exists, just check if tables exist
    if db_exists:
        try:
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
            if cur.fetchone():
                # Database already initialized
                conn.close()
                return
        except:
            pass
    
    # Drop existing tables if they exist to avoid schema conflicts
    try:
        cur.execute("DROP TABLE IF EXISTS order_items")
        cur.execute("DROP TABLE IF EXISTS orders")
        cur.execute("DROP TABLE IF EXISTS prescriptions")
        cur.execute("DROP TABLE IF EXISTS drug_interactions")
        cur.execute("DROP TABLE IF EXISTS drugs")
        cur.execute("DROP TABLE IF EXISTS users")
        cur.execute("DROP TABLE IF EXISTS customers")
    except:
        pass
    
    # Create users table
    cur.execute("""
        CREATE TABLE users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password BLOB NOT NULL,
            email TEXT UNIQUE,
            phone TEXT,
            first_name TEXT,
            last_name TEXT,
            address TEXT,
            role TEXT DEFAULT 'customer',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create drugs table
    cur.execute("""
        CREATE TABLE drugs (
            drug_id INTEGER PRIMARY KEY AUTOINCREMENT,
            drug_name TEXT NOT NULL,
            generic_name TEXT,
            manufacturer TEXT,
            category TEXT,
            dosage_form TEXT,
            strength TEXT,
            price REAL NOT NULL,
            quantity INTEGER DEFAULT 0,
            reorder_level INTEGER DEFAULT 10,
            mfg_date DATE,
            exp_date DATE,
            description TEXT,
            side_effects TEXT,
            storage_conditions TEXT,
            prescription_required INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create orders table
    cur.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_amount REAL,
            status TEXT DEFAULT 'Pending',
            payment_method TEXT,
            delivery_address TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)
    
    # Create order_items table
    cur.execute("""
        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            drug_id INTEGER,
            quantity INTEGER,
            price REAL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (drug_id) REFERENCES drugs(drug_id)
        )
    """)
    
    # Insert default admin
    import bcrypt
    admin_pass = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt())
    
    # Store as string (UTF-8 decoded) for consistency
    if isinstance(admin_pass, bytes):
        admin_pass = admin_pass.decode('utf-8')
    
    cur.execute(
        "INSERT INTO users (username, password, email, first_name, last_name, role) VALUES (?, ?, ?, ?, ?, ?)",
        ('admin', admin_pass, 'admin@pharmacy.com', 'Admin', 'User', 'admin')
    )
    
    # Insert sample drugs - one by one to avoid errors
    sample_drugs = [
        ('Paracetamol', 'Acetaminophen', 'PharmaCo', 'Pain Relief', 'Tablet', '500mg', 
         5.00, 100, 20, '2024-01-01', '2026-12-31', 'Pain and fever relief', 
         'Nausea, allergic reactions', 'Room temperature', 0),
        ('Amoxicillin', 'Amoxicillin', 'MediLife', 'Antibiotic', 'Capsule', '250mg',
         15.00, 50, 15, '2024-03-01', '2026-06-30', 'Bacterial infection treatment',
         'Diarrhea, nausea, rash', 'Cool, dry place', 1),
        ('Ibuprofen', 'Ibuprofen', 'HealthPlus', 'Pain Relief', 'Tablet', '400mg',
         8.00, 80, 20, '2024-02-01', '2027-01-31', 'Anti-inflammatory pain reliever',
         'Stomach upset, dizziness', 'Room temperature', 0),
        ('Omeprazole', 'Omeprazole', 'GastroMed', 'Gastrointestinal', 'Capsule', '20mg',
         12.00, 60, 15, '2024-04-01', '2026-09-30', 'Reduces stomach acid',
         'Headache, nausea, diarrhea', 'Room temperature', 0),
        ('Metformin', 'Metformin HCl', 'DiabCare', 'Antidiabetic', 'Tablet', '500mg',
         10.00, 70, 20, '2024-01-15', '2026-12-31', 'Type 2 diabetes management',
         'Nausea, diarrhea, stomach pain', 'Room temperature', 1),
        ('Aspirin', 'Acetylsalicylic Acid', 'PharmaCo', 'Pain Relief', 'Tablet', '75mg',
         3.50, 150, 30, '2024-02-01', '2027-02-28', 'Blood thinner and pain relief',
         'Stomach bleeding, nausea', 'Room temperature', 0),
        ('Ciprofloxacin', 'Ciprofloxacin', 'MediLife', 'Antibiotic', 'Tablet', '500mg',
         20.00, 40, 10, '2024-05-01', '2026-08-31', 'Treats bacterial infections',
         'Diarrhea, dizziness, headache', 'Room temperature', 1),
        ('Loratadine', 'Loratadine', 'AllergyFree', 'Antihistamine', 'Tablet', '10mg',
         6.00, 90, 20, '2024-03-15', '2027-03-31', 'Allergy relief',
         'Drowsiness, dry mouth', 'Room temperature', 0),
        ('Atorvastatin', 'Atorvastatin', 'CardioHealth', 'Cardiovascular', 'Tablet', '10mg',
         18.00, 55, 15, '2024-04-01', '2026-10-31', 'Cholesterol management',
         'Muscle pain, nausea', 'Room temperature', 1),
        ('Cetirizine', 'Cetirizine HCl', 'AllergyFree', 'Antihistamine', 'Tablet', '10mg',
         5.50, 110, 25, '2024-01-20', '2027-01-31', 'Allergy and cold relief',
         'Drowsiness, dry mouth', 'Room temperature', 0),
    ]
    
    for drug in sample_drugs:
        try:
            cur.execute("""
                INSERT INTO drugs (drug_name, generic_name, manufacturer, category, dosage_form,
                                 strength, price, quantity, reorder_level, mfg_date, exp_date,
                                 description, side_effects, storage_conditions, prescription_required)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, drug)
        except Exception as e:
            print(f"Error inserting drug: {e}")
            continue
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")