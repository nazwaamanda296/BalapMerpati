import streamlit as st
from models.auth import authenticate
from libs import inject_css

def page_login():
    from app import rerun

    inject_css()
    st.markdown('<div class="login-title">Race Merpati Community</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="login-sub">Sistem informasi akuntansi sederhana untuk mencatat transaksi hingga laporan keuangan.</div>',
        unsafe_allow_html=True,
    )

    # Inputs for username and password
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    login_button = st.button("Login")

    if login_button:
        if not username or not password:
            st.error("Mohon isi username dan password")
        else:
            user = authenticate(username, password)
            if user:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.page = "Dashboard"
                rerun()
            else:
                st.error("Username atau password salah")
