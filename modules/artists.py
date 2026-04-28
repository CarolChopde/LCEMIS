# modules/artists.py
import streamlit as st
import pandas as pd
from db import get_connection


def manage_artists():
    st.subheader("Artist Management")
    with st.container(border=True):
        with st.form("new_artist"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Artist Name", placeholder="Full name")
                genre = st.text_input("Genre", placeholder="e.g., Classical, Pop, Rock")
            with col2:
                fee = st.number_input("Performance Fee (Rs.)", min_value=0.0, step=500.0)
                contact = st.text_input("Contact Email", placeholder="email@domain.com")

            if st.form_submit_button("Add Artist", use_container_width=True):
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO artists (name, genre, fee, contact_email) VALUES (%s,%s,%s,%s)",
                    (name, genre, fee, contact)
                )
                conn.commit()
                st.success("Artist record added successfully.")
                cursor.close()
                conn.close()

    st.markdown("#### Registered Artists")
    conn = get_connection()
    artists_df = pd.read_sql(
        "SELECT artist_id AS ID, name AS Name, genre AS Genre, fee AS Fee, contact_email AS Email FROM artists",
        conn
    )
    conn.close()
    if artists_df.empty:
        st.info("No artists registered yet.")
    else:
        st.dataframe(artists_df, use_container_width=True, hide_index=True)


def manage_venues():
    st.subheader("Venue Management")
    with st.container(border=True):
        with st.form("new_venue"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Venue Name", placeholder="Venue full name")
                location = st.text_input("Location", placeholder="City, State")
            with col2:
                capacity = st.number_input("Capacity (persons)", min_value=1)
                rent = st.number_input("Rental Cost (Rs.)", min_value=0.0, step=500.0)

            if st.form_submit_button("Add Venue", use_container_width=True):
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO venues (name, capacity, location, rental_cost) VALUES (%s,%s,%s,%s)",
                    (name, capacity, location, rent)
                )
                conn.commit()
                st.success("Venue record added successfully.")
                cursor.close()
                conn.close()

    st.markdown("#### Registered Venues")
    conn = get_connection()
    venues_df = pd.read_sql(
        "SELECT venue_id AS ID, name AS Name, location AS Location, capacity AS Capacity, rental_cost AS 'Rental Cost' FROM venues",
        conn
    )
    conn.close()
    if venues_df.empty:
        st.info("No venues registered yet.")
    else:
        st.dataframe(venues_df, use_container_width=True, hide_index=True)


def artist_venue_page():
    st.header("Artist and Venue Management")
    tab1, tab2 = st.tabs(["Artists", "Venues"])
    with tab1:
        manage_artists()
    with tab2:
        manage_venues()