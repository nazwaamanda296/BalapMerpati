import streamlit as st
import pandas as pd
from screens.shared import inject_css, top_bar, back_to_dashboard
from models.transaction import ledger_per_account
from models.account import get_accounts

def page_buku_besar():
    inject_css()
    top_bar()

    st.title("Buku Besar")
    back_to_dashboard()

    # ledger_data is a dict: {(code, name): [tx_list]}
    ledger_data = ledger_per_account()

    if not ledger_data:
        st.info("Belum ada data transaksi untuk ditampilkan di Buku Besar.")
        return

    # Sort accounts by account code
    sorted_accounts = sorted(ledger_data.keys(), key=lambda x: x[0])

    for account_code, account_name in sorted_accounts:
        st.subheader(f"Akun: {account_code} - {account_name}")

        transactions = ledger_data[(account_code, account_name)]
        df = pd.DataFrame(transactions)

        # Sort transactions by date
        df = df.sort_values(by="Tanggal").reset_index(drop=True)

        # Calculate running balance
        balance = 0
        balances = []
        # Determine if it's a debit-normal or credit-normal account
        # Aset (1), Beban (5, 6) -> saldo normal Debit
        is_debit_normal = account_code.startswith(('1', '5', '6'))

        for _, row in df.iterrows():
            if is_debit_normal:
                balance += row["Debit"] - row["Kredit"]
            else:
                # Utang (2), Ekuitas (3), Pendapatan (4) -> saldo normal Kredit
                balance += row["Kredit"] - row["Debit"]
            balances.append(balance)

        df["Saldo"] = balances

        # Format columns for display
        df_display = df[["Tanggal", "Keterangan", "Debit", "Kredit", "Saldo"]].copy()
        for col in ["Debit", "Kredit", "Saldo"]:
            df_display[col] = df_display[col].apply(lambda x: f"Rp {x:,.2f}")

        st.table(df_display)
        st.markdown("---")
