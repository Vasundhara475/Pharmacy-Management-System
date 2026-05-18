import streamlit as st

if __name__ == "__main__":
    st.set_page_config(
        page_title="Pharmacy Management System",
        page_icon="💊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state FIRST
    if 'user' not in st.session_state:
        st.session_state['user'] = None
    if 'role' not in st.session_state:
        st.session_state['role'] = None
    if 'cart' not in st.session_state:
        st.session_state['cart'] = []
    
    # Initialize database (import here to avoid circular imports)
    from db.connection import init_database
    init_database()
    
    # Import page functions only when needed
    if st.session_state['user'] is None:
        from ui.home import home_page
        home_page()
    else:
        if st.session_state['role'] == 'admin':
            from ui.admin_dashboard import admin_dashboard
            admin_dashboard()
        else:
            from ui.customer_dashboard import customer_dashboard
            customer_dashboard()