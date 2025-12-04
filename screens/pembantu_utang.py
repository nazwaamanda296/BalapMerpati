import streamlit as st
from libs import inject_css, top_bar, back_to_dashboard
from models.transaction import get_transactions, transactions_to_df
from models.account import get_accounts


def page_buku_pembantu_utang():
    inject_css()
    top_bar()

    st.markdown('<div class="report-shell">', unsafe_allow_html=True)
    st.markdown('<div class="report-header-box">Buku Besar Pembantu Utang</div>', unsafe_allow_html=True)
    back_to_dashboard()

    rows = get_transactions()
    df = transactions_to_df(rows)

    accounts = get_accounts()
    hutang_codes = [a["code"] for a in accounts if "utang" in a["name"].lower()]

    if not hutang_codes:
        st.info("Belum ada akun utang yang terdaftar. Tambahkan akun dengan nama mengandung 'Utang' di menu Akun terlebih dahulu.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    df_hut = df[(df["Kode Debit"].isin(hutang_codes)) | (df["Kode Kredit"].isin(hutang_codes))]

    if df_hut.empty:
        st.info("Belum ada transaksi utang.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    st.markdown("Catatan: nama pemasok ditulis di kolom Keterangan.", unsafe_allow_html=True)

    for pemasok, group in df_hut.groupby("Keterangan"):
        st.markdown(f"**Pemasok: {pemasok}**")
        group = group.sort_values("Tanggal")

        saldo = 0.0
        saldo_list = []
        for _, row in group.iterrows():
            if row["Kode Kredit"] in hutang_codes:
                saldo += row["Jumlah"]
            else:
                saldo -= row["Jumlah"]
            saldo_list.append(saldo)

        group = group.copy()
        group["Saldo Utang"] = saldo_list

        st.table(group[["Tanggal", "Kode Debit", "Kode Kredit", "Jumlah", "Saldo Utang"]])
        st.markdown("---")

    st.markdown("</div>", unsafe_allow_html=True)
