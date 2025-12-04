from .database import get_conn, hash_password

def authenticate(username: str, password: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM users WHERE username=? AND password_hash=?",
        (username, hash_password(password)),
    )
    row = cur.fetchone()
    conn.close()
    return row
