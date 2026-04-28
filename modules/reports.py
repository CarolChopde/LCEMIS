# modules/reports.py
import streamlit as st
import pandas as pd
from db import get_connection

def dashboard():
    st.header("Executive Dashboard (EIS)")
    conn = get_connection()

    # Key metrics
    total_sales = pd.read_sql("SELECT SUM(total_amount) AS total FROM bookings WHERE payment_status='completed'", conn).iloc[0,0] or 0
    total_bookings = pd.read_sql("SELECT COUNT(*) FROM bookings WHERE payment_status='completed'", conn).iloc[0,0] or 0
    approved_events = pd.read_sql("SELECT COUNT(*) FROM events WHERE status='approved'", conn).iloc[0,0]

    # Calculate overall profit margin
    total_expenses = pd.read_sql("SELECT SUM(amount) AS total FROM expenses WHERE status IN ('approved', 'paid')", conn).iloc[0,0] or 0
    profit = total_sales - total_expenses
    margin = (profit / total_sales * 100) if total_sales > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Revenue", f"₹{total_sales:,.0f}")
    col2.metric("Net Profit", f"₹{profit:,.0f}")
    col3.metric("Profit Margin", f"{margin:.1f}%")
    col4.metric("Upcoming Events", approved_events)

    st.divider()

    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        # Sales per event (bar chart)
        sales_per_event = pd.read_sql("""
            SELECT e.name, SUM(b.total_amount) AS revenue
            FROM bookings b
            JOIN events e ON b.event_id = e.event_id
            WHERE b.payment_status='completed'
            GROUP BY e.event_id
        """, conn)
        if not sales_per_event.empty:
            st.subheader("Revenue by Event")
            st.bar_chart(sales_per_event.set_index('name'))

    with col_chart2:
        # Ticket Sales by Category
        category_sales = pd.read_sql("""
            SELECT ticket_category, SUM(quantity) as tickets_sold
            FROM bookings
            WHERE payment_status='completed'
            GROUP BY ticket_category
        """, conn)
        if not category_sales.empty:
            st.subheader("Sales by Ticket Category")
            st.bar_chart(category_sales.set_index('ticket_category'))

    col_chart3, col_chart4 = st.columns(2)
    
    with col_chart3:
        # Daily sales trend (last 10 days)
        daily_sales = pd.read_sql("""
            SELECT DATE(booking_date) as date, SUM(total_amount) as sales
            FROM bookings
            WHERE payment_status='completed'
            GROUP BY DATE(booking_date)
            ORDER BY date DESC LIMIT 10
        """, conn)
        if not daily_sales.empty:
            st.subheader("Daily Revenue Trend")
            st.line_chart(daily_sales.set_index('date'))

    with col_chart4:
        # Revenue vs Budget (Bar Chart)
        rev_vs_budget = pd.read_sql("""
            SELECT e.name, e.budget, SUM(b.total_amount) AS revenue
            FROM events e
            LEFT JOIN bookings b ON e.event_id = b.event_id AND b.payment_status='completed'
            WHERE e.status = 'approved'
            GROUP BY e.event_id
        """, conn)
        if not rev_vs_budget.empty:
            rev_vs_budget['revenue'].fillna(0, inplace=True)
            st.subheader("Budget vs Revenue per Event")
            st.bar_chart(rev_vs_budget.set_index('name')[['budget', 'revenue']])

    conn.close()

def profitability_report():
    st.subheader("Event Profitability (Revenue - Expenses)")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT 
            e.name AS event,
            COALESCE(SUM(b.total_amount), 0) AS revenue,
            COALESCE(SUM(ex.amount), 0) AS expenses,
            COALESCE(SUM(b.total_amount), 0) - COALESCE(SUM(ex.amount), 0) AS profit
        FROM events e
        LEFT JOIN bookings b ON e.event_id = b.event_id AND b.payment_status='completed'
        LEFT JOIN expenses ex ON e.event_id = ex.event_id AND ex.status IN ('approved','paid')
        GROUP BY e.event_id
        ORDER BY profit DESC
    """, conn)
    st.dataframe(df.style.format({
        'revenue': '₹{:,.0f}',
        'expenses': '₹{:,.0f}',
        'profit': '₹{:,.0f}'
    }), use_container_width=True, hide_index=True)
    st.bar_chart(df.set_index('event')['profit'])
    conn.close()

def venue_comparison():
    st.subheader("Venue Performance (Revenue & Profit per Venue)")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT 
            v.name AS venue,
            COUNT(DISTINCT e.event_id) AS events_held,
            COALESCE(SUM(b.total_amount), 0) AS total_revenue,
            COALESCE(SUM(ex.amount), 0) AS total_expenses,
            COALESCE(SUM(b.total_amount), 0) - COALESCE(SUM(ex.amount), 0) AS net_profit
        FROM venues v
        LEFT JOIN events e ON v.venue_id = e.venue_id
        LEFT JOIN bookings b ON e.event_id = b.event_id AND b.payment_status='completed'
        LEFT JOIN expenses ex ON e.event_id = ex.event_id AND ex.status IN ('approved','paid')
        GROUP BY v.venue_id
    """, conn)
    st.dataframe(df.style.format({
        'total_revenue': '₹{:,.0f}',
        'total_expenses': '₹{:,.0f}',
        'net_profit': '₹{:,.0f}'
    }), use_container_width=True, hide_index=True)
    # Simple suggestion: best venue by profit
    best = df.loc[df['net_profit'].idxmax()] if not df.empty else None
    if best is not None:
        st.success(f"Decision Support: {best['venue']} is the most profitable venue with Rs.{best['net_profit']:,.0f} net profit.")
    conn.close()

