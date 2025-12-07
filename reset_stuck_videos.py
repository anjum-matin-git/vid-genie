"""
Reset stuck processing videos to failed status.
"""
import sqlite3

try:
    conn = sqlite3.connect('video_creator.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM videos WHERE status = 'processing'")
    count = cursor.fetchone()[0]
    
    if count > 0:
        cursor.execute(
            "UPDATE videos SET status = 'failed', error_message = 'Process interrupted or server restarted' WHERE status = 'processing'"
        )
        conn.commit()
        print(f"✅ Reset {cursor.rowcount} stuck videos")
    else:
        print("✅ No stuck videos found")
    
    conn.close()
except Exception as e:
    print(f"❌ Error: {e}")
