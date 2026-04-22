import sqlite3
import os
import sys

DB_PATH = os.path.join('data', 'database.db')

def execute_query(query):
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute(query)
        
        if query.strip().upper().startswith(("SELECT", "PRAGMA")):
            rows = cursor.fetchall()
            if rows:
                # Print headers
                headers = rows[0].keys()
                print(f"\n{' | '.join(headers)}")
                print("-" * (len(headers) * 15))
                # Print rows
                for row in rows:
                    print(' | '.join(str(item) for item in row))
                print(f"\n({len(rows)} rows)")
            else:
                print("\n(No results)")
        else:
            conn.commit()
            print(f"\n✅ Query executed successfully. Rows affected: {cursor.rowcount}")
            
        conn.close()
    except Exception as e:
        print(f"\n❌ SQL Error: {e}")

def main():
    print("="*60)
    print("Database Management Tool")
    print("="*60)
    print(f"Database: {DB_PATH}")
    print("\nEnter SQL query (or 'exit' to quit):")
    print("Examples:")
    print("  SELECT * FROM residents;")
    print("  UPDATE residents SET mobile='12345' WHERE name='John';")
    print("  DELETE FROM access_logs;")
    print("-" * 60)

    while True:
        try:
            query = input("\nSQL> ")
            if query.lower() in ('exit', 'quit'):
                break
            if not query.strip():
                continue
            
            execute_query(query)
        except KeyboardInterrupt:
            break
    print("\nGoodbye!")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # execute command line arg if provided
        execute_query(" ".join(sys.argv[1:]))
    else:
        main()
