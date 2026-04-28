# app.py
import streamlit as st

st.set_page_config(page_title="Concert Management Information System", layout="wide")

from modules import users, events, artists, tickets, reports

# ---------- NAVY BLUE & WHITE THEME CSS ----------
premium_css = """
<style>
    /* Main background */
    .stApp {
        background-color: #0B132B; /* Dark Navy */
        color: #FFFFFF;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #1C2541; /* Lighter Navy */
        color: #FFFFFF;
    }

    /* Headers */
    h1, h2, h3, h4 {
        color: #FFFFFF !important;
        font-family: 'Inter', sans-serif;
    }

    /* Text */
    .stMarkdown, p, label {
        color: #E0E0E0 !important;
    }

    /* Buttons */
    .stButton > button {
        background-color: #3A506B; /* Muted Blue/Navy */
        color: #FFFFFF;
        border-radius: 4px;
        border: 1px solid #FFFFFF;
        padding: 0.6em 1.2em;
        font-weight: 600;
        transition: all 0.2s ease-in-out;
    }

    .stButton > button:hover {
        background-color: #FFFFFF;
        color: #0B132B !important;
        border: 1px solid #0B132B;
    }

    /* Input fields */
    input, textarea, select {
        background-color: #1C2541 !important;
        color: #FFFFFF !important;
        border: 1px solid #3A506B !important;
        border-radius: 4px !important;
        padding: 0.5rem !important;
    }
    
    input:focus, textarea:focus, select:focus {
        border-color: #FFFFFF !important;
        box-shadow: 0 0 0 1px #FFFFFF !important;
    }

    /* DataFrames */
    .stDataFrame, .stTable {
        background-color: #1C2541 !important;
        color: #FFFFFF;
        border-radius: 4px;
        border: 1px solid #3A506B;
    }

    /* Metrics */
    .stMetric {
        background-color: #1C2541;
        border-radius: 4px;
        padding: 16px;
        border: 1px solid #3A506B;
    }

    /* Alerts */
    .stAlert {
        border-radius: 4px;
        border: none;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab"] {
        background-color: #1C2541;
        color: #E0E0E0;
        border-radius: 4px;
        padding: 8px 16px;
        margin-right: 4px;
        border: 1px solid transparent;
    }

    .stTabs [aria-selected="true"] {
        background-color: #3A506B !important;
        color: #FFFFFF !important;
        border-color: #3A506B !important;
    }

    /* Divider */
    hr {
        border-color: #3A506B;
        margin: 2rem 0;
    }
</style>
"""

def main():
    # Apply premium theme
    st.markdown(premium_css, unsafe_allow_html=True)
    
    st.title("Live Concert & Event Management System")
    st.markdown("##### Streamlining Event Operations and Bookings")
    st.divider()
    
    if not st.session_state.get('logged_in', False):
        users.login_screen()
        return

    # Sidebar navigation
    role = st.session_state.user['role']

    if role == 'customer':
        # Hide sidebar for customers
        st.markdown(
            """
            <style>
                [data-testid="collapsedControl"] {display: none;}
                [data-testid="stSidebar"] {display: none;}
            </style>
            """,
            unsafe_allow_html=True,
        )
        
        col1, col2 = st.columns([8, 1])
        with col1:
            st.markdown(f"#### Welcome, {st.session_state.user['username']}!")
        with col2:
            if st.button("Log Out", use_container_width=True):
                st.session_state.clear()
                st.rerun()
                
        tickets.tickets_page()
        return

    st.sidebar.title(f"Welcome, {st.session_state.user['username']}")
    
    # Role-based menu construction
    menu = []
    
    # Dashboard is for internal staff only
    if role in ('admin', 'event_manager', 'finance'):
        menu.append("Dashboard")
        
    if role in ('admin', 'event_manager'):
        menu.append("Event Management")
        menu.append("Artist & Venue Management")
        
    if role in ('admin', 'finance'):
        menu.append("Finance Management")
        
    # Reports for internal staff
    if role in ('admin', 'event_manager', 'finance'):
        menu.append("Reports")

    choice = st.sidebar.radio("Navigation Menu", menu)

    st.sidebar.divider()
    if st.sidebar.button("Log Out", use_container_width=True):
        st.session_state.clear()
        st.rerun()

    if choice == "Dashboard":
        reports.dashboard()
    elif choice == "Event Management":
        if role in ('admin', 'event_manager'):
            events.event_management_page()
        else:
            st.error("Access denied: Insufficient privileges to access Event Management.")
    elif choice == "Artist & Venue Management":
        artists.artist_venue_page()
    elif choice == "Reports":
        reports.reports_page()
    elif choice == "Finance Management":
        from modules import finance
        finance.finance_page()

if __name__ == "__main__":
    main()