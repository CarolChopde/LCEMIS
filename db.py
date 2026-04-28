# db.py
import mysql.connector
import streamlit as st

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',          # your MySQL user
    'password': 'chriscarol13',   # your MySQL password
    'database': 'lcemi_mis'
}

def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)

        if "db_connected" not in st.session_state:
            st.session_state.db_connected = True
            st.success("✅ Database connected successfully!")

        return conn

    except mysql.connector.Error as e:
        st.error(f"❌ Database connection failed: {e}")
        return None