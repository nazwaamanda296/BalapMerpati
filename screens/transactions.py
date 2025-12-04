import streamlit as st
from datetime import date
import re

from libs import inject_css, top_bar, back_to_dashboard
from models.account import get_accounts
from models.transaction import (
    get_transactions,
    get_transaction,
    create_transaction,
    update_transaction,
    delete_transaction,
    transactions_to_df,
)


def format_rupiah(value: float) -> str:
    """Format number to Rupiah currency string with dots as thousand separator and 2 decimals.""" 
    if value is None:
        return ""
    return "Rp {:,.2f}".format(value).replace(",", ".")

def parse_rupiah(value: str) -> float:
    """Parse Rupiah formatted string to float. Returns -1 if invalid.""" 
    if not value:
        return -1
    clean_str = value.upper().replace("RP", "").replace(" ", "").replace(".", "").replace(",", "")
    if not clean_str.isdigit():
        return -1
    return float(clean_str)

def page_transaksi():
    from app import rerun
    inject_css()
    top_bar()

    st.markdown('<div class="report-shell">', unsafe_allow_html=True)
    st.markdown('<div class="report-header-box">Pencatatan Transaksi</div>', unsafe_allow_html=True)
    back_to_dashboard()

    tab1, tab2 = st.tabs(["Input Transaksi", "Edit / Hapus Transaksi"])

    accounts = get_accounts()
    akun_map = {f"{a['code']} - {a['name']}": a["id"] for a in accounts}

    # TAB 1: Input Transaksi
    with tab1:
        tgl = st.date_input("Tanggal", value=date.today(), key="tgl_input")
        desk = st.text_input("Keterangan")

        col1, col2, col3 = st.columns(3)
        with col1:
            debit_label = st.selectbox(
                "Akun Debit",
                list(akun_map.keys()),
                key="debit_input_transaksi",
                help="Pilih akun debit sesuai transaksi"
            )
        with col2:
            kredit_label = st.selectbox(
                "Akun Kredit",
                list(akun_map.keys()),
                key="kredit_input_transaksi",
                help="Pilih akun kredit sesuai transaksi"
            )
        with col3:
            nominal_str = st.text_input(
                "Jumlah (Rp)",
                value="",
                placeholder="Rp 0,00",
                key="nominal_input"
            )
        nominal = parse_rupiah(nominal_str)

        if st.button("Simpan Transaksi"):
            if nominal <= 0:
                st.warning("Nominal harus lebih dari 0 dan dalam format Rupiah yang benar, misal: Rp 1.000.000,00")
            elif debit_label == kredit_label:
                st.warning("Akun debit dan kredit tidak boleh sama.")
            else:
                create_transaction(
                    str(tgl),
                    desk,
                    akun_map[debit_label],
                    akun_map[kredit_label],
                    nominal,
                )
                st.success("Transaksi berhasil disimpan!")
                rerun()

        st.markdown("---")
        rows = get_transactions()
        if rows:
            df = transactions_to_df(rows)
            # Rename columns for clarity
            df.columns = ["ID", "Tanggal", "Keterangan", "Kode Debit", "Nama Debit", "Kode Kredit", "Nama Kredit", "Jumlah"]
            # Format 'Jumlah' column with Rupiah 2 decimals
            df['Jumlah'] = df['Jumlah'].apply(lambda x: format_rupiah(x))
            styled_df = df.style.set_properties(**{
                'border': '1px solid #ddd',
                'padding': '10px',
                'font-family': "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
                'font-size': '0.9rem',
                'color': '#333'
            }).set_table_styles([{
                'selector': 'th',
                'props': [
                    ('background', 'linear-gradient(135deg, #A3C8FF, #D7F3E3)'),
                    ('color', '#1A3A66'),
                    ('font-weight', '700'),
                    ('padding', '10px 12px'),
                    ('border-bottom', '2px solid #777'),
                    ('text-align', 'left')
                ]
            }]).highlight_null(color='#f7f9fc')
            st.dataframe(styled_df)
        else:
            st.info("Belum ada transaksi.")

    # TAB 2: Edit / Hapus Transaksi
    with tab2:
        rows = get_transactions()
        if not rows:
            st.info("Belum ada transaksi.")
        else:
            opsi = {
                f"{r['id']} - {r['tx_date']} - {r['description']}": r["id"] for r in rows
            }
            pilih_label = st.selectbox(
                "Pilih transaksi",
                list(opsi.keys()),
                key="pilih_transaksi_edit"
            )
            pilih_id = opsi[pilih_label]
            tx = get_transaction(pilih_id)

            col1, col2 = st.columns(2)
            with col1:
                tgl_e = st.date_input(
                    "Tanggal",
                    value=date.fromisoformat(tx["tx_date"]),
                    key=f"tgl_edit_{pilih_id}"
                )
                desk_e = st.text_input(
                    "Keterangan",
                    value=tx["description"],
                    key=f"desk_edit_{pilih_id}"
                )
            with col2:
                debit_e = st.selectbox(
                    "Akun Debit",
                    list(akun_map.keys()),
                    index=list(akun_map.values()).index(tx["debit_account_id"]),
                    key=f"debit_edit_{pilih_id}",
                    help="Pilih akun debit sesuai transaksi"
                )
                kredit_e = st.selectbox(
                    "Akun Kredit",
                    list(akun_map.keys()),
                    index=list(akun_map.values()).index(tx["credit_account_id"]),
                    key=f"kredit_edit_{pilih_id}",
                    help="Pilih akun kredit sesuai transaksi"
                )
                nominal_default = format_rupiah(float(tx["amount"]))
                nominal_str_e = st.text_input(
                    "Jumlah (Rp)",
                    value=nominal_default,
                    placeholder="Rp 0,00",
                    key=f"nominal_edit_input_{pilih_id}"
                )
            nominal_e = parse_rupiah(nominal_str_e)

            c1, c2 = st.columns(2)
            with c1:
                if st.button("Edit Transaksi", key=f"simpan_edit_{pilih_id}"):
                    if nominal_e <= 0:
                        st.warning("Nominal harus lebih dari 0 dan dalam format Rupiah yang benar, misal: Rp 1.000.000,00")
                    elif debit_e == kredit_e:
                        st.warning("Akun debit dan kredit tidak boleh sama.")
                    else:
                        update_transaction(
                            pilih_id,
                            str(tgl_e),
                            desk_e,
                            akun_map[debit_e],
                            akun_map[kredit_e],
                            nominal_e,
                        )
                        st.success("Transaksi berhasil diubah!")
                        rerun()
            with c2:
                if st.button("Hapus Transaksi", key=f"hapus_{pilih_id}"):
                    delete_transaction(pilih_id)
                    st.success("Transaksi berhasil dihapus!")
                    rerun()

    st.markdown("</div>", unsafe_allow_html=True)
