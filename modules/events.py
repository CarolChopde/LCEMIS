# modules/events.py
import streamlit as st
import pandas as pd
from db import get_connection


def create_event():
    st.subheader("Create New Event")
    
    conn = get_connection()
    venues = pd.read_sql("SELECT venue_id, name FROM venues", conn)
    artists = pd.read_sql("SELECT artist_id, name, fee FROM artists", conn)

    if venues.empty or artists.empty:
        st.warning("Please ensure at least one Venue and one Artist are registered before creating an event.")
        conn.close()
        return

    with st.container(border=True):
        with st.form("event_form"):
            name = st.text_input("Event Name", placeholder="Enter event name")
            event_date = st.date_input("Event Date")

            col1, col2 = st.columns(2)
            with col1:
                venue_options = venues['venue_id'].tolist()
                venue_format = lambda x: venues.loc[venues['venue_id'] == x, 'name'].values[0]
                venue_id = st.selectbox("Venue", options=venue_options, format_func=venue_format)
            with col2:
                budget = st.number_input("Budget (Rs.)", min_value=0.0, step=1000.0)

            # ERP: Artist Allocation
            selected_artists = st.multiselect(
                "Allocate Artists (ERP Integration)",
                options=artists['artist_id'].tolist(),
                format_func=lambda x: f"{artists.loc[artists['artist_id'] == x, 'name'].values[0]} (Fee: Rs.{artists.loc[artists['artist_id'] == x, 'fee'].values[0]:,.0f})"
            )

            submitted = st.form_submit_button("Submit Event Proposal", use_container_width=True)
            if submitted:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT event_id FROM events WHERE venue_id=%s AND event_date=%s",
                    (venue_id, event_date)
                )
                if cursor.fetchone():
                    st.error("The selected venue is already booked on that date. Please choose a different venue or date.")
                else:
                    cursor.execute(
                        "INSERT INTO events (name, event_date, venue_id, budget, status, created_by) VALUES (%s,%s,%s,%s,'proposed',%s)",
                        (name, event_date, venue_id, budget, st.session_state.user['user_id'])
                    )
                    new_event_id = cursor.lastrowid
                    
                    # Workflow & ERP logic
                    for a_id in selected_artists:
                        cursor.execute("INSERT INTO event_artists (event_id, artist_id) VALUES (%s, %s)", (new_event_id, a_id))
                        
                    conn.commit()
                    st.success("Event proposal submitted and resources allocated. Pending approval.")
                cursor.close()
    conn.close()


def list_events():
    st.subheader("All Events")
    conn = get_connection()
    events_df = pd.read_sql("""
        SELECT e.event_id AS ID, e.name AS Name, e.event_date AS Date,
               v.name AS Venue, e.budget AS Budget, e.status AS Status
        FROM events e
        JOIN venues v ON e.venue_id = v.venue_id
        ORDER BY e.event_date DESC
    """, conn)
    conn.close()
    if events_df.empty:
        st.info("No events found.")
    else:
        st.dataframe(events_df, use_container_width=True, hide_index=True)


def approve_events():
    """Only admin or event_manager can approve proposed events."""
    if st.session_state.user['role'] not in ('admin', 'event_manager'):
        st.warning("You do not have permission to approve events.")
        return
    st.subheader("Pending Approval")
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT event_id, name, event_date FROM events WHERE status='proposed'")
    pending = cursor.fetchall()
    if not pending:
        st.info("No events are pending approval.")
    for ev in pending:
        with st.container(border=True):
            col1, col2, col3 = st.columns([4, 1, 1])
            with col1:
                st.write(f"**{ev['name']}**")
                st.caption(f"Date: {ev['event_date']}")
            with col2:
                if st.button("Approve", key=f"app_{ev['event_id']}", type="primary", use_container_width=True):
                    cursor.execute("UPDATE events SET status='approved' WHERE event_id=%s", (ev['event_id'],))
                    conn.commit()
                    st.success("Event approved.")
                    st.rerun()
            with col3:
                if st.button("Reject", key=f"rej_{ev['event_id']}", use_container_width=True):
                    cursor.execute("UPDATE events SET status='rejected' WHERE event_id=%s", (ev['event_id'],))
                    conn.commit()
                    st.warning("Event rejected.")
                    st.rerun()
    cursor.close()
    conn.close()


def event_management_page():
    st.header("Event Management")
    tab1, tab2, tab3 = st.tabs(["Create Event", "All Events", "Approve Events"])
    with tab1:
        create_event()
    with tab2:
        list_events()
    with tab3:
        approve_events()