import streamlit as st
from models.transaction import get_transactions, transactions_to_df, balance_sheet, income_statement

def page_dashboard():
    from app import rerun
    import os
    from PIL import Image

    # --- Header Section ---
    logo_path = os.path.join("logo", "LOGO MERPATI FIX.png")
    try:
        logo_image = Image.open(logo_path)
    except Exception as e:
        st.warning(f"Logo image could not be loaded: {e}")
        logo_image = None

    # Layout header: logo left + welcome message
    header_col1, header_col2 = st.columns([1,3])
    with header_col1:
        if logo_image:
            st.image(logo_image, width=150)
    with header_col2:
        st.markdown(
            """
            <h2 style="margin-bottom:0; color:#6a4a86; font-family:sans-serif;">
                Selamat datang di Dashboard MERPATI
            </h2>
            <p style="margin-top:4px; font-size:1.1em; color:#555; font-family:sans-serif;">
                Ringkasan transaksi dan laporan keuangan Anda tersaji di sini.
            </p>
            """,
            unsafe_allow_html=True
        )



    # --- Ringkasan Transaksi Section ---
    st.markdown("<h3 style='color:#70577a; font-family:sans-serif;'>Ringkasan Transaksi</h3>", unsafe_allow_html=True)

    # Retrieve transaction data
    rows = get_transactions()
    df = transactions_to_df(rows)

    total_transaksi = len(rows) if rows else 0

    # Ambil daftar akun untuk membuat ringkasan yang lebih fleksibel (berbasis nama akun)
    from models.account import get_accounts

    accounts = get_accounts()
    kas_codes = [a["code"] for a in accounts if "kas" in a["name"].lower()]
    piutang_codes = [a["code"] for a in accounts if "piutang" in a["name"].lower()]
    hutang_codes = [a["code"] for a in accounts if "utang" in a["name"].lower()]
    penjualan_codes = [a["code"] for a in accounts if "penjualan" in a["name"].lower()]
    persediaan_codes = [a["code"] for a in accounts if "persediaan" in a["name"].lower()]

    # Posisi kas diambil dari neraca (aset) berdasarkan kode akun kas yang terdeteksi
    bs = balance_sheet()
    total_kas = 0.0
    if bs and not bs["aset"].empty and kas_codes:
        kas_rows = bs["aset"][bs["aset"]["Kode"].isin(kas_codes)]
        total_kas = kas_rows["Saldo"].sum() if not kas_rows.empty else 0.0

    total_piutang = 0.0
    if not df.empty and piutang_codes:
        df_piu = df[(df["Kode Debit"].isin(piutang_codes)) | (df["Kode Kredit"].isin(piutang_codes))]
        if not df_piu.empty:
            total_piutang = df_piu.apply(
                lambda r: r["Jumlah"] if r["Kode Debit"] in piutang_codes else -r["Jumlah"],
                axis=1,
            ).sum()

    total_hutang = 0.0
    if not df.empty and hutang_codes:
        df_hut = df[(df["Kode Debit"].isin(hutang_codes)) | (df["Kode Kredit"].isin(hutang_codes))]
        if not df_hut.empty:
            total_hutang = df_hut.apply(
                lambda r: r["Jumlah"] if r["Kode Kredit"] in hutang_codes else -r["Jumlah"],
                axis=1,
            ).sum()

    laba_rugi_data = income_statement()
    laba_bersih = laba_rugi_data["laba_bersih"] if laba_rugi_data else 0.0

    total_penjualan = 0.0
    if not df.empty and penjualan_codes:
        df_jual = df[df["Kode Kredit"].isin(penjualan_codes)]
        if not df_jual.empty:
            total_penjualan = df_jual["Jumlah"].sum()

    total_pembelian = 0.0
    if not df.empty and persediaan_codes:
        # Anggap pembelian sebagai transaksi yang mendebit akun persediaan (barang dagang/ternak/pakan, dsb.)
        df_beli = df[df["Kode Debit"].isin(persediaan_codes)]
        if not df_beli.empty:
            total_pembelian = df_beli["Jumlah"].sum()

    # Pastel gradient colors: purple, pink, light blue for cards
    card_colors = [
        "background: linear-gradient(135deg, #9f86c0, #d8bfd8);",  # purple pastel
        "background: linear-gradient(135deg, #f7cac9, #f9e4e7);",  # pink pastel 
        "background: linear-gradient(135deg, #a9d6e5, #c7e9f1);",  # light blue pastel
        "background: linear-gradient(135deg, #b9aedc, #e8dbf5);",  # soft lavender
        "background: linear-gradient(135deg, #f9d5e5, #fce9f1);",  # soft pink
        "background: linear-gradient(135deg, #b3cde0, #d6e6f2);",  # pastel blue
        "background: linear-gradient(135deg, #d0bdf4, #f1e7fb);"   # pastel violet
    ]

    labels = [
        ("Ringkasan Transaksi", total_transaksi),
        ("Posisi Kas (Rp)", total_kas),
        ("Total Piutang (Rp)", total_piutang),
        ("Total Hutang (Rp)", total_hutang),
        ("Laba Rugi Usaha (Rp)", laba_bersih),
        ("Total Penjualan (Rp)", total_penjualan),
        ("Total Pembelian (Rp)", total_pembelian)
    ]

    # Define card CSS style string (consistent sizes, padding, shadows)
    card_style = """
        border-radius: 12px;
        padding: 16px 20px;
        color: #3e3e3e;
        font-weight: 700;
        margin: 10px auto;
        box-shadow: 0 6px 12px rgba(102, 86, 148, 0.15);
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 280px;
        height: 90px;
        white-space: nowrap;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    """

    # Convert value numbers to strings with thousands separator
    def format_idr(value):
        return f"{value:,.0f}"

    # Arrange cards in rows of 3 columns (responsive idea)
    cards_per_row = 3
    for i in range(0, len(labels), cards_per_row):
        row_labels = labels[i:i+cards_per_row]
        cols = st.columns(cards_per_row, gap="large")
        for j, (label, value) in enumerate(row_labels):
            with cols[j]:
                style = card_style + card_colors[(i+j) % len(card_colors)]
                st.markdown(
                    f'<div style="{style}"><span>{label}</span><span>{format_idr(value)}</span></div>',
                    unsafe_allow_html=True
                )
