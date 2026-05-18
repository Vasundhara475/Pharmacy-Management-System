import streamlit as st
import pandas as pd
from datetime import datetime
from db import models as db_models
from auth.login import logout_user
from ui.custom_css import custom_css

def admin_dashboard():
    """Admin dashboard with comprehensive management features"""
    st.markdown(custom_css, unsafe_allow_html=True)
    
    # Header with logout
    col1, col2 = st.columns([4, 1])
    with col1:
        st.title("🏥 Admin Dashboard")
    with col2:
        if st.button("Logout", key="admin_logout"):
            logout_user()
    
    st.markdown(f"Welcome, **{st.session_state['user']['first_name']}**!")
    st.markdown("---")
    
    # Sidebar navigation
    with st.sidebar:
        st.header("Navigation")
        menu = st.radio(
            "Select Option",
            ["Dashboard", "Manage Drugs", "Manage Orders", "Customers", 
             "Inventory Alerts", "Reports"],
            key="admin_menu"
        )
    
    if menu == "Dashboard":
        show_dashboard_overview()
    elif menu == "Manage Drugs":
        manage_drugs()
    elif menu == "Manage Orders":
        manage_orders()
    elif menu == "Customers":
        view_customers()
    elif menu == "Inventory Alerts":
        inventory_alerts()
    elif menu == "Reports":
        generate_reports()

