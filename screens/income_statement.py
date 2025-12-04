import streamlit as st
from libs import inject_css, top_bar, back_to_dashboard, format_rupiah
from models.reports import income_statement

import datetime


def page_laba_rugi():
    inject_css()
    top_bar()

    st.markdown("<div class='report-shell'>", unsafe_allow_html=True)
    st.markdown(
        "<div class='report-header-box'>Laporan Laba Rugi</div>",
        unsafe_allow_html=True,
    )
    back_to_dashboard()

    # Date filter inputs
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input(
            "Tanggal Mulai",
            datetime.date.today() - datetime.timedelta(days=30),
        )
    with col2:
        end_date = st.date_input("Tanggal Akhir", datetime.date.today())

    # Validate date input
    if start_date > end_date:
        st.error("Tanggal Mulai harus sebelum Tanggal Akhir")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    # Fetch income statement data with date filters
    data = income_statement(
        start_date=start_date.strftime("%Y-%m-%d"),
        end_date=end_date.strftime("%Y-%m-%d"),
    )

    if not data:
        st.info("Belum ada data untuk rentang tanggal yang dipilih.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    # Display detailed income statement sections
    st.subheader("Pendapatan")
    pendapatan = data.get("pendapatan", {})
    if pendapatan and pendapatan.get("items"):
        for item in pendapatan["items"]:
            st.write(f"- {item['code']} {item['name']}: {format_rupiah(item['amount'])}")
    st.markdown(f"**Total Pendapatan: {format_rupiah(pendapatan.get('total', 0))}**")

    st.subheader("Harga Pokok Penjualan")
    hpp = data.get("hpp", {})
    if hpp and hpp.get("items"):
        for item in hpp["items"]:
            st.write(f"- {item['code']} {item['name']}: {format_rupiah(item['amount'])}")
    st.markdown(f"**Total HPP: {format_rupiah(hpp.get('total', 0))}**")

    st.subheader("Beban Operasional")
    beban_op = data.get("beban_operasional", {})
    if beban_op and beban_op.get("items"):
        for item in beban_op["items"]:
            st.write(f"- {item['code']} {item['name']}: {format_rupiah(item['amount'])}")
    st.markdown(f"**Total Beban Operasional: {format_rupiah(beban_op.get('total', 0))}**")

    st.subheader("Pendapatan Lain-lain")
    pendapatan_lain = data.get("pendapatan_lain", {})
    if pendapatan_lain and pendapatan_lain.get("items"):
        for item in pendapatan_lain["items"]:
            st.write(f"- {item['code']} {item['name']}: {format_rupiah(item['amount'])}")
    st.markdown(f"**Total Pendapatan Lain-lain: {format_rupiah(pendapatan_lain.get('total', 0))}**")

    st.subheader("Beban Lain-lain")
    beban_lain = data.get("beban_lain", {})
    if beban_lain and beban_lain.get("items"):
        for item in beban_lain["items"]:
            st.write(f"- {item['code']} {item['name']}: {format_rupiah(item['amount'])}")
    st.markdown(f"**Total Beban Lain-lain: {format_rupiah(beban_lain.get('total', 0))}**")

    st.markdown("---")

    st.markdown(
        f"<p style='font-weight:bold; color:blue;'>Laba Kotor: {format_rupiah(data.get('laba_kotor', 0))}</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='font-weight:bold; color:green;'>Laba Bersih: {format_rupiah(data.get('laba_bersih', 0))}</p>",
        unsafe_allow_html=True,
    )

    # PDF Download button with actual PDF generation
    if st.button("Download PDF Laporan Laba Rugi"):
        try:
            from libs import generate_income_statement_pdf

            pdf_bytes = generate_income_statement_pdf(
                data,
                start_date.strftime("%Y-%m-%d"),
                end_date.strftime("%Y-%m-%d"),
            )
            st.download_button(
                label="Klik untuk unduh PDF",
                data=pdf_bytes,
                file_name=f"Laporan_Laba_Rugi_{start_date.strftime('%Y%m%d')}_{end.strftime('%Y%m%d')}.pdf",
                mime="application/pdf",
            )
        except Exception as e:
            st.error(f"Terjadi kesalahan saat membuat PDF: {e}")

    st.markdown("</div>", unsafe_allow_html=True)
