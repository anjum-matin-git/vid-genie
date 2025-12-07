import sqlite3
import shutil
import os
from pathlib import Path

# 1. Clean Database
db_path = "video-agent/video_creator.db"
if not os.path.exists(db_path):
    if os.path.exists("video_creator.db"):
        db_path = "video_creator.db"

if os.path.exists(db_path):
    try:
        print(f"🧹 Cleaning database: {db_path}")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Delete ALL videos
        cursor.execute("DELETE FROM videos")
        conn.commit()
        print("✅ All video records deleted from database.")
        conn.close()
    except Exception as e:
        print(f"❌ Database error: {e}")

# 2. Clean Output Files
output_dir = Path("video-agent/output/videos")
if output_dir.exists():
    print(f"🧹 Cleaning output directory: {output_dir}")
    try:
        # Iterate and remove all user folders
        for user_dir in output_dir.glob("user_*"):
            if user_dir.is_dir():
                shutil.rmtree(user_dir)
                print(f"   removed {user_dir}")
        print("✅ All generated files deleted.")
    except Exception as e:
        print(f"❌ File error: {e}")
else:
    print("ℹ️ Output directory not found (already clean).")

