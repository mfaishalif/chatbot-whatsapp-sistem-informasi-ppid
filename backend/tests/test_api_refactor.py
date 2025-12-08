from fastapi.testclient import TestClient
from app.main import app
from app.db.database import get_db
from sqlmodel import Session, create_engine, SQLModel
from sqlmodel.pool import StaticPool

# Use in-memory DB for testing or just mock? 
# Since we rely on pgai/pgvector which is not in sqlite, we should use the real DB or mock the DB calls.
# But we want to test the mapping logic.
# Let's use the real DB but be careful not to mess up data.
# Or just call the functions directly.

# Actually, let's just use requests against the running server if it's running.
# But the server needs to be reloaded.
# The user has uvicorn running with --reload.

import requests
import json

BASE_URL = "http://localhost:8000"

def test_api():
    print("Testing API Refactor...")
    
    # 1. Create
    import time
    timestamp = int(time.time())
    payload = {
        "namaInformasi": f"API Test Item {timestamp}",
        "konten": "This is a test item created via API refactor.",
        "sumber": f"http://test-api.com/{timestamp}",
        "kategori": "Test",
        "tags": "api,test"
    }
    
    print("1. Creating item...")
    response = requests.post(f"{BASE_URL}/api/informasi", json=payload)
    if response.status_code != 201:
        print(f"[FAILED] Create failed: {response.text}")
        return
    
    data = response.json()
    item_id = data["id"]
    print(f"[SUCCESS] Created item ID: {item_id}")
    
    # 2. Get All
    print("2. Getting all items...")
    response = requests.get(f"{BASE_URL}/api/informasi")
    if response.status_code != 200:
        print(f"[FAILED] Get All failed: {response.text}")
        return
    
    items = response.json()
    found = False
    for item in items:
        if item["id"] == item_id:
            found = True
            if item["title"] == f"API Test Item {timestamp}":
                print("[SUCCESS] Item found in list with correct title")
            else:
                print(f"[FAILED] Item title mismatch: {item['title']}")
            break
    
    if not found:
        print("[FAILED] Item not found in list")
        
    # 3. Get One
    print("3. Getting specific item...")
    response = requests.get(f"{BASE_URL}/api/informasi/{item_id}")
    if response.status_code != 200:
        print(f"[FAILED] Get One failed: {response.text}")
        return
        
    item = response.json()
    if item["content"] == "This is a test item created via API refactor.":
        print("[SUCCESS] Item content matches")
    else:
        print(f"[FAILED] Item content mismatch: {item['content']}")
        
    # 4. Update
    print("4. Updating item...")
    update_payload = {
        "namaInformasi": "API Test Item Updated",
        "konten": "Updated content.",
        "kategori": "Test Updated",
        "tags": "updated"
    }
    response = requests.put(f"{BASE_URL}/api/informasi/{item_id}", json=update_payload)
    if response.status_code != 200:
        print(f"[FAILED] Update failed: {response.text}")
        return
        
    updated_item = response.json()
    if updated_item["title"] == "API Test Item Updated":
        print("[SUCCESS] Update successful")
    else:
        print(f"[FAILED] Update mismatch: {updated_item['title']}")
        
    # 5. Delete
    print("5. Deleting item...")
    response = requests.delete(f"{BASE_URL}/api/informasi/{item_id}")
    if response.status_code != 200:
        print(f"[FAILED] Delete failed: {response.text}")
        return
        
    print("[SUCCESS] Delete successful")
    
    # Verify delete
    response = requests.get(f"{BASE_URL}/api/informasi/{item_id}")
    if response.status_code == 404:
        print("[SUCCESS] Item correctly not found after delete")
    else:
        print(f"[FAILED] Item still exists or error: {response.status_code}")

if __name__ == "__main__":
    test_api()
