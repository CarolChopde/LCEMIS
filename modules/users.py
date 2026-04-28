# modules/users.py
import streamlit as st
from db import get_connection

def authenticate(username, password):
    """Verify credentials. Returns user dict or None."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT user_id, username, role FROM users WHERE username=%s AND password_hash=%s",
                   (username, password))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user

def login_screen():
    """Show login form."""
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.container(border=True):
            st.markdown("<h3 style='text-align: center;'>Authentication</h3>", unsafe_allow_html=True)
            st.markdown("<p style='text-align: center; color: #E0E0E0;'>Please enter your credentials to access the system.</p>", unsafe_allow_html=True)
            st.divider()
            
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Authenticate", use_container_width=True):
                user = authenticate(username, password)
                if user:
                    st.session_state['logged_in'] = True
                    st.session_state['user'] = user
                    st.success(f"Authentication successful. Welcome, {user['username']} ({user['role']}).")
                    st.rerun()
                else:
                    st.error("Invalid credentials provided. Please verify and try again.")
