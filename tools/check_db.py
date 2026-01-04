import sqlite3
import json

conn = sqlite3.connect('instance/lihui_research.sqlite')
cursor = conn.cursor()

cursor.execute("SELECT id, title, type FROM exams")
exams = cursor.fetchall()

print("Exams:")
for exam in exams:
    print(f"ID: {exam[0]}, Title: {exam[1]}, Type: {exam[2]}")
    cursor.execute("SELECT count(*) FROM questions WHERE exam_id = ?", (exam[0],))
    count = cursor.fetchone()[0]
    print(f"  -> Question Count: {count}")
    
    if count == 0:
        print("  -> WARNING: No questions found!")
    
    # Check one question to see content
    cursor.execute("SELECT content, options FROM questions WHERE exam_id = ? LIMIT 1", (exam[0],))
    q = cursor.fetchone()
    if q:
        print(f"  -> Sample Question: {q[0][:30]}...")
        print(f"  -> Options: {q[1]}")

conn.close()
