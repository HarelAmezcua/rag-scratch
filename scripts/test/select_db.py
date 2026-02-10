import sqlite3

cnx = sqlite3.connect("/home/harel/ws/tata/rag_exp/data/live/vector_db.db")

cursor = cnx.cursor()

cursor.execute("SELECT * FROM text_embeddings LIMIT 10;")

result = cursor.fetchall()

for item in result:
    print(item)
    print("----------------------------------")
    print()