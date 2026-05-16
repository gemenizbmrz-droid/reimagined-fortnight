import sqlite3
import random
import string
from datetime import datetime

DB_PATH = "gram.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            name        TEXT NOT NULL,
            username    TEXT DEFAULT '',
            balance     INTEGER DEFAULT 0,
            duel_wins   INTEGER DEFAULT 0,
            duel_losses INTEGER DEFAULT 0,
            last_bonus  TEXT DEFAULT NULL,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS transfers (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            from_id     INTEGER,
            from_name   TEXT,
            to_id       INTEGER,
            to_name     TEXT,
            amount      INTEGER,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS promos (
            code        TEXT PRIMARY KEY,
            amount      INTEGER,
            uses_left   INTEGER,
            total_uses  INTEGER
        )
    """)
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS promo_uses (
            code        TEXT,
            user_id     INTEGER,
            PRIMARY KEY (code, user_id)
        )
    """)
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS kazna (
            chat_id     INTEGER PRIMARY KEY,
            chat_name   TEXT,
            balance     INTEGER DEFAULT 0,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

def init_promos():
    """Создаёт промокоды при первом запуске если их ещё нет."""
    conn = get_conn()
    c = conn.cursor()
    
    existing = c.execute("SELECT COUNT(*) as cnt FROM promos").fetchone()['cnt']
    if existing > 0:
        conn.close()
        return
    
    # Все промокоды на 100,000 GRAM
    PROMO_CODES = [
        "CVklGu", "K5gp8a", "s0a4cp", "2wQoSx", "7MvzZ0",
        "A6xlzt", "mZR75z", "f5BPhv", "BlEKqT", "I7Mk0s",
        "xpVfrT", "FdHq3b", "4gx9cI", "o1obzE", "KKYEXd",
        "8Q26ZI", "3q59qI", "TVU5w4", "Op9fhC", "4dM4QN",
        "9J2fGc", "xJ6CYp", "dmaJ6d", "jOFt1r", "pl53Ut",
        "rPLEoP", "ei0VGR", "Mqfcyx", "AY6WbH", "puq4OA",
        "mbwnjE", "UN5wK7", "XFZzOT", "3Ce6jl", "shx8xj",
        "uyTL7O", "K7JbKa", "YD1fi5", "lHa9R6", "kxbHUi",
        "M100xo", "5HTZ1H", "1YYiea", "2CsOKK", "AYARhz",
        "wMsMJu", "QSjGoe", "f79Oz0", "rmZZ83", "iOUhfQ",
        "V5EpTj", "fwT1Ob", "P7QOTc", "szKJxA", "Is24kK",
        "4Ktbg4", "SqXIen", "PMLRl6", "X3Z5yt", "5RbDp7",
        "YkX1DI", "UW47UL", "c9LzPG", "WP8Hu6", "VNwgFU",
        "p6L9Va", "RM0WqG", "2Dz11s", "Uuw3gL", "nUblJ9",
        "dS8ky1", "peZcnF", "dq6B9u", "1F92l2", "ipkfDC",
        "OZToTU", "Pw53bE", "nNJIVB", "IwabMm", "qlhixf",
        "DwQG2Q", "9x1EkG", "0tCqyU", "mPdLa6", "wCvWt7",
        "x05kEU", "O944Vz", "L8gAfT", "VN8DSZ", "XKWbue",
        "7SALUK", "XXggl9", "ViRyJA", "klKlQc", "7HaDMe",
        "jgmfLp", "l6mB92", "ynkHZM", "Smn55e", "bGv2Dj",
    ]
    
    for code in PROMO_CODES:
        c.execute("INSERT OR IGNORE INTO promos VALUES (?, ?, ?, ?)", (code, 100000, 1, 1))
    
    conn.commit()
    conn.close()

# ─── USERS ───────────────────────────────────

def get_user(user_id: int):
    conn = get_conn()
    u = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(u) if u else None

def create_user(user_id: int, name: str, username: str):
    conn = get_conn()
    conn.execute(
        "INSERT OR IGNORE INTO users (user_id, name, username, balance) VALUES (?, ?, ?, ?)",
        (user_id, name, username, 0)
    )
    conn.commit()
    conn.close()

def add_balance(user_id: int, amount: int):
    conn = get_conn()
    conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
    conn.commit()
    conn.close()

def transfer(from_id: int, to_id: int, amount: int):
    conn = get_conn()
    conn.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, from_id))
    conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, to_id))
    conn.commit()
    conn.close()

def set_last_bonus(user_id: int, iso_time: str):
    conn = get_conn()
    conn.execute("UPDATE users SET last_bonus = ? WHERE user_id = ?", (iso_time, user_id))
    conn.commit()
    conn.close()

def increment_wins(user_id: int):
    conn = get_conn()
    conn.execute("UPDATE users SET duel_wins = duel_wins + 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

def increment_losses(user_id: int):
    conn = get_conn()
    conn.execute("UPDATE users SET duel_losses = duel_losses + 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

def get_top(n: int):
    conn = get_conn()
    rows = conn.execute(
        "SELECT name, balance FROM users ORDER BY balance DESC LIMIT ?", (n,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ─── TRANSFERS HISTORY ───────────────────────

def add_history(from_id, from_name, to_id, to_name, amount):
    conn = get_conn()
    conn.execute(
        "INSERT INTO transfers (from_id, from_name, to_id, to_name, amount) VALUES (?,?,?,?,?)",
        (from_id, from_name, to_id, to_name, amount)
    )
    conn.commit()
    conn.close()

def get_history(user_id: int, limit=10):
    conn = get_conn()
    rows = conn.execute(
        """SELECT * FROM transfers WHERE from_id = ? OR to_id = ?
           ORDER BY created_at DESC LIMIT ?""",
        (user_id, user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# ─── PROMOS ──────────────────────────────────

def get_promo(code: str):
    conn = get_conn()
    p = conn.execute("SELECT * FROM promos WHERE code = ?", (code,)).fetchone()
    conn.close()
    return dict(p) if p else None

def promo_used_by(code: str, user_id: int):
    conn = get_conn()
    r = conn.execute(
        "SELECT 1 FROM promo_uses WHERE code = ? AND user_id = ?", (code, user_id)
    ).fetchone()
    conn.close()
    return r is not None

def use_promo(code: str, user_id: int):
    conn = get_conn()
    conn.execute("UPDATE promos SET uses_left = uses_left - 1 WHERE code = ?", (code,))
    conn.execute("INSERT OR IGNORE INTO promo_uses VALUES (?, ?)", (code, user_id))
    conn.commit()
    conn.close()

# ─── KAZNA ───────────────────────────────────

def get_kazna(chat_id: int):
    conn = get_conn()
    k = conn.execute("SELECT * FROM kazna WHERE chat_id = ?", (chat_id,)).fetchone()
    conn.close()
    return dict(k) if k else None

def create_kazna(chat_id: int, chat_name: str):
    conn = get_conn()
    conn.execute(
        "INSERT OR IGNORE INTO kazna (chat_id, chat_name, balance) VALUES (?, ?, ?)",
        (chat_id, chat_name, 0)
    )
    conn.commit()
    conn.close()

def add_kazna_balance(chat_id: int, amount: int):
    conn = get_conn()
    conn.execute("UPDATE kazna SET balance = balance + ? WHERE chat_id = ?", (amount, chat_id))
    conn.commit()
    conn.close()
