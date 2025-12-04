import streamlit as st
from libs import inject_css, top_bar, back_to_dashboard, format_rupiah
from models.transaction import trial_balance_before_adjustment, trial_balance_after_adjustment
import pandas as pd

def page_neraca_saldo():
    inject_css()
    top_bar()

    st.markdown('<div class="report-shell">', unsafe_allow_html=True)
    st.markdown('<div class="report-header-box">Neraca Saldo</div>', unsafe_allow_html=True)
    back_to_dashboard()

    # Get trial balances
    tb_before = trial_balance_before_adjustment()
    tb_after = trial_balance_after_adjustment()

    if tb_before.empty and tb_after.empty:
        st.info("Belum ada data.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    # Show Neraca Saldo Sebelum Penyesuaian
    st.markdown("### Neraca Saldo Sebelum Penyesuaian")
    if tb_before.empty:
        st.info("Belum ada data untuk neraca saldo sebelum penyesuaian.")
    else:
        st.table(tb_before)
        total_debit_before = tb_before["Debit"].sum()
        total_credit_before = tb_before["Kredit"].sum()
        st.markdown(
            f'<div class="report-footer-box">Total Debit: {format_rupiah(total_debit_before)} | Total Kredit: {format_rupiah(total_credit_before)}</div>',
            unsafe_allow_html=True,
        )

    # Show Neraca Saldo Setelah Penyesuaian
    st.markdown("### Neraca Saldo Setelah Penyesuaian")
    if tb_after.empty:
        st.info("Belum ada data untuk neraca saldo setelah penyesuaian.")
    else:
        st.table(tb_after)
        total_debit_after = tb_after["Debit"].sum()
        total_credit_after = tb_after["Kredit"].sum()
        st.markdown(
            f'<div class="report-footer-box">Total Debit: {format_rupiah(total_debit_after)} | Total Kredit: {format_rupiah(total_credit_after)}</div>',
            unsafe_allow_html=True,
        )

    # Option to show difference table
    show_diff = st.checkbox("Tampilkan Perbedaan Neraca Saldo Sebelum & Setelah Penyesuaian")

    if show_diff:
        # Merge both DataFrames on Kode and Nama Akun
        df_diff = pd.merge(
            tb_before,
            tb_after,
            on=["Kode", "Nama Akun"],
            how="outer",
            suffixes=("_before", "_after"),
        ).fillna(0)

        # Calculate debit and credit difference
        df_diff["Debit_diff"] = df_diff["Debit_after"] - df_diff["Debit_before"]
        df_diff["Kredit_diff"] = df_diff["Kredit_after"] - df_diff["Kredit_before"]

        # Reorder and rename columns for display
        df_diff_display = df_diff[["Kode", "Nama Akun", "Debit_diff", "Kredit_diff"]]
        df_diff_display = df_diff_display.rename(columns={
            "Debit_diff": "Perbedaan Debit",
            "Kredit_diff": "Perbedaan Kredit",
        })

        # Filter rows where there is a non-zero difference
        df_diff_display = df_diff_display[(df_diff_display["Perbedaan Debit"] != 0) | (df_diff_display["Perbedaan Kredit"] != 0)]

        if df_diff_display.empty:
            st.info("Tidak ada perbedaan antara neraca saldo sebelum dan setelah penyesuaian.")
        else:
            st.markdown("### Perbedaan Neraca Saldo")
            st.table(df_diff_display)

    st.markdown("</div>", unsafe_allow_html=True)
