import streamlit as st
from libs import inject_css, top_bar, back_to_dashboard
from models.transaction import get_transactions, transactions_to_df
from models.account import get_accounts


def page_buku_pembantu_piutang():
    inject_css()
    top_bar()

    st.markdown('<div class="report-shell">', unsafe_allow_html=True)
    st.markdown('<div class="report-header-box">Buku Besar Pembantu Piutang</div>', unsafe_allow_html=True)
    back_to_dashboard()

    rows = get_transactions()
    df = transactions_to_df(rows)

    accounts = get_accounts()
    piutang_codes = [a["code"] for a in accounts if "piutang" in a["name"].lower()]

    if not piutang_codes:
        st.info("Belum ada akun piutang yang terdaftar. Tambahkan akun dengan nama mengandung 'Piutang' di menu Akun terlebih dahulu.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    df_piu = df[(df["Kode Debit"].isin(piutang_codes)) | (df["Kode Kredit"].isin(piutang_codes))]

    if df_piu.empty:
        st.info("Belum ada transaksi piutang.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    st.markdown("Catatan: nama pelanggan ditulis di kolom Keterangan.", unsafe_allow_html=True)

    for pelanggan, group in df_piu.groupby("Keterangan"):
        st.markdown(f"**Pelanggan: {pelanggan}**")
        group = group.sort_values("Tanggal")

        saldo = 0.0
        saldo_list = []
        for _, row in group.iterrows():
            if row["Kode Debit"] == "1102":
                saldo += row["Jumlah"]
            else:
                saldo -= row["Jumlah"]
            saldo_list.append(saldo)

        group = group.copy()
        group["Saldo Piutang"] = saldo_list

        st.table(group[["Tanggal", "Kode Debit", "Kode Kredit", "Jumlah", "Saldo Piutang"]])
        st.markdown("---")

    st.markdown("</div>", unsafe_allow_html=True)
