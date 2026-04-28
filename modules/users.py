# modules/users.py
import streamlit as st
from db import get_connection

def authenticate(username, password):
    """Verify credentials. Returns user dict or None."""
    # Temporarily bypassed for deployment
    return {
        "user_id": 1,
        "username": username if username else "admin_demo",
        "role": "admin"
    }

def login_screen():
    """Show login form."""
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.container(border=True):
            st.markdown("<h3 style='text-align: center;'>Demo Authentication</h3>", unsafe_allow_html=True)
            st.markdown("<p style='text-align: center; color: #E0E0E0;'>Database check bypassed for deployment. Choose a role.</p>", unsafe_allow_html=True)
            st.divider()
            
            def do_login(role, user_id, name):
                st.session_state['logged_in'] = True
                st.session_state['user'] = {
                    "user_id": user_id,
                    "username": name,
                    "role": role
                }
                st.rerun()

            if st.button("Log in as Administrator", use_container_width=True, type="primary"):
                do_login("admin", 1, "admin")
            if st.button("Log in as Event Manager", use_container_width=True):
                do_login("event_manager", 2, "event_mgr")
            if st.button("Log in as Finance", use_container_width=True):
                do_login("finance", 3, "finance")
            if st.button("Log in as Customer", use_container_width=True):
                do_login("customer", 4, "john_doe")
