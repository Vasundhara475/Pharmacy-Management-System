import streamlit as st

def home_page():
    """Display home page with login and registration"""
    # Import inside function to avoid circular imports
    from ui.custom_css import custom_css
    from auth.login import login_user
    from auth.register import register_user
    
    st.markdown(custom_css, unsafe_allow_html=True)
    
    # Header
    st.title("💊 Pharmacy Management System")
    st.markdown("---")
    
    # Create tabs for Login and Register
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
    
    # Login Tab
    with tab1:
        st.subheader("Login to Your Account")
        
        with st.form("login_form"):
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            submit = st.form_submit_button("Login", use_container_width=True)
            
            if submit:
                if username and password:
                    if login_user(username, password):
                        st.success("✅ Login successful!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password")
                else:
                    st.warning("⚠️ Please enter both username and password")
        
        st.info("**Default Admin Credentials:**\n\n👤 Username: `admin`\n\n🔑 Password: `admin123`")
    
    # Register Tab
    with tab2:
        st.subheader("Create New Account")
        
        with st.form("register_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                new_first_name = st.text_input("First Name *", key="reg_first_name")
                new_last_name = st.text_input("Last Name *", key="reg_last_name")
                new_username = st.text_input("Username *", key="reg_username")
            
            with col2:
                new_email = st.text_input("Email *", key="reg_email")
                new_phone = st.text_input("Phone *", key="reg_phone")
                new_password = st.text_input("Password *", type="password", key="reg_password")
            
            confirm_password = st.text_input("Confirm Password *", type="password", key="reg_confirm")
            
            st.caption("* Required fields")
            
            register_submit = st.form_submit_button("Register", use_container_width=True)
            
            if register_submit:
                if not all([new_username, new_email, new_first_name, new_last_name, new_phone, new_password]):
                    st.warning("⚠️ Please fill all required fields")
                elif new_password != confirm_password:
                    st.error("❌ Passwords do not match")
                elif len(new_password) < 6:
                    st.error("❌ Password must be at least 6 characters")
                else:
                    success, message = register_user(
                        new_username, new_password, new_email, 
                        new_phone, new_first_name, new_last_name
                    )
                    if success:
                        st.success(f"✅ {message}! Please switch to Login tab.")
                        st.balloons()
                    else:
                        st.error(f"❌ {message}")
    
    # Features section
    st.markdown("---")
    st.subheader("🌟 System Features")
    
    feat_col1, feat_col2, feat_col3 = st.columns(3)
    
    with feat_col1:
        st.markdown("""
        #### 👥 For Customers
        - 🔍 Browse medicines
        - 🛒 Add to cart
        - 📦 Place orders
        - 📊 Track order status
        - 📜 View order history
        """)
    
    with feat_col2:
        st.markdown("""
        #### 👨‍💼 For Admins
        - 💊 Manage inventory
        - 📉 Track low stock
        - ⏰ Monitor expiry dates
        - 📋 Process orders
        - 📈 Generate reports
        """)
    
    with feat_col3:
        st.markdown("""
        #### ⚡ Advanced Features
        - 🔄 Real-time inventory
        - ⚠️ Expiry alerts
        - 📊 Sales analytics
        - 💳 Secure payments
        - 🔐 User authentication
        """)