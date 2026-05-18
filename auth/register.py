import streamlit as st

def register_user(username, password, email, phone, first_name, last_name):
    """Register a new user"""
    # Import inside function to avoid circular imports
    from auth.password_utils import hash_password
    from db.connection import get_db_connection
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Check if username exists
        cur.execute("SELECT * FROM users WHERE username = ?", (username,))
        if cur.fetchone():
            conn.close()
            return False, "Username already exists"
        
        # Check if email exists
        cur.execute("SELECT * FROM users WHERE email = ?", (email,))
        if cur.fetchone():
            conn.close()
            return False, "Email already exists"
        
        # Hash password and decode to string for storage
        hashed_pw = hash_password(password)
        if isinstance(hashed_pw, bytes):
            hashed_pw = hashed_pw.decode('utf-8')
        
        # Insert new user
        cur.execute("""
            INSERT INTO users (username, password, email, phone, first_name, last_name, role)
            VALUES (?, ?, ?, ?, ?, ?, 'customer')
        """, (username, hashed_pw, email, phone, first_name, last_name))
        
        conn.commit()
        conn.close()
        return True, "Registration successful"
    except Exception as e:
        return False, f"Error: {str(e)}"