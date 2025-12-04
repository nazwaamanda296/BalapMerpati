import streamlit as st
import pandas as pd

from libs import inject_css, top_bar, back_to_dashboard, format_rupiah
from models.transaction import balance_sheet


def page_posisi_keuangan():
    inject_css()
    top_bar()

    st.markdown('<div class="report-shell">', unsafe_allow_html=True)
    st.markdown(
        '<div class="report-header-box">Laporan Posisi Keuangan</div>',
        unsafe_allow_html=True,
    )
    back_to_dashboard()

    data = balance_sheet()
    if not data:
        st.info("Belum ada data untuk disajikan.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    aset = data["aset"]
    kewajiban = data["kewajiban"]
    ekuitas = data["ekuitas"]

    col1, col2 = st.columns(2)

    # --------- ASET ----------
    with col1:
        st.markdown("### Aset")
        if aset.empty:
            st.write("Tidak ada akun aset.")
        else:
            st.table(aset)
            st.write(
                f"**Total Aset: {format_rupiah(data['total_aset'])}**"
            )

    # --------- KEWAJIBAN & EKUITAS ----------
    with col2:
        st.markdown("### Kewajiban")
        if kewajiban.empty:
            st.write("Tidak ada akun kewajiban.")
        else:
            st.table(kewajiban)
            st.write(
                f"**Total Kewajiban: {format_rupiah(data['total_kewajiban'])}**"
            )

        st.markdown("### Ekuitas")
        if ekuitas.empty:
            st.write("Tidak ada akun ekuitas.")
        else:
            st.table(ekuitas)
            st.write(
                f"**Total Ekuitas: {format_rupiah(data['total_ekuitas'])}**"
            )

    total_kanan = data["total_kewajiban"] + data["total_ekuitas"]
    st.markdown(
        (
            f'<div class="report-footer-box">'
            f'Total Aset: {format_rupiah(data["total_aset"])} '
            f'| Total Kewajiban + Ekuitas: {format_rupiah(total_kanan)}'
            f"</div>"
        ),
        unsafe_allow_html=True,
    )

    st.markdown("</div>", unsafe_allow_html=True)
