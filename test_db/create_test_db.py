import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "assessment.db")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS sessions (
    session_id INTEGER PRIMARY KEY,
    student_name TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS questions (
    question_id INTEGER PRIMARY KEY,
    question_text TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS answers (
    answer_id INTEGER PRIMARY KEY,
    session_id INTEGER,
    question_id INTEGER,
    answer_text TEXT,
    FOREIGN KEY (session_id) REFERENCES sessions(session_id),
    FOREIGN KEY (question_id) REFERENCES questions(question_id)
)
""")

cursor.execute("DELETE FROM answers")
cursor.execute("DELETE FROM questions")
cursor.execute("DELETE FROM sessions")

cursor.executemany("INSERT INTO sessions (session_id, student_name) VALUES (?, ?)", [
    (1, "Rahul"),
    (2, "Priya")
])

cursor.executemany("INSERT INTO questions (question_id, question_text) VALUES (?, ?)", [
    (101, "What is Python?"),
    (102, "What is SQLite?")
])

cursor.executemany("INSERT INTO answers (answer_id, session_id, question_id, answer_text) VALUES (?, ?, ?, ?)", [
    (1, 1, 101, "Python is a programming language"),
    (2, 1, 101, "Python is used for backend"),
    (3, 1, 102, "SQLite is a lightweight database"),
    (4, 2, 105, "This question id is invalid"),
    (5, 5, 101, "This session id is invalid"),
    (6, 2, 102, None)
])

conn.commit()
conn.close()

print(f"Test database created successfully at: {db_path}")