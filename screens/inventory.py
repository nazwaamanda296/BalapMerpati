import streamlit as st
import pandas as pd
from models.database import get_conn
from models.transaction import create_transaction
# Removed import of RerunException since it causes issues

# Page config
st.set_page_config(page_title="Menu Persediaan", layout="wide")

# Custom styles for font Poppins, pastel colors and rounded buttons with shadow
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins&display=swap');
    html, body, [class*="css"]  {
        font-family: 'Poppins', sans-serif;
        background-color: #fdf6f0;
    }
    .bold-title {
        font-weight: 700;
        font-size: 24px;
        margin-bottom: 20px;
    }
    .card {
        background: #f7f9fc;
        padding: 25px;
        border-radius: 12px;
        margin-bottom: 15px;
        box-shadow: 1px 1px 8px rgba(0,0,0,0.1);
        max-width: 600px;
        margin-left: auto;
        margin-right: auto;
    }
    .row {
        display: flex;
        justify-content: space-between;
        margin-bottom: 10px;
    }
    .label {
        font-weight: 600;
        text-align: left;
        width: 45%;
    }
    .value {
        text-align: right;
        width: 45%;
    }
    .button-row {
        display: flex;
        justify-content: center;
        margin-top: 20px;
        gap: 20px;
    }
    .btn-primary {
        background-color: #6a0dad !important; /* dark purple */
        color: white !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 10px 25px !important;
        box-shadow: 2px 2px 6px rgba(106, 13, 173, 0.5);
    }
    .btn-secondary {
        background-color: #f28b82 !important; /* soft red/pink */
        color: white !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 10px 25px !important;
        box-shadow: 2px 2px 6px rgba(242, 139, 130, 0.5);
    }
    .confirm-card {
        background: #fff0f0;
        border-radius: 10px;
        box-shadow: 1px 1px 6px rgba(255, 0, 0, 0.2);
        padding: 15px;
        max-width: 500px;
        margin: 10px auto 0 auto;
        text-align: center;
        font-weight: 600;
    }
    .confirm-button-row {
        display: flex;
        justify-content: center;
        gap: 30px;
        margin-top: 15px;
    }
    .btn-yes {
        background-color: #d32f2f !important; /* strong red */
        color: white !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 10px 25px !important;
    }
    .btn-no {
        background-color: #c8b6d9 !important; /* soft gray/pink */
        color: #3c2f54 !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 10px 25px !important;
    }
    .stTextInput>div>input {
        border-radius: 10px !important;
        border: 1px solid #ccc !important;
        padding: 8px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Database connection
conn = get_conn()
cur = conn.cursor()

def add_inventory(tanggal, kode_barang, nama_barang, satuan, jumlah_masuk, jumlah_keluar, harga_per_unit):
    cur.execute(
        """
        INSERT INTO inventory (tanggal, kode_barang, nama_barang, satuan, jumlah_masuk, jumlah_keluar, harga_per_unit)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (tanggal, kode_barang, nama_barang, satuan, jumlah_masuk, jumlah_keluar, harga_per_unit)
    )
    conn.commit()

def update_inventory(id, tanggal, kode_barang, nama_barang, satuan, jumlah_masuk, jumlah_keluar, harga_per_unit):
    cur.execute(
        """
        UPDATE inventory
        SET tanggal=?, kode_barang=?, nama_barang=?, satuan=?, jumlah_masuk=?, jumlah_keluar=?, harga_per_unit=?
        WHERE id=?
        """,
        (tanggal, kode_barang, nama_barang, satuan, jumlah_masuk, jumlah_keluar, harga_per_unit, id)
    )
    conn.commit()

def delete_inventory(id):
    cur.execute("DELETE FROM inventory WHERE id=?", (id,))
    conn.commit()

def load_inventory():
    df = pd.read_sql_query("SELECT * FROM inventory ORDER BY tanggal DESC", conn)
    return df

def main():
    if 'edit_id' not in st.session_state:
        st.session_state.edit_id = None
    if 'confirm_delete_id' not in st.session_state:
        st.session_state.confirm_delete_id = None

    st.title("Menu Persediaan")

    # Add Persediaan Form
    st.write("""
        **Form Persediaan** digunakan untuk mencatat transaksi terkait persediaan barang,  
        termasuk tanggal transaksi, kode barang, nama barang, satuan, jumlah masuk, jumlah keluar,  
        dan harga per unit barang.
    """)
    with st.form("add_form"):
        st.markdown("<h3>Tambah Persediaan</h3>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        with col1:
            tanggal = st.date_input("Tanggal")
            kode_barang = st.text_input("Kode Barang")
            nama_barang = st.text_input("Nama Barang")
        with col2:
            satuan = st.text_input("Satuan")
            jumlah_masuk = st.number_input("Jumlah Masuk", min_value=0, step=1)
            jumlah_keluar = st.number_input("Jumlah Keluar", min_value=0, step=1)
        with col3:
            harga_per_unit = st.number_input("Harga per Unit", min_value=0.01, step=0.01, format="%.2f")
            submitted = st.form_submit_button("Simpan")
            if submitted:
                if not (kode_barang and nama_barang and satuan):
                    st.warning("Kode barang, nama barang dan satuan wajib diisi.")
                elif jumlah_masuk == 0 and jumlah_keluar == 0:
                    st.warning("Jumlah masuk dan keluar tidak boleh keduanya 0.")
                else:
                    add_inventory(
                        tanggal.strftime("%Y-%m-%d"),
                        kode_barang,
                        nama_barang,
                        satuan,
                        jumlah_masuk,
                        jumlah_keluar,
                        harga_per_unit,
                    )
                    st.success("Data persediaan berhasil ditambahkan!")

    # Ringkasan persediaan otomatis berdasarkan transaksi untuk akun persediaan ternak & pakan
    from models.transaction import get_transactions, transactions_to_df
    from models.account import get_accounts

    rows_tx = get_transactions()
    tx_df = transactions_to_df(rows_tx)
    accounts = get_accounts()
    inv_accounts = [
        a
        for a in accounts
        if "persediaan" in a["name"].lower()
        and ("ternak" in a["name"].lower() or "pakan" in a["name"].lower())
    ]

    if inv_accounts and not tx_df.empty:
        st.markdown("---")
        st.subheader("Persediaan Otomatis (berdasarkan transaksi)")
        auto_rows = []
        for a in inv_accounts:
            code = a["code"]
            name = a["name"]
            total_masuk = tx_df[tx_df["Kode Debit"] == code]["Jumlah"].sum()
            total_keluar = tx_df[tx_df["Kode Kredit"] == code]["Jumlah"].sum()
            saldo = total_masuk - total_keluar
            auto_rows.append(
                {
                    "Kode Akun": code,
                    "Nama Akun": name,
                    "Total Masuk": total_masuk,
                    "Total Keluar": total_keluar,
                    "Saldo Persediaan": saldo,
                }
            )

        st.table(pd.DataFrame(auto_rows))

    df = load_inventory()
    if df.empty:
        st.info("Belum ada data persediaan.")
        return

    if st.session_state.edit_id is not None:
        selected_row = df[df['id'] == st.session_state.edit_id]
        if selected_row.empty:
            st.session_state.edit_id = None
            selected_row = df.iloc[0]
        else:
            selected_row = selected_row.iloc[0]
    else:
        selected_row = df.iloc[0]

    # Show inventory detail card
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="bold-title">Detail Transaksi Persediaan</div>', unsafe_allow_html=True)

    # Helper function to create one data row HTML
    def mk_row(label, value):
        return f'''
        <div class="row">
            <div class="label">{label}</div>
            <div class="value">{value}</div>
        </div>
        '''

    rows_html = ''
    rows_html += mk_row('Tanggal Transaksi :', selected_row['tanggal'])
    rows_html += mk_row('Kode Barang :', selected_row['kode_barang'])
    rows_html += mk_row('Nama Barang :', selected_row['nama_barang'])
    rows_html += mk_row('Satuan :', selected_row['satuan'])
    rows_html += mk_row('Jumlah Masuk :', selected_row['jumlah_masuk'])
    rows_html += mk_row('Jumlah Keluar :', selected_row['jumlah_keluar'])
    rows_html += mk_row('Harga per Unit :', f"Rp {selected_row['harga_per_unit']:,.2f}")
    total_nilai = selected_row['jumlah_masuk'] * selected_row['harga_per_unit'] - selected_row['jumlah_keluar'] * selected_row['harga_per_unit']
    rows_html += mk_row('Total Nilai :', f"Rp {total_nilai:,.2f}")

    st.markdown(rows_html, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)  # close card

    col_edit, col_hapus, col_empty = st.columns([1, 1, 3])

    with col_edit:
        edit_clicked = st.button("Edit", key="main_edit", use_container_width=True)
    with col_hapus:
        hapus_clicked = st.button("Hapus", key="main_hapus", use_container_width=True)

    if edit_clicked:
        st.session_state.edit_id = selected_row['id']
        st.experimental_rerun()

    if hapus_clicked:
        st.session_state.confirm_delete_id = selected_row['id']

    if st.session_state.confirm_delete_id == selected_row['id']:
        st.markdown('<div class="confirm-card">', unsafe_allow_html=True)
        st.write("Apakah Anda yakin ingin menghapus transaksi persediaan ini?")
        confirm_col1, confirm_col2 = st.columns(2)
        with confirm_col1:
            yes = st.button("Ya", key="confirm_yes")
        with confirm_col2:
            no = st.button("Tidak", key="confirm_no")
        st.markdown('</div>', unsafe_allow_html=True)

        if yes:
            delete_inventory(selected_row['id'])
            st.success("Data persediaan berhasil dihapus!")
            st.session_state.confirm_delete_id = None
            if st.session_state.edit_id == selected_row['id']:
                st.session_state.edit_id = None
            st.experimental_rerun()

        if no:
            st.session_state.confirm_delete_id = None
            st.experimental_rerun()

    # Edit form
    if st.session_state.edit_id:
        edit_row = df[df['id'] == st.session_state.edit_id]
        if not edit_row.empty:
            edit_row = edit_row.iloc[0]
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="bold-title">Edit Transaksi Persediaan</div>', unsafe_allow_html=True)
            with st.form("edit_form"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    tanggal = st.date_input("Tanggal", value=pd.to_datetime(edit_row['tanggal']))
                    kode_barang = st.text_input("Kode Barang", value=edit_row['kode_barang'])
                    nama_barang = st.text_input("Nama Barang", value=edit_row['nama_barang'])
                with col2:
                    satuan = st.text_input("Satuan", value=edit_row['satuan'])
                    jumlah_masuk = st.number_input("Jumlah Masuk", min_value=0, step=1, value=edit_row['jumlah_masuk'])
                    jumlah_keluar = st.number_input("Jumlah Keluar", min_value=0, step=1, value=edit_row['jumlah_keluar'])
                with col3:
                    harga_per_unit = st.number_input("Harga per Unit", min_value=0.01, step=0.01, format="%.2f", value=edit_row['harga_per_unit'])
                submitted = st.form_submit_button("Simpan Perubahan")
                cancel_edit = st.form_submit_button("Batal Edit")

                if submitted:
                    if not (kode_barang and nama_barang and satuan):
                        st.warning("Kode barang, nama barang dan satuan wajib diisi.")
                    else:
                        update_inventory(edit_row['id'], tanggal.strftime("%Y-%m-%d"), kode_barang, nama_barang, satuan, jumlah_masuk, jumlah_keluar, harga_per_unit)
                        st.success("Data persediaan berhasil diperbarui!")
                        st.session_state.edit_id = None
                        st.experimental_rerun()

                if cancel_edit:
                    st.session_state.edit_id = None
                    st.experimental_rerun()
            st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
