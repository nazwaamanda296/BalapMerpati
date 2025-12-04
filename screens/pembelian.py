import streamlit as st
from libs import inject_css, top_bar, back_to_dashboard
from models.transaction import get_transactions, transactions_to_df


def page_pembelian():
    inject_css()
    top_bar()

    st.markdown('<div class="report-shell">', unsafe_allow_html=True)
    st.markdown('<div class="report-header-box">Jurnal Pembelian</div>', unsafe_allow_html=True)
    back_to_dashboard()

    rows = get_transactions()
    df = transactions_to_df(rows)

    df_beli = df[
        (
            df["Kode Debit"].isin(["111", "112", "113"])
            & df["Kode Kredit"].isin(["101", "201"])
        )
        | (
            df["Kode Kredit"].isin(["111", "112", "113"])
            & df["Kode Debit"].isin(["101", "201"])
        )
    ]

    if df_beli.empty:
        st.info("Belum ada transaksi pembelian. Tabel di bawah akan terisi setelah ada transaksi.")
        st.table(df_beli)
        total_pembelian = 0.0
    else:
        st.table(df_beli)
        total_pembelian = df_beli["Jumlah"].sum()

    st.markdown(
        f'<div class="report-footer-box">Total Pembelian: Rp {total_pembelian:,.0f}</div>'.replace(",", "."),
        unsafe_allow_html=True,
    )

    st.markdown("</div>", unsafe_allow_html=True)
