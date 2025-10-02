import streamlit as st
import joblib
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit_authenticator as stauth
def remove_sidebar():
    hide_sidebar_style = """
    <style>
    [data-testid="stSidebarNav"] {display: none;}
    [data-testid="stSidebar"] {display: none;}
    </style>
"""
    st.markdown(hide_sidebar_style, unsafe_allow_html=True)
remove_sidebar()
USERS = {"anurag": "pass123", "guest": "guest123"}

st.title("🔐 Login Page")

username = st.text_input("Username")
password = st.text_input("Password", type="password")

if st.button("Login"):
    if username in USERS and USERS[username] == password:
        st.session_state.username = username
        st.session_state.logged_in = True
        st.success("Login successful ✅")
        st.switch_page("pages/Dashboard.py")  # Redirect to dashboard
    else:
        st.error("Invalid credentials")