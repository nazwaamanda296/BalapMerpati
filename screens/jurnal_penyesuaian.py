import streamlit as st
from datetime import datetime
from models.transaction import (
    get_transactions,
    create_transaction,
    update_transaction,
    delete_transaction,
    transactions_to_df,
)
from models.account import get_accounts
from screens.shared import inject_css


def page_jurnal_penyesuaian():
    inject_css()
    # Inject Poppins font globally
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins&display=swap');
        html, body, [class*="css"]  {
            font-family: 'Poppins', sans-serif !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("Jurnal Penyesuaian (Adjustment Journal)")

    # Fetch all transactions and accounts
    rows = get_transactions()
    adjustment_entries = [r for r in rows if "penyesuaian" in (r["description"] or "").lower()]
    accounts = get_accounts()
    # Build dictionary: account_id -> "kode - nama akun"
    account_dict = {a[0]: f"{a[1]} - {a[2]}" for a in accounts}
    # Build list for selectboxes
    account_options = [f"{a[1]} - {a[2]}" for a in accounts]

    # Prepare DataFrame for display with required columns
    df = transactions_to_df(adjustment_entries)
    if not df.empty:
        # Create columns for debit and credit combined code-name for display
        df["Akun Debit"] = df["Kode Debit"] + " - " + df["Nama Debit"]
        df["Akun Kredit"] = df["Kode Kredit"] + " - " + df["Nama Kredit"]
        # Select and rename columns to match requirement and order
        df_display = df[["Tanggal", "Keterangan", "Akun Debit", "Akun Kredit", "Jumlah", "ID"]]
        df_display = df_display.rename(columns={
            "Keterangan": "Deskripsi",
            "Jumlah": "Jumlah (Rp)"
        })
    else:
        df_display = df

    st.markdown("### Daftar Jurnal Penyesuaian")
    if df_display.empty:
        st.info("Belum ada jurnal penyesuaian.")
    else:
        # Wrap in card container with pastel style
        st.markdown(
            '<div class="merpati-card card-pink">', unsafe_allow_html=True
        )
        st.dataframe(df_display, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### Tambah / Edit Jurnal Penyesuaian")
    with st.container():
        st.markdown(
            '<div class="merpati-card card-green" style="padding:1rem;">', unsafe_allow_html=True
        )

        with st.form("form_jurnal_penyesuaian", clear_on_submit=True):
            cols = st.columns(3)

            with cols[0]:
                tx_id = st.number_input(
                    "ID Transaksi (kosongkan untuk baru)",
                    min_value=0,
                    step=1,
                    format="%d",
                    help="Isi 0 atau kosongkan untuk tambah baru",
                )
                tx_date = st.date_input(
                    "Tanggal Transaksi",
                    datetime.today(),
                    help="Pilih tanggal jurnal penyesuaian",
                )
            with cols[1]:
                description = st.text_input(
                    "Deskripsi",
                    placeholder="Masukkan deskripsi",
                )
                debit_account = st.selectbox(
                    "Akun Debit",
                    options=account_options,
                    index=0,
                    format_func=lambda x: x,
                    help="Pilih akun debit dari daftar",
                    key="debit_account",
                )
            with cols[2]:
                credit_account = st.selectbox(
                    "Akun Kredit",
                    options=account_options,
                    index=0,
                    format_func=lambda x: x,
                    help="Pilih akun kredit dari daftar",
                    key="credit_account",
                )
                amount = st.number_input(
                    "Jumlah (Rp)",
                    min_value=0.0,
                    format="%.2f",
                    help="Masukkan jumlah dalam Rupiah, harus > 0",
                )

            submitted = st.form_submit_button("Simpan Jurnal Penyesuaian")

            if submitted:
                # Validation
                if (
                    not description.strip()
                    or amount <= 0
                    or not debit_account
                    or not credit_account
                ):
                    st.error("Semua field wajib diisi dan jumlah harus lebih dari 0.")
                else:
                    # Extract debit_id and credit_id from selected "kode - nama" string
                    try:
                        debit_code = debit_account.split(" - ")[0].strip()
                        credit_code = credit_account.split(" - ")[0].strip()

                        # Map code back to account id
                        debit_id = next(a[0] for a in accounts if a[1] == debit_code)
                        credit_id = next(a[0] for a in accounts if a[1] == credit_code)
                    except StopIteration:
                        st.error("Akun debit atau kredit tidak valid.")
                        return

                    if tx_id == 0:
                        # Create new adjustment journal
                        create_transaction(
                            tx_date.strftime("%Y-%m-%d"),
                            description,
                            debit_id,
                            credit_id,
                            amount,
                        )
                        st.success("Jurnal penyesuaian berhasil ditambahkan.")
                        st.rerun()
                    else:
                        existing = next((r for r in rows if r["id"] == tx_id), None)
                        if existing:
                            update_transaction(
                                tx_id,
                                tx_date.strftime("%Y-%m-%d"),
                                description,
                                debit_id,
                                credit_id,
                                amount,
                            )
                            st.success("Jurnal penyesuaian berhasil diperbarui.")
                            st.rerun()
                        else:
                            st.error(f"Jurnal dengan ID {tx_id} tidak ditemukan.")

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### Hapus Jurnal Penyesuaian")

    # Build options for journal deletion selectbox: "ID - Tanggal - Deskripsi"
    delete_options = [
        f'{r["id"]} - {r["tx_date"]} - {r["description"]}'
        for r in adjustment_entries
    ]
    delete_selection = st.selectbox(
        "Pilih Jurnal Penyesuaian untuk dihapus",
        options=delete_options,
        key="delete_selection",
    )

    # Confirmation buttons only show if a journal is selected
    if delete_selection:
        confirm_col1, confirm_col2 = st.columns([1, 1])
        with confirm_col1:
            if st.button("Ya, Hapus"):
                # Extract ID from selection string
                delete_id = int(delete_selection.split(" - ")[0])
                existing = next((r for r in rows if r["id"] == delete_id), None)
                if existing:
                    delete_transaction(delete_id)
                    st.success("Jurnal penyesuaian berhasil dihapus.")
                    st.rerun()
                else:
                    st.error(f"Jurnal dengan ID {delete_id} tidak ditemukan.")
        with confirm_col2:
            if st.button("Batal"):
                st.info("Penghapusan dibatalkan.")
