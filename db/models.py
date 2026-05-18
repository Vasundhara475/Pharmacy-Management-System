from db.connection import get_db_connection
from datetime import datetime, timedelta

# Dashboard Statistics
def get_total_drugs():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM drugs")
    count = cur.fetchone()[0]
    conn.close()
    return count

def get_total_customers():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users WHERE role = 'customer'")
    count = cur.fetchone()[0]
    conn.close()
    return count

def get_pending_orders():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM orders WHERE status = 'Pending'")
    count = cur.fetchone()[0]
    conn.close()
    return count

def get_low_stock_count():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM drugs WHERE quantity <= reorder_level")
    count = cur.fetchone()[0]
    conn.close()
    return count

def get_expired_drugs_count():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM drugs WHERE exp_date <= date('now')")
    count = cur.fetchone()[0]
    conn.close()
    return count

# Drug Operations
def get_all_drugs():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM drugs ORDER BY drug_name")
    drugs = cur.fetchall()
    conn.close()
    return drugs

def get_drug_by_id(drug_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM drugs WHERE drug_id = ?", (drug_id,))
    drug = cur.fetchone()
    conn.close()
    return drug

def add_drug(drug_data):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO drugs (drug_name, generic_name, manufacturer, category, dosage_form,
                          strength, price, quantity, reorder_level, mfg_date, exp_date,
                          description, side_effects, storage_conditions, prescription_required)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, drug_data)
    conn.commit()
    conn.close()

def update_drug(drug_id, drug_data):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE drugs SET drug_name=?, generic_name=?, manufacturer=?, category=?,
                        dosage_form=?, strength=?, price=?, quantity=?, reorder_level=?,
                        mfg_date=?, exp_date=?, description=?, side_effects=?,
                        storage_conditions=?, prescription_required=?
        WHERE drug_id=?
    """, (*drug_data, drug_id))
    conn.commit()
    conn.close()

def delete_drug(drug_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM drugs WHERE drug_id = ?", (drug_id,))
    conn.commit()
    conn.close()

def search_drugs(query):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM drugs 
        WHERE drug_name LIKE ? OR generic_name LIKE ? OR category LIKE ?
    """, (f'%{query}%', f'%{query}%', f'%{query}%'))
    drugs = cur.fetchall()
    conn.close()
    return drugs

def get_low_stock_drugs():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM drugs WHERE quantity <= reorder_level")
    drugs = cur.fetchall()
    conn.close()
    return drugs

def get_expired_drugs():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM drugs WHERE exp_date <= date('now')")
    drugs = cur.fetchall()
    conn.close()
    return drugs

def get_expiring_soon_drugs(days=30):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM drugs 
        WHERE exp_date <= date('now', '+' || ? || ' days')
        AND exp_date > date('now')
    """, (days,))
    drugs = cur.fetchall()
    conn.close()
    return drugs

# Order Operations
def get_all_orders():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT o.*, u.username, u.first_name, u.last_name 
        FROM orders o
        JOIN users u ON o.user_id = u.user_id
        ORDER BY o.order_date DESC
    """)
    orders = cur.fetchall()
    conn.close()
    return orders

def get_user_orders(user_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE user_id = ? ORDER BY order_date DESC", (user_id,))
    orders = cur.fetchall()
    conn.close()
    return orders

def get_order_items(order_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT oi.*, d.drug_name, d.strength 
        FROM order_items oi
        JOIN drugs d ON oi.drug_id = d.drug_id
        WHERE oi.order_id = ?
    """, (order_id,))
    items = cur.fetchall()
    conn.close()
    return items

def create_order(user_id, cart_items, total_amount, payment_method, delivery_address):
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Create order
    cur.execute("""
        INSERT INTO orders (user_id, total_amount, payment_method, delivery_address)
        VALUES (?, ?, ?, ?)
    """, (user_id, total_amount, payment_method, delivery_address))
    order_id = cur.lastrowid
    
    # Add order items and update stock
    for item in cart_items:
        cur.execute("""
            INSERT INTO order_items (order_id, drug_id, quantity, price)
            VALUES (?, ?, ?, ?)
        """, (order_id, item['drug_id'], item['quantity'], item['price']))
        
        cur.execute("""
            UPDATE drugs SET quantity = quantity - ? WHERE drug_id = ?
        """, (item['quantity'], item['drug_id']))
    
    conn.commit()
    conn.close()
    return order_id

def update_order_status(order_id, status):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE orders SET status = ? WHERE order_id = ?", (status, order_id))
    conn.commit()
    conn.close()

# User Operations
def get_all_customers():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE role = 'customer'")
    customers = cur.fetchall()
    conn.close()
    return customers

# Sales and Revenue
def get_total_revenue():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT SUM(total_amount) FROM orders WHERE status != 'Cancelled'")
    revenue = cur.fetchone()[0] or 0
    conn.close()
    return revenue

def get_revenue_by_period(period='month'):
    conn = get_db_connection()
    cur = conn.cursor()
    if period == 'month':
        cur.execute("""
            SELECT SUM(total_amount) FROM orders 
            WHERE strftime('%Y-%m', order_date) = strftime('%Y-%m', 'now')
            AND status != 'Cancelled'
        """)
    elif period == 'week':
        cur.execute("""
            SELECT SUM(total_amount) FROM orders 
            WHERE date(order_date) >= date('now', '-7 days')
            AND status != 'Cancelled'
        """)
    revenue = cur.fetchone()[0] or 0
    conn.close()
    return revenue

def get_top_selling_drugs(limit=5):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT d.drug_name, SUM(oi.quantity) as total_sold
        FROM order_items oi
        JOIN drugs d ON oi.drug_id = d.drug_id
        GROUP BY d.drug_id
        ORDER BY total_sold DESC
        LIMIT ?
    """, (limit,))
    drugs = cur.fetchall()
    conn.close()
    return drugs
