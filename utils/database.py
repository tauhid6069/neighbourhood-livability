import os
import psycopg2
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

def get_secret(name):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.getenv(name)

def get_connection():
    return psycopg2.connect(
        host=get_secret("DB_HOST"),
        database=get_secret("DB_NAME"),
        user=get_secret("DB_USER"),
        password=get_secret("DB_PASSWORD"),
        port=get_secret("DB_PORT")
    )

def suburb_exists(state, suburb):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT 1 
        FROM suburb_metrics 
        WHERE LOWER(state) = LOWER(%s)
        AND LOWER(suburb_name) = LOWER(%s)
        LIMIT 1
        """,
        (state, suburb)
    )

    exists = cur.fetchone() is not None
    conn.close()
    return exists