import sqlite3

conn = sqlite3.connect("chess.db")
conn.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    hash TEXT NOT NULL,
    elo INTEGER NOT NULL DEFAULT 1200
)
""")
conn.execute("""
CREATE TABLE IF NOT EXISTS games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    opponent_name TEXT NOT NULL,
    opponent_elo INTEGER,
    result TEXT NOT NULL,
    elo_change INTEGER NOT NULL,
    played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
)
""")
conn.commit()
conn.close()
print("Database initialized.")