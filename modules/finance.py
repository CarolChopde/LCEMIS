# modules/finance.py
import streamlit as st
import pandas as pd
from db import get_connection

def add_expense():
    st.subheader("Add Expense")
    conn = get_connection()
    events = pd.read_sql("SELECT event_id, name FROM events WHERE status='approved'", conn)
    if events.empty:
        st.info("No approved events to add expenses.")
        return
    with st.container(border=True):
        event_choice = st.selectbox("Event", events['name'])
        event_id = events[events['name'] == event_choice]['event_id'].iloc[0]
        
        vendors = pd.read_sql("SELECT vendor_id, name FROM vendors", conn)
        vendor_choice = st.selectbox("Vendor (optional)", ["None"] + list(vendors['name']))
        vendor_id = None
        if vendor_choice != "None":
            vendor_id = vendors[vendors['name'] == vendor_choice]['vendor_id'].iloc[0]
        
        description = st.text_input("Description", placeholder="Expense details")
        
        col1, col2 = st.columns(2)
        with col1:
            amount = st.number_input("Amount (Rs.)", min_value=0.0, step=100.0)
        with col2:
            status = st.selectbox("Status", ["pending", "approved", "paid"])
            
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Record Expense", use_container_width=True, type="primary"):
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO expenses (event_id, vendor_id, description, amount, status)
                VALUES (%s, %s, %s, %s, %s)
            """, (event_id, vendor_id, description, amount, status))
            conn.commit()
            st.success("Expense record successfully logged.")
            cursor.close()
    conn.close()

def view_expenses():
    st.subheader("Event-wise Expenses")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT e.name AS event, ex.description, ex.amount, ex.status, v.name AS vendor
        FROM expenses ex
        LEFT JOIN events e ON ex.event_id = e.event_id
        LEFT JOIN vendors v ON ex.vendor_id = v.vendor_id
        ORDER BY e.name
    """, conn)
    st.dataframe(df, use_container_width=True, hide_index=True)
    conn.close()

def budget_vs_actual():
    st.subheader("Budget vs Actual (Expenses & Revenue)")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT 
            e.event_id,
            e.name,
            e.budget,
            COALESCE(SUM(b.total_amount), 0) AS revenue,
            COALESCE(SUM(ex.amount), 0) AS total_expenses,
            (COALESCE(SUM(b.total_amount), 0) - COALESCE(SUM(ex.amount), 0)) AS net_profit,
            (e.budget - COALESCE(SUM(ex.amount), 0)) AS budget_remaining
        FROM events e
        LEFT JOIN bookings b ON e.event_id = b.event_id AND b.payment_status='completed'
        LEFT JOIN expenses ex ON e.event_id = ex.event_id AND ex.status IN ('approved','paid')
        GROUP BY e.event_id
    """, conn)
    st.dataframe(df.style.format({
        'budget': 'Rs.{:,.0f}',
        'revenue': 'Rs.{:,.0f}',
        'total_expenses': 'Rs.{:,.0f}',
        'net_profit': 'Rs.{:,.0f}',
        'budget_remaining': 'Rs.{:,.0f}'
    }), use_container_width=True, hide_index=True)
    conn.close()

def vendor_payment_approval():
    """Admin approves pending vendor invoices (expenses with status='pending')"""
    st.subheader("Approve Vendor Payments")
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT ex.expense_id, e.name AS event, v.name AS vendor, ex.description, ex.amount
        FROM expenses ex
        JOIN events e ON ex.event_id = e.event_id
        LEFT JOIN vendors v ON ex.vendor_id = v.vendor_id
        WHERE ex.status = 'pending'
    """)
    pendings = cursor.fetchall()
    if not pendings:
        st.info("No pending vendor payments.")
        return
    for exp in pendings:
        with st.container(border=True):
            col1, col2, col3 = st.columns([3,1,1])
            with col1:
                st.write(f"**{exp['event']}**")
                st.caption(f"Vendor: {exp['vendor']} | {exp['description']} | **Rs.{exp['amount']}**")
            with col2:
                if st.button(f"Approve", key=f"app_exp_{exp['expense_id']}", type="primary", use_container_width=True):
                    cursor.execute("UPDATE expenses SET status='approved' WHERE expense_id=%s", (exp['expense_id'],))
                    conn.commit()
                    st.success("Payment approved.")
                    st.rerun()
            with col3:
                if st.button(f"Reject", key=f"rej_exp_{exp['expense_id']}", use_container_width=True):
                    cursor.execute("DELETE FROM expenses WHERE expense_id=%s", (exp['expense_id'],))
                    conn.commit()
                    st.warning("Payment rejected and removed from the system.")
                    st.rerun()
    cursor.close()
    conn.close()

def finance_page():
    st.header("Finance Management")
    # Only finance officer or admin can access
    if st.session_state.user['role'] not in ('finance', 'admin'):
        st.error("Access denied: Finance or Admin only.")
        return
    tab1, tab2, tab3, tab4 = st.tabs(["Add Expense", "View Expenses", "Budget vs Actual", "Approve Vendor Payments"])
    with tab1:
        add_expense()
    with tab2:
        view_expenses()
    with tab3:
        budget_vs_actual()
    with tab4:
        vendor_payment_approval()