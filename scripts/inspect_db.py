import sqlite3
import os

# Database path
DB_PATH = os.path.join('data', 'database.db')

def inspect_db():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}")
        return

    print(f"Inspecting database: {DB_PATH}")
    print("=" * 60)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    for table_name in tables:
        table = table_name[0]
        if table == 'sqlite_sequence': continue # Skip internal table

        print(f"\n📑 TABLE: {table}")
        print("-" * 60)

        # Get schema
        cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}';")
        schema = cursor.fetchone()[0]
        print("Schema:")
        print(schema)
        print("-" * 20)

        # Get rows
        print("Content (First 5 rows):")
        # Get column names
        cursor.execute(f"PRAGMA table_info({table})")
        columns = [col[1] for col in cursor.fetchall()]
        print(f"Columns: {columns}")
        
        cursor.execute(f"SELECT * FROM {table} LIMIT 5")
        rows = cursor.fetchall()
        
        if not rows:
            print("(Empty)")
        else:
            for row in rows:
                print(row)
        print("=" * 60)

    conn.close()

if __name__ == "__main__":
    inspect_db()
