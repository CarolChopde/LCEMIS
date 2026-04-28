import streamlit as st
import pandas as pd
from db import get_connection


def book_ticket():
    st.subheader("Book Event Tickets")

    conn = get_connection()

    # Load events for dropdown
    events_df = pd.read_sql(
        "SELECT event_id, name FROM events WHERE status='approved'",
        conn
    )

    if events_df.empty:
        st.warning("No approved events available.")
        conn.close()
        return

    # Step 1: Select Event outside the form so it reruns and updates ticket options
    event = st.selectbox(
        "1. Select Event",
        options=events_df["event_id"],
        format_func=lambda x: events_df.loc[
            events_df["event_id"] == x, "name"
        ].values[0]
    )

    if event:
        # Show event details
        event_details = pd.read_sql(f"""
            SELECT e.event_date, v.name as venue_name, v.location 
            FROM events e 
            LEFT JOIN venues v ON e.venue_id = v.venue_id 
            WHERE e.event_id={event}
        """, conn)
        
        if not event_details.empty:
            ed = event_details.iloc[0]
            date_str = ed['event_date'].strftime('%A, %B %d, %Y') if pd.notnull(ed['event_date']) else 'TBA'
            st.info(f"📅 **Date:** {date_str}  |  📍 **Venue:** {ed['venue_name']} ({ed['location']})")

        # Fetch available ticket categories
        tickets_available = pd.read_sql(f"SELECT ticket_id, category, price, quantity_available FROM tickets WHERE event_id={event} AND quantity_available > 0", conn)
        
        if tickets_available.empty:
            st.error("🎟️ Sold Out! No tickets available for this event.")
        else:
            with st.container(border=True):
                with st.form("ticket_form"):
                    st.markdown("#### 2. Attendee Details")
                    col_a, col_b = st.columns(2)
                    with col_a:
                        full_name = st.text_input("Full Name *", value=st.session_state.user['username'])
                        phone = st.text_input("Phone Number *")
                    with col_b:
                        email = st.text_input("Email Address *")
                        requests = st.text_input("Special Requests (optional)")
                        
                    st.markdown("#### 3. Ticket Selection")
                    col_t1, col_t2 = st.columns(2)
                    
                    with col_t1:
                        selected_cat = st.selectbox(
                            "Ticket Category", 
                            options=tickets_available['category'].tolist(),
                            format_func=lambda x: f"{x} - ₹{tickets_available.loc[tickets_available['category'] == x, 'price'].values[0]:,.2f} ({tickets_available.loc[tickets_available['category'] == x, 'quantity_available'].values[0]} left)"
                        )
                    with col_t2:
                        quantity = st.number_input("Number of Tickets", min_value=1, max_value=10, step=1)
                        
                    st.markdown("#### 4. Payment Details")
                    col_c, col_d = st.columns(2)
                    with col_c:
                        card_name = st.text_input("Cardholder Name *")
                        card_num = st.text_input("Card Number *", type="password", placeholder="XXXX XXXX XXXX XXXX")
                    with col_d:
                        col_d1, col_d2 = st.columns(2)
                        with col_d1:
                            exp_date = st.text_input("Expiry (MM/YY) *", placeholder="MM/YY")
                        with col_d2:
                            cvv = st.text_input("CVV *", type="password", placeholder="123")

                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.form_submit_button("Confirm & Pay", use_container_width=True, type="primary"):
                        if not full_name or not phone or not email or not card_name or not card_num or not exp_date or not cvv:
                            st.error("Please fill in all the required (*) fields.")
                        else:
                            # Extract chosen ticket info
                            ticket_info = tickets_available[tickets_available['category'] == selected_cat].iloc[0]
                            
                            if ticket_info['quantity_available'] < quantity:
                                st.error(f"Sorry, only {ticket_info['quantity_available']} tickets left for {selected_cat}.")
                            else:
                                price = ticket_info['price']
                                total_amount = float(price) * quantity

                                st.info("🔒 Initiating Secure Payment Processing (TPS)...")
                                import time
                                time.sleep(1.5) # Simulate payment gateway delay

                                cursor = conn.cursor()
                                cursor.execute(
                                    """INSERT INTO bookings (event_id, user_id, ticket_category, quantity, total_amount, payment_status)
                                       VALUES (%s, %s, %s, %s, %s, 'completed')""",
                                    (event, st.session_state.user["user_id"], selected_cat, quantity, total_amount)
                                )
                                
                                # Inventory Management
                                cursor.execute("UPDATE tickets SET quantity_available = quantity_available - %s WHERE ticket_id=%s", (quantity, int(ticket_info['ticket_id'])))

                                conn.commit()
                                cursor.close()
                                st.success(f"🎉 Payment of ₹{total_amount:,.2f} processed successfully! Ticket booked.")
    conn.close()


