"""
Migration script to add missing columns to the database.
"""
import sqlite3
import os

DB_PATH = 'video_creator.db'

def migrate():
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if column exists
        cursor.execute("PRAGMA table_info(videos)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if 'progress_message' not in columns:
            print("🔄 Adding 'progress_message' column to videos table...")
            cursor.execute("ALTER TABLE videos ADD COLUMN progress_message VARCHAR(255) DEFAULT 'Initializing agent...'")
            conn.commit()
            print("✅ Column added successfully.")
        else:
            print("✅ Column 'progress_message' already exists.")
            
        conn.close()
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")

if __name__ == "__main__":
    migrate()

