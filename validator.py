import sqlite3
import os
from urllib.parse import quote

DB_PATH = r"test_db/assessment.db"


def connect_read_only(db_path):
    absolute_path = os.path.abspath(db_path)

    if not os.path.exists(absolute_path):
        raise FileNotFoundError(f"Database file not found: {absolute_path}")

    uri = f"file:{quote(absolute_path)}?mode=ro"
    return sqlite3.connect(uri, uri=True)


def check_table_exists(cursor, table_name):
    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type='table' AND name=?
    """, (table_name,))
    return cursor.fetchone() is not None


def validate_schema(cursor):
    required_tables = ["sessions", "questions", "answers"]
    missing_tables = []

    for table in required_tables:
        if not check_table_exists(cursor, table):
            missing_tables.append(table)

    return missing_tables


def check_duplicate_answers(cursor):
    cursor.execute("""
        SELECT session_id, question_id, COUNT(*) as duplicate_count
        FROM answers
        GROUP BY session_id, question_id
        HAVING COUNT(*) > 1
    """)
    return cursor.fetchall()


def check_invalid_question_references(cursor):
    cursor.execute("""
        SELECT a.answer_id, a.question_id
        FROM answers a
        LEFT JOIN questions q ON a.question_id = q.question_id
        WHERE q.question_id IS NULL
    """)
    return cursor.fetchall()


def check_invalid_session_references(cursor):
    cursor.execute("""
        SELECT a.answer_id, a.session_id
        FROM answers a
        LEFT JOIN sessions s ON a.session_id = s.session_id
        WHERE s.session_id IS NULL
    """)
    return cursor.fetchall()


def check_null_or_empty_answers(cursor):
    cursor.execute("""
        SELECT answer_id, session_id, question_id
        FROM answers
        WHERE answer_text IS NULL OR TRIM(answer_text) = ''
    """)
    return cursor.fetchall()


def main():
    print("=== Assessment Data Validation Report ===\n")

    try:
        conn = connect_read_only(DB_PATH)
        cursor = conn.cursor()

        missing_tables = validate_schema(cursor)
        if missing_tables:
            print("Schema validation failed.")
            print("Missing tables:")
            for table in missing_tables:
                print(f"- {table}")
            conn.close()
            return

        print("Schema validation passed.\n")

        duplicates = check_duplicate_answers(cursor)
        invalid_questions = check_invalid_question_references(cursor)
        invalid_sessions = check_invalid_session_references(cursor)
        null_answers = check_null_or_empty_answers(cursor)

        issues_found = False

        if duplicates:
            issues_found = True
            print("Duplicate answers found:")
            for session_id, question_id, count in duplicates:
                print(f"- session_id={session_id}, question_id={question_id}, duplicates={count}")
            print()

        if invalid_questions:
            issues_found = True
            print("Invalid question references found:")
            for answer_id, question_id in invalid_questions:
                print(f"- answer_id={answer_id}, invalid question_id={question_id}")
            print()

        if invalid_sessions:
            issues_found = True
            print("Invalid session references found:")
            for answer_id, session_id in invalid_sessions:
                print(f"- answer_id={answer_id}, invalid session_id={session_id}")
            print()

        if null_answers:
            issues_found = True
            print("Null or empty answers found:")
            for answer_id, session_id, question_id in null_answers:
                print(f"- answer_id={answer_id}, session_id={session_id}, question_id={question_id}")
            print()

        if not issues_found:
            print("No data issues found. Database is valid.\n")

        conn.close()

    except FileNotFoundError as e:
        print(f"Error: {e}")
    except sqlite3.OperationalError as e:
        print(f"SQLite error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()