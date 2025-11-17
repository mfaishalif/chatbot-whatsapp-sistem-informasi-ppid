import os
import sys
import time
from datetime import datetime

# Add current directory to path to allow imports
sys.path.append(os.getcwd())

from app.chatbot.utils.redis_client import RedisClient

def list_sessions():
    client = RedisClient()
    if not client.client:
        print("❌ Could not connect to Redis.")
        return

    # Scan for keys
    keys = []
    cursor = '0'
    while cursor != 0:
        cursor, batch = client.client.scan(cursor=cursor, match="session:*", count=100)
        keys.extend(batch)

    if not keys:
        print("No active sessions found.")
        return

    print(f"Found {len(keys)} active sessions:\n")
    print(f"{'PHONE NUMBER':<20} | {'STEP':<5} | {'LAST ACTIVITY':<20} | {'STATUS'}")
    print("-" * 70)

    for key in keys:
        try:
            # Key is bytes, decode it
            key_str = key.decode('utf-8')
            phone_number = key_str.replace("session:", "")
            
            # Get session data
            session = client.get_session(phone_number)
            if not session:
                continue
                
            # Extract info
            reg_data = session.get("registration_data")
            step = reg_data.get("step") if reg_data else "-"
            
            last_activity = session.get("last_activity", 0)
            last_activity_str = datetime.fromtimestamp(last_activity).strftime('%Y-%m-%d %H:%M:%S')
            
            is_active = session.get("is_active_session", False)
            status = "Active" if is_active else "Idle"
            
            print(f"{phone_number:<20} | {str(step):<5} | {last_activity_str:<20} | {status}")
            
        except Exception as e:
            print(f"Error reading key {key}: {e}")

if __name__ == "__main__":
    list_sessions()