def show_dashboard_overview():
    """Display dashboard statistics and metrics"""
    st.subheader("📊 Dashboard Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_drugs = db_models.get_total_drugs()
        st.metric("Total Drugs", total_drugs, delta="Active")
    
    with col2:
        total_customers = db_models.get_total_customers()
        st.metric("Total Customers", total_customers)
    
    with col3:
        pending_orders = db_models.get_pending_orders()
        st.metric("Pending Orders", pending_orders, delta="Processing")
    
    with col4:
        total_revenue = db_models.get_total_revenue()
        st.metric("Total Revenue", f"₹{total_revenue:.2f}")
    
    st.markdown("---")
    
    # Alerts
    col1, col2 = st.columns(2)
    
    with col1:
        low_stock = db_models.get_low_stock_count()
        if low_stock > 0:
            st.warning(f"⚠️ {low_stock} drugs are low on stock!")
    
    with col2:
        expired = db_models.get_expired_drugs_count()
        if expired > 0:
            st.error(f"🚨 {expired} drugs have expired!")
    
    # Top selling drugs
    st.subheader("🏆 Top Selling Drugs")
    top_drugs = db_models.get_top_selling_drugs(5)
    if top_drugs:
        df = pd.DataFrame(top_drugs, columns=['Drug Name', 'Total Sold'])
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No sales data available yet")

def manage_drugs():
    """Drug management interface"""
    st.subheader("💊 Manage Drugs")
    
    tab1, tab2, tab3 = st.tabs(["View All", "Add New", "Update/Delete"])
    
    with tab1:
        # Search functionality
        search_query = st.text_input("🔍 Search drugs by name, category, or generic name")
        
        if search_query:
            drugs = db_models.search_drugs(search_query)
        else:
            drugs = db_models.get_all_drugs()
        
        if drugs:
            df = pd.DataFrame([dict(d) for d in drugs])
            df = df[['drug_id', 'drug_name', 'generic_name', 'category', 'price', 
                    'quantity', 'exp_date', 'prescription_required']]
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No drugs found")
    
    with tab2:
        with st.form("add_drug_form"):
            st.write("**Add New Drug**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                drug_name = st.text_input("Drug Name*")
                generic_name = st.text_input("Generic Name")
                manufacturer = st.text_input("Manufacturer")
                category = st.selectbox("Category*", 
                    ["Pain Relief", "Antibiotic", "Antidiabetic", "Gastrointestinal", 
                     "Cardiovascular", "Respiratory", "Antihistamine", "Other"])
                dosage_form = st.selectbox("Dosage Form", 
                    ["Tablet", "Capsule", "Syrup", "Injection", "Cream", "Drops"])
            
            with col2:
                strength = st.text_input("Strength (e.g., 500mg)")
                price = st.number_input("Price (₹)*", min_value=0.0, step=0.1)
                quantity = st.number_input("Quantity*", min_value=0, step=1)
                reorder_level = st.number_input("Reorder Level", min_value=0, value=10, step=1)
                prescription_required = st.checkbox("Prescription Required")
            
            mfg_date = st.date_input("Manufacturing Date")
            exp_date = st.date_input("Expiry Date")
            description = st.text_area("Description")
            side_effects = st.text_area("Side Effects")
            storage = st.text_input("Storage Conditions")
            
            submit = st.form_submit_button("Add Drug")
            
            if submit:
                if drug_name and price >= 0 and quantity >= 0:
                    drug_data = (
                        drug_name, generic_name, manufacturer, category, dosage_form,
                        strength, price, quantity, reorder_level, 
                        mfg_date.strftime('%Y-%m-%d'), exp_date.strftime('%Y-%m-%d'),
                        description, side_effects, storage, int(prescription_required)
                    )
                    db_models.add_drug(drug_data)
                    st.success(f"✅ Drug '{drug_name}' added successfully!")
                    st.rerun()
                else:
                    st.error("Please fill all required fields")
    
    with tab3:
        drugs = db_models.get_all_drugs()
        if drugs:
            drug_options = {f"{d['drug_name']} ({d['drug_id']})": d['drug_id'] for d in drugs}
            selected_drug = st.selectbox("Select Drug to Update/Delete", list(drug_options.keys()))
            
            if selected_drug:
                drug_id = drug_options[selected_drug]
                drug = db_models.get_drug_by_id(drug_id)
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    with st.form("update_drug_form"):
                        st.write("**Update Drug Details**")
                        
                        ucol1, ucol2 = st.columns(2)
                        
                        with ucol1:
                            u_drug_name = st.text_input("Drug Name", value=drug['drug_name'])
                            u_generic_name = st.text_input("Generic Name", value=drug['generic_name'] or "")
                            u_manufacturer = st.text_input("Manufacturer", value=drug['manufacturer'] or "")
                            categories = ["Pain Relief", "Antibiotic", "Antidiabetic", "Gastrointestinal", 
                                        "Cardiovascular", "Respiratory", "Antihistamine", "Other"]
                            u_category = st.selectbox("Category", categories,
                                index=categories.index(drug['category']) if drug['category'] in categories else 7)
                        
                        with ucol2:
                            u_price = st.number_input("Price (₹)", min_value=0.0, value=float(drug['price']), step=0.1)
                            u_quantity = st.number_input("Quantity", min_value=0, value=int(drug['quantity']), step=1)
                            u_reorder_level = st.number_input("Reorder Level", min_value=0, 
                                                             value=int(drug['reorder_level']), step=1)
                            u_prescription = st.checkbox("Prescription Required", 
                                                        value=bool(drug['prescription_required']))
                        
                        u_strength = st.text_input("Strength", value=drug['strength'] or "")
                        dosage_forms = ["Tablet", "Capsule", "Syrup", "Injection", "Cream", "Drops"]
                        u_dosage_form = st.selectbox("Dosage Form", dosage_forms,
                            index=dosage_forms.index(drug['dosage_form']) if drug['dosage_form'] in dosage_forms else 0)
                        
                        u_exp_date = st.date_input("Expiry Date", 
                                                  value=datetime.strptime(drug['exp_date'], '%Y-%m-%d').date() 
                                                  if drug['exp_date'] else datetime.now().date())
                        
                        update_submit = st.form_submit_button("Update Drug")
                        
                        if update_submit:
                            update_data = (
                                u_drug_name, u_generic_name, u_manufacturer, u_category, u_dosage_form,
                                u_strength, u_price, u_quantity, u_reorder_level,
                                drug['mfg_date'], u_exp_date.strftime('%Y-%m-%d'),
                                drug['description'], drug['side_effects'], drug['storage_conditions'],
                                int(u_prescription)
                            )
                            db_models.update_drug(drug_id, update_data)
                            st.success("✅ Drug updated successfully!")
                            st.rerun()
                
                with col2:
                    st.write("")
                    st.write("")
                    if st.button("🗑️ Delete Drug", type="primary"):
                        db_models.delete_drug(drug_id)
                        st.success("✅ Drug deleted!")
                        st.rerun()

def manage_orders():
    """Order management interface"""
    st.subheader("📦 Manage Orders")
    
    orders = db_models.get_all_orders()
    
    if orders:
        for order in orders:
            with st.expander(f"Order #{order['order_id']} - {order['username']} - ₹{order['total_amount']:.2f}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Customer:** {order['first_name']} {order['last_name']}")
                    st.write(f"**Date:** {order['order_date']}")
                
                with col2:
                    st.write(f"**Status:** {order['status']}")
                    st.write(f"**Payment:** {order['payment_method']}")
                
                with col3:
                    new_status = st.selectbox(
                        "Update Status",
                        ["Pending", "Processing", "Shipped", "Delivered", "Cancelled"],
                        index=["Pending", "Processing", "Shipped", "Delivered", "Cancelled"].index(order['status']),
                        key=f"status_{order['order_id']}"
                    )
                    if st.button("Update", key=f"update_{order['order_id']}"):
                        db_models.update_order_status(order['order_id'], new_status)
                        st.success("Status updated!")
                        st.rerun()
                
                st.write("**Delivery Address:**", order['delivery_address'])
                
                # Order items
                st.write("**Items:**")
                items = db_models.get_order_items(order['order_id'])
                if items:
                    items_df = pd.DataFrame([dict(i) for i in items])
                    items_df = items_df[['drug_name', 'strength', 'quantity', 'price']]
                    items_df['total'] = items_df['quantity'] * items_df['price']
                    st.dataframe(items_df, use_container_width=True)
    else:
        st.info("No orders yet")

def view_customers():
    """View all customers"""
    st.subheader("👥 Customers")
    
    customers = db_models.get_all_customers()
    
    if customers:
        df = pd.DataFrame([dict(c) for c in customers])
        df = df[['user_id', 'username', 'first_name', 'last_name', 'email', 'phone', 'created_at']]
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No customers registered yet")

def inventory_alerts():
    """Display inventory alerts"""
    st.subheader("⚠️ Inventory Alerts")
    
    tab1, tab2, tab3 = st.tabs(["Low Stock", "Expired", "Expiring Soon"])
    
    with tab1:
        low_stock = db_models.get_low_stock_drugs()
        if low_stock:
            st.warning(f"**{len(low_stock)} drugs are low on stock!**")
            df = pd.DataFrame([dict(d) for d in low_stock])
            df = df[['drug_name', 'quantity', 'reorder_level', 'category']]
            st.dataframe(df, use_container_width=True)
        else:
            st.success("✅ All drugs are sufficiently stocked")
    
    with tab2:
        expired = db_models.get_expired_drugs()
        if expired:
            st.error(f"**{len(expired)} drugs have expired!**")
            df = pd.DataFrame([dict(d) for d in expired])
            df = df[['drug_name', 'exp_date', 'quantity', 'category']]
            st.dataframe(df, use_container_width=True)
        else:
            st.success("✅ No expired drugs")
    
    with tab3:
        expiring = db_models.get_expiring_soon_drugs(30)
        if expiring:
            st.warning(f"**{len(expiring)} drugs expiring in next 30 days!**")
            df = pd.DataFrame([dict(d) for d in expiring])
            df = df[['drug_name', 'exp_date', 'quantity', 'category']]
            st.dataframe(df, use_container_width=True)
        else:
            st.success("✅ No drugs expiring soon")

def generate_reports():
    """Generate various reports"""
    st.subheader("📈 Reports")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Total Revenue", f"₹{db_models.get_total_revenue():.2f}")
        st.metric("Monthly Revenue", f"₹{db_models.get_revenue_by_period('month'):.2f}")
    
    with col2:
        st.metric("Weekly Revenue", f"₹{db_models.get_revenue_by_period('week'):.2f}")
        st.metric("Total Orders", len(db_models.get_all_orders()))
    
    st.markdown("---")
    
    # Top selling drugs
    st.write("**Top 10 Selling Drugs**")
    top_drugs = db_models.get_top_selling_drugs(10)
    if top_drugs:
        df = pd.DataFrame(top_drugs, columns=['Drug Name', 'Total Sold'])
        st.bar_chart(df.set_index('Drug Name'))
    else:
        st.info("No sales data available")