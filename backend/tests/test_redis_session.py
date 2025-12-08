import sys
import os
from pathlib import Path
import time

# Add backend directory to path
sys.path.append(str(Path(__file__).parent))

from app.chatbot.utils.redis_client import RedisClient

def test_redis_session():
    print("Testing Redis Session State...")
    
    # Initialize client
    client = RedisClient()
    if not client.client:
        print("❌ Failed to connect to Redis. Is it running?")
        return

    session_id = "test_user_123"
    
    # 1. Save Session
    print("\n1. Saving Session...")
    data = {
        "user_id": session_id,
        "step": 1,
        "messages": ["Hello", "World"],
        "timestamp": time.time()
    }
    
    if client.save_session(session_id, data):
        print("✅ Session saved successfully.")
    else:
        print("❌ Failed to save session.")
        return

    # 2. Retrieve Session
    print("\n2. Retrieving Session...")
    retrieved = client.get_session(session_id)
    
    if retrieved:
        print(f"✅ Session retrieved: {retrieved}")
        assert retrieved["user_id"] == session_id
        assert retrieved["step"] == 1
        assert len(retrieved["messages"]) == 2
    else:
        print("❌ Failed to retrieve session.")
        return

    # 3. Simulate Restart (New Client Instance)
    print("\n3. Simulating Restart (New Client)...")
    new_client = RedisClient()
    retrieved_again = new_client.get_session(session_id)
    
    if retrieved_again:
        print(f"✅ Session persisted: {retrieved_again}")
    else:
        print("❌ Session lost after restart simulation.")
        return

    # 4. Cleanup
    print("\n4. Cleaning up...")
    if client.delete_session(session_id):
        print("✅ Session deleted.")
    else:
        print("❌ Failed to delete session.")

    print("\n🎉 All Redis tests passed!")

if __name__ == "__main__":
    test_redis_session()
