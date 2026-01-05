import sqlite3

conn = sqlite3.connect("database.db")
cur = conn.cursor()

cur.execute("SELECT DISTINCT subject FROM questions")
print(cur.fetchall())

conn.close()
