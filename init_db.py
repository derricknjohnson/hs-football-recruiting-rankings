import sqlite3

conn = sqlite3.connect("recruiting.db")
conn.execute("PRAGMA foreign_keys = ON")

with open("schema.sql") as f:
    conn.executescript(f.read())

tables = conn.execute(
    "SELECT name FROM sqlite_master WHERE type ='table' ORDER BY name").fetchall()
print("Tables created:", [t[0] for t in tables])

conn.close()