def view_tickets():
    st.subheader("My Tickets")

    conn = get_connection()

    tickets_df = pd.read_sql(
        """
        SELECT 
            b.booking_id, 
            e.name AS event_name, 
            e.event_date,
            v.name AS venue_name,
            b.ticket_category, 
            b.quantity, 
            b.total_amount, 
            b.booking_date
        FROM bookings b
        JOIN events e ON b.event_id = e.event_id
        LEFT JOIN venues v ON e.venue_id = v.venue_id
        WHERE b.user_id = %s
        ORDER BY b.booking_date DESC
        """,
        conn,
        params=(st.session_state.user["user_id"],)
    )

    conn.close()

    if tickets_df.empty:
        st.info("No tickets booked yet.")
    else:
        # Custom CSS for the ticket
        ticket_css = """
        <style>
        .ticket {
            background-color: #FFFFFF;
            color: #333333;
            border-radius: 12px;
            border: 1px solid #E0E0E0;
            margin-bottom: 25px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            font-family: 'Inter', sans-serif;
            position: relative;
            max-width: 500px;
            margin-left: auto;
            margin-right: auto;
        }
        .ticket-top {
            padding: 20px;
        }
        .ticket-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        .ticket-badge {
            background-color: #E2D4F0;
            color: #7B4CBA;
            padding: 5px 12px;
            border-radius: 8px;
            font-weight: bold;
            font-size: 0.9em;
        }
        .ticket-id {
            color: #666;
            font-weight: bold;
            font-size: 0.9em;
        }
        .ticket-meta {
            display: flex;
            justify-content: space-between;
            margin-bottom: 15px;
            color: #888;
            font-size: 0.85em;
            text-transform: uppercase;
        }
        .ticket-meta div {
            display: flex;
            flex-direction: column;
        }
        .ticket-meta span {
            color: #333;
            font-weight: bold;
            font-size: 1.1em;
            margin-top: 4px;
        }
        .ticket-locations {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-weight: bold;
            font-size: 1em;
        }
        .ticket-locations .center {
            color: #A0A0A0;
            font-weight: normal;
            font-size: 0.85em;
            display: flex;
            align-items: center;
        }
        .ticket-locations .center::before, .ticket-locations .center::after {
            content: "";
            display: inline-block;
            width: 25px;
            height: 1px;
            background-color: #D0D0D0;
            margin: 0 10px;
        }
        .ticket-divider {
            border-top: 2px dashed #D0D0D0;
            position: relative;
        }
        .ticket-divider::before, .ticket-divider::after {
            content: '';
            position: absolute;
            width: 24px;
            height: 24px;
            background-color: #0B132B; /* Matches main app background */
            border-radius: 50%;
            top: -12px;
        }
        .ticket-divider::before {
            left: -13px;
        }
        .ticket-divider::after {
            right: -13px;
        }
        .ticket-bottom {
            padding: 15px;
            display: flex;
            justify-content: space-around;
            align-items: center;
        }
        .ticket-bottom p {
            color: #555 !important;
            margin: 0;
            font-weight: 600;
            font-size: 1em;
        }
        .ticket-bottom .split {
            width: 1px;
            height: 20px;
            background-color: #D0D0D0;
        }
        </style>
        """
        st.markdown(ticket_css, unsafe_allow_html=True)
        
        st.markdown(f"<h5 style='text-align: center; margin-bottom: 20px; color: #E0E0E0;'>Upcoming ({len(tickets_df)})</h5>", unsafe_allow_html=True)

        for _, row in tickets_df.iterrows():
            event_date_str = row['event_date'].strftime('%a, %d %b %y') if pd.notnull(row['event_date']) else 'TBA'
            booking_date_str = row['booking_date'].strftime('%d %b %Y') if pd.notnull(row['booking_date']) else 'N/A'
            venue_name = row['venue_name'] if pd.notnull(row['venue_name']) else 'Unknown Venue'
            
            ticket_html = f"""
            <div class="ticket">
                <div class="ticket-top">
                    <div class="ticket-header">
                        <span class="ticket-badge">{row['ticket_category'].upper()}</span>
                        <span class="ticket-id">BK: {row['booking_id']}</span>
                    </div>
                    <div class="ticket-meta">
                        <div>
                            Ticket Type
                            <span>{row['quantity']} TICKET(S)</span>
                        </div>
                        <div style="text-align: right;">
                            Event Date
                            <span>{event_date_str}</span>
                        </div>
                    </div>
                    <div class="ticket-locations">
                        <span>{row['event_name']}</span>
                        <span class="center">Venue</span>
                        <span>{venue_name}</span>
                    </div>
                </div>
                <div class="ticket-divider"></div>
                <div class="ticket-bottom">
                    <p>Booked: {booking_date_str}</p>
                    <div class="split"></div>
                    <p>Total: ₹{row['total_amount']:,.2f}</p>
                </div>
            </div>
            """
            st.markdown(ticket_html, unsafe_allow_html=True)


def tickets_page():
    st.header("Ticket Management")

    tab1, tab2 = st.tabs(["Book Ticket", "My Tickets"])

    with tab1:
        book_ticket()

    with tab2:
        view_tickets()