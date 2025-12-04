import streamlit as st
import pandas as pd

from libs import inject_css, top_bar, back_to_dashboard
from models.account import get_accounts
from models.database import get_conn


def add_account(code: str, name: str) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO accounts(code,name) VALUES (?,?)", (code, name))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def delete_account(account_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM accounts WHERE id=?", (account_id,))
    conn.commit()
    conn.close()


def page_akun():
    inject_css()
    top_bar()

    st.markdown('<div class="report-shell">', unsafe_allow_html=True)
    st.markdown('<div class="report-header-box">Daftar Akun</div>', unsafe_allow_html=True)
    back_to_dashboard()

    rows = get_accounts()
    df = pd.DataFrame(rows)
    df.columns = ["ID", "Kode", "Nama"]
    if not df.empty:
        styled_df = df.set_index("ID").style.set_properties(**{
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
        }])
        st.dataframe(styled_df)
    else:
        st.info("Belum ada akun.")

    st.markdown("---")
    st.subheader("Tambah Akun Baru")
    col1, col2 = st.columns(2)
    with col1:
        code = st.text_input("Kode Akun")
    with col2:
        name = st.text_input("Nama Akun")

    if st.button("Simpan Akun"):
        if not code or not name:
            st.warning("Kode dan nama akun harus diisi.")
        else:
            ok = add_account(code, name)
            if ok:
                st.success("Akun ditambahkan.")
                st.rerun()
            else:
                st.error("Kode akun sudah digunakan.")

    st.markdown("---")
    st.subheader("Hapus Akun")
    if rows:
        opsi = {f"{r['code']} - {r['name']}": r["id"] for r in rows}
        pilih = st.selectbox("Pilih akun", list(opsi.keys()))
        if st.button("Hapus Akun"):
            delete_account(opsi[pilih])
            st.success("Akun dihapus.")
            st.rerun()
    else:
        st.info("Belum ada akun.")

    st.markdown("</div>", unsafe_allow_html=True)
