import streamlit as st
import pandas as pd
from db import models as db_models
from auth.login import logout_user
from ui.custom_css import custom_css

def customer_dashboard():
    """Customer dashboard with shopping and order tracking"""
    st.markdown(custom_css, unsafe_allow_html=True)
    
    # Header with logout
    col1, col2 = st.columns([4, 1])
    with col1:
        st.title("🛒 Customer Dashboard")
    with col2:
        if st.button("Logout", key="customer_logout"):
            logout_user()
    
    user = st.session_state['user']
    st.markdown(f"Welcome, **{user['first_name']}**!")
    st.markdown("---")
    
    # Sidebar navigation
    with st.sidebar:
        st.header("Navigation")
        menu = st.radio(
            "Select Option",
            ["Browse Medicines", "My Cart", "My Orders"],
            key="customer_menu"
        )
    
    if menu == "Browse Medicines":
        browse_medicines()
    elif menu == "My Cart":
        view_cart()
    elif menu == "My Orders":
        view_orders()

def browse_medicines():
    """Browse and search medicines"""
    st.subheader("💊 Browse Medicines")
    
    # Search functionality
    col1, col2 = st.columns([3, 1])
    with col1:
        search_query = st.text_input("🔍 Search medicines by name or category")
    with col2:
        category_filter = st.selectbox("Filter by Category", 
            ["All", "Pain Relief", "Antibiotic", "Antidiabetic", "Gastrointestinal", 
             "Cardiovascular", "Respiratory", "Other"])
    
    # Get drugs
    if search_query:
        drugs = db_models.search_drugs(search_query)
    else:
        drugs = db_models.get_all_drugs()
    
    # Filter by category
    if category_filter != "All":
        drugs = [d for d in drugs if d['category'] == category_filter]
    
    # Filter only available drugs
    drugs = [d for d in drugs if d['quantity'] > 0]
    
    if drugs:
        # Display drugs in a grid
        for i in range(0, len(drugs), 2):
            col1, col2 = st.columns(2)
            
            for idx, col in enumerate([col1, col2]):
                if i + idx < len(drugs):
                    drug = drugs[i + idx]
                    with col:
                        with st.container():
                            st.markdown(f"### {drug['drug_name']}")
                            st.write(f"**Generic:** {drug['generic_name'] or 'N/A'}")
                            st.write(f"**Category:** {drug['category']}")
                            st.write(f"**Form:** {drug['dosage_form']} - {drug['strength']}")
                            st.write(f"**Price:** ₹{drug['price']:.2f}")
                            
                            if drug['prescription_required']:
                                st.warning("⚕️ Prescription Required")
                            
                            # Expander for more details
                            with st.expander("View Details"):
                                st.write(f"**Description:** {drug['description'] or 'N/A'}")
                                st.write(f"**Side Effects:** {drug['side_effects'] or 'N/A'}")
                                st.write(f"**Storage:** {drug['storage_conditions'] or 'N/A'}")
                                st.write(f"**Stock:** {drug['quantity']} units")
                            
                            # Add to cart
                            qty = st.number_input(
                                "Quantity",
                                min_value=1,
                                max_value=int(drug['quantity']),
                                value=1,
                                key=f"qty_{drug['drug_id']}"
                            )
                            
                            if st.button("Add to Cart", key=f"add_{drug['drug_id']}"):
                                add_to_cart(drug, qty)
                                st.success(f"Added {qty} {drug['drug_name']} to cart!")
                            
                            st.markdown("---")
    else:
        st.info("No medicines found")

def add_to_cart(drug, quantity):
    """Add item to cart"""
    cart_item = {
        'drug_id': drug['drug_id'],
        'drug_name': drug['drug_name'],
        'strength': drug['strength'],
        'price': drug['price'],
        'quantity': quantity,
        'total': drug['price'] * quantity
    }
    
    # Check if item already in cart
    existing_item = next((item for item in st.session_state['cart'] 
                         if item['drug_id'] == drug['drug_id']), None)
    
    if existing_item:
        existing_item['quantity'] += quantity
        existing_item['total'] = existing_item['quantity'] * existing_item['price']
    else:
        st.session_state['cart'].append(cart_item)

def view_cart():
    """View and manage shopping cart"""
    st.subheader("🛒 My Cart")
    
    if st.session_state['cart']:
        # Display cart items
        for idx, item in enumerate(st.session_state['cart']):
            col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
            
            with col1:
                st.write(f"**{item['drug_name']}** ({item['strength']})")
            with col2:
                st.write(f"₹{item['price']:.2f}")
            with col3:
                st.write(f"x {item['quantity']}")
            with col4:
                st.write(f"₹{item['total']:.2f}")
            with col5:
                if st.button("Remove", key=f"remove_{idx}"):
                    st.session_state['cart'].pop(idx)
                    st.rerun()
        
        st.markdown("---")
        
        # Calculate total
        total_amount = sum(item['total'] for item in st.session_state['cart'])
        st.write(f"### Total: ₹{total_amount:.2f}")
        
        # Checkout
        st.subheader("Checkout")
        
        with st.form("checkout_form"):
            payment_method = st.selectbox("Payment Method", 
                ["Cash on Delivery", "Credit Card", "Debit Card", "UPI"])
            
            delivery_address = st.text_area("Delivery Address", 
                value=st.session_state['user'].get('address', ''))
            
            submit = st.form_submit_button("Place Order")
            
            if submit:
                if delivery_address:
                    order_id = db_models.create_order(
                        st.session_state['user']['user_id'],
                        st.session_state['cart'],
                        total_amount,
                        payment_method,
                        delivery_address
                    )
                    st.session_state['cart'] = []
                    st.success(f"✅ Order #{order_id} placed successfully!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("Please enter delivery address")
    else:
        st.info("Your cart is empty. Browse medicines to add items!")

def view_orders():
    """View order history"""
    st.subheader("📦 My Orders")
    
    orders = db_models.get_user_orders(st.session_state['user']['user_id'])
    
    if orders:
        for order in orders:
            with st.expander(f"Order #{order['order_id']} - {order['order_date'][:10]}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Status:** {order['status']}")
                with col2:
                    st.write(f"**Total:** ₹{order['total_amount']:.2f}")
                with col3:
                    st.write(f"**Payment:** {order['payment_method']}")
                
                st.write(f"**Delivery Address:** {order['delivery_address']}")
                
                # Order items
                st.write("**Items:**")
                items = db_models.get_order_items(order['order_id'])
                if items:
                    items_df = pd.DataFrame([dict(i) for i in items])
                    items_df = items_df[['drug_name', 'strength', 'quantity', 'price']]
                    items_df['total'] = items_df['quantity'] * items_df['price']
                    st.dataframe(items_df, use_container_width=True)
    else:
        st.info("No orders yet. Start shopping!")