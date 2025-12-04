import streamlit as st
from screens.shared import inject_css, top_bar, back_to_dashboard
from models.transaction import get_transactions, transactions_to_df
import pandas as pd

def page_penjualan():
    inject_css()
    top_bar()

    st.title("Jurnal Penjualan")
    back_to_dashboard()

    rows = get_transactions()
    df = transactions_to_df(rows)

    if df.empty:
        st.info("Belum ada data transaksi penjualan. Tabel di bawah akan terisi setelah ada transaksi.")
        df_jual = df
    else:
        df_jual = df[df["Kode Kredit"] == "401"]

    if df_jual.empty and not df.empty:
        st.info("Belum ada transaksi penjualan (akun pendapatan 401).")

    st.table(df_jual)

    total = df_jual["Jumlah"].sum() if not df_jual.empty else 0
    st.metric("Total Penjualan", f"Rp {total:,.0f}".replace(",", "."))
