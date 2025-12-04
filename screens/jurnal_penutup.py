import streamlit as st
from libs import inject_css, top_bar, back_to_dashboard
from models.transaction import income_statement
import pandas as pd


def _format_rupiah(value: float) -> str:
    """Format angka ke tampilan rupiah sederhana, mis. Rp 1.000.000."""
    return f"Rp {value:,.0f}".replace(",", ".")


def page_jurnal_penutup():
    inject_css()
    top_bar()

    st.markdown('<div class="report-shell">', unsafe_allow_html=True)
    st.markdown(
        '<div class="report-header-box">Jurnal Penutup</div>',
        unsafe_allow_html=True,
    )
    back_to_dashboard()

    data = income_statement()
    if not data:
        st.info("Belum ada data laba rugi yang bisa dibuat jurnal penutup.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    pendapatan = float(data.get("pendapatan", 0) or 0)
    hpp = float(data.get("hpp", 0) or 0)
    beban = float(data.get("beban", 0) or 0)
    laba_kotor = float(data.get("laba_kotor", 0) or 0)
    laba_bersih = float(data.get("laba_bersih", 0) or 0)

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Pendapatan", _format_rupiah(pendapatan))
        st.metric("HPP", _format_rupiah(hpp))
        st.metric("Beban", _format_rupiah(beban))
    with col2:
        st.metric("Laba Kotor", _format_rupiah(laba_kotor))
        st.metric("Laba Bersih", _format_rupiah(laba_bersih))

    st.markdown("### Rangkuman Langkah Jurnal Penutup")
    st.write(
        """
        Berikut contoh alur jurnal penutup berdasarkan nilai laba rugi di atas.
        Pencatatan aktual tetap mengikuti kebijakan akun yang digunakan pada perusahaan
        (misalnya akun Ikhtisar Laba Rugi dan Modal).
        """
    )

    closing_rows = [
        {
            "Tahap": "1",
            "Keterangan": "Menutup seluruh akun Pendapatan ke Ikhtisar Laba Rugi",
            "Posisi Debit": _format_rupiah(pendapatan),
            "Posisi Kredit": "Akun Pendapatan (4xxx)",
        },
        {
            "Tahap": "2",
            "Keterangan": "Menutup akun HPP dan Beban ke Ikhtisar Laba Rugi",
            "Posisi Debit": "HPP (5101) + Beban (6xxx)",
            "Posisi Kredit": _format_rupiah(hpp + beban),
        },
        {
            "Tahap": "3",
            "Keterangan": "Menutup saldo laba / rugi ke akun Modal",
            "Posisi Debit": (
                _format_rupiah(abs(laba_bersih)) if laba_bersih < 0 else "-"
            ),
            "Posisi Kredit": (
                _format_rupiah(laba_bersih) if laba_bersih > 0 else "-"
            ),
        },
    ]

    df = pd.DataFrame(closing_rows)
    st.table(df)

    st.markdown("</div>", unsafe_allow_html=True)