def pricing_suggestions():
    st.subheader("Ticket Pricing Suggestions")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT 
            t.category,
            AVG(t.price) AS avg_price,
            SUM(b.quantity) AS total_sold
        FROM tickets t
        LEFT JOIN bookings b ON t.event_id = b.event_id AND t.category = b.ticket_category AND b.payment_status='completed'
        GROUP BY t.category
    """, conn)
    st.dataframe(df, use_container_width=True, hide_index=True)
    if not df.empty:
        for _, row in df.iterrows():
            if row['total_sold'] > 500:
                suggested = row['avg_price'] * 1.10
                st.info(f"High demand observed for '{row['category']}' ({row['total_sold']} units sold). We recommend raising the price from Rs.{row['avg_price']:.0f} to Rs.{suggested:.0f}.")
    conn.close()

def event_wise_sales():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT e.name, SUM(b.total_amount) AS revenue, e.budget
        FROM events e
        LEFT JOIN bookings b ON e.event_id = b.event_id AND b.payment_status='completed'
        GROUP BY e.event_id
    """, conn)
    st.dataframe(df.style.format({'revenue': '₹{:,.0f}', 'budget': '₹{:,.0f}'}), use_container_width=True, hide_index=True)
    conn.close()

def artist_performance():
    conn = get_connection()
    df = pd.read_sql("""
        SELECT a.name, COUNT(b.booking_id) AS tickets_sold, SUM(b.total_amount) AS revenue
        FROM artists a
        JOIN event_artists ea ON a.artist_id = ea.artist_id
        LEFT JOIN bookings b ON ea.event_id = b.event_id AND b.payment_status='completed'
        GROUP BY a.artist_id
    """, conn)
    st.dataframe(df.style.format({'revenue': '₹{:,.0f}'}), use_container_width=True, hide_index=True)
    conn.close()

def risk_identification():
    st.subheader("Risk Identification (Expert System)")
    conn = get_connection()
    df = pd.read_sql("""
        SELECT e.name, e.budget, v.rental_cost, COALESCE(SUM(a.fee), 0) AS total_artist_fees
        FROM events e
        JOIN venues v ON e.venue_id = v.venue_id
        LEFT JOIN event_artists ea ON e.event_id = ea.event_id
        LEFT JOIN artists a ON ea.artist_id = a.artist_id
        WHERE e.status = 'proposed'
        GROUP BY e.event_id
    """, conn)
    
    if df.empty:
        st.info("No proposed events to analyze.")
    else:
        for _, row in df.iterrows():
            total_cost = row['rental_cost'] + row['total_artist_fees']
            if total_cost > row['budget']:
                st.error(f"🚨 **HIGH RISK**: '{row['name']}' is over budget! Budget: ₹{row['budget']:,.0f} | Required Cost: ₹{total_cost:,.0f}. Consider allocating a larger budget or picking a cheaper venue.")
            elif total_cost > (row['budget'] * 0.8):
                st.warning(f"⚠️ **MODERATE RISK**: '{row['name']}' costs (₹{total_cost:,.0f}) consume over 80% of the budget (₹{row['budget']:,.0f}).")
            else:
                st.success(f"✅ **LOW RISK**: '{row['name']}' is well within budget.")
    conn.close()

def reports_page():
    st.header("MIS Reports & Decision Support")
    report_type = st.selectbox("Select Report", [
        "Event-wise Sales", "Artist Performance", "Event Profitability",
        "Venue Comparison (DSS)", "Pricing Suggestions (DSS)", "Risk Identification (DSS)", "Budget vs Actual"
    ])

    if report_type == "Event-wise Sales":
        event_wise_sales()
    elif report_type == "Artist Performance":
        artist_performance()
    elif report_type == "Event Profitability":
        profitability_report()
    elif report_type == "Venue Comparison (DSS)":
        venue_comparison()
    elif report_type == "Pricing Suggestions (DSS)":
        pricing_suggestions()
    elif report_type == "Risk Identification (DSS)":
        risk_identification()
    elif report_type == "Budget vs Actual":
        from modules.finance import budget_vs_actual
        budget_vs_actual()