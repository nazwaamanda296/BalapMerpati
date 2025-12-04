import streamlit as st
import pandas as pd
from screens.shared import inject_css, top_bar, back_to_dashboard
from models.transaction import get_transactions

def page_jurnal():
    inject_css()
    top_bar()

    st.title("Jurnal Umum")
    back_to_dashboard()

    rows = get_transactions()

    if not rows:
        st.info("Belum ada transaksi.")
        return

    df = pd.DataFrame([{
        "Tanggal": r["tx_date"],
        "Keterangan": r["description"],
        "Akun Debit": f"{r['debit_code']} - {r['debit_name']}",
        "Akun Kredit": f"{r['credit_code']} - {r['credit_name']}",
        "Jumlah": r["amount"]
    } for r in rows])

    st.table(df)
