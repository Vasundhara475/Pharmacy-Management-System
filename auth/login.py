import streamlit as st

def login_user(username, password):
    """Authenticate user and create session"""
    # Import inside function to avoid circular imports
    from auth.password_utils import verify_password
    from db.connection import get_db_connection
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cur.fetchone()
        conn.close()
        
        if user:
            # Get the stored hashed password
            stored_password = user['password']
            
            # Verify the password
            if verify_password(password, stored_password):
                # Create session
                st.session_state['user'] = dict(user)
                st.session_state['role'] = user['role']
                return True
            else:
                return False
        else:
            return False
    except Exception as e:
        st.error(f"Login error: {str(e)}")
        return False

def logout_user():
    """Clear user session"""
    st.session_state['user'] = None
    st.session_state['role'] = None
    st.session_state['cart'] = []
    st.rerun()
