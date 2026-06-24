import sqlite3
# crear base de datos
conn = sqlite3.connect("scores.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS highscores(
id INTEGER PRIMARY KEY AUTOINCREMENT,
nombre TEXT,
score INTEGER
)
""")

conn.commit()