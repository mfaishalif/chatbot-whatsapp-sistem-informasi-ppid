import requests
import time
import sys

BASE_URL = "http://localhost:8000/api"

def test_status_tracking():
    print("Testing scraping status tracking API...")

    # 1. Check initial status
    try:
        resp = requests.get(f"{BASE_URL}/scraping/status")
        resp.raise_for_status()
        status = resp.json()
        print(f"Initial status: {status}")
        if status["is_scraping"]:
            print("WARNING: Scraping is already running. Cannot proceed with test.")
            return
    except Exception as e:
        print(f"Failed to connect to API: {e}")
        return

    # 2. Trigger scraping (for a single target to be safe/fast, if possible, but we don't have IDs handy easily without querying DB)
    # Let's just trigger it. It runs in background.
    print("Triggering scraping...")
    resp = requests.post(f"{BASE_URL}/scraping/run", json={"target_ids": []}) # Empty list means all, or maybe we should try to find a valid ID?
    # Actually, let's fetch targets first to get a valid ID to run just one
    
    targets_resp = requests.get(f"{BASE_URL}/scraping/targets")
    targets = targets_resp.json()
    if not targets:
        print("No targets found.")
        return
        
    target_id = targets[0]["id"]
    print(f"Running scraping for target ID: {target_id}")
    
    resp = requests.post(f"{BASE_URL}/scraping/run", json={"target_ids": [target_id]})
    print(f"Trigger response: {resp.status_code}")
    
    if resp.status_code == 409:
        print("WARNING: Got 409 on first trigger. Scraping was already running despite status=False?")
    elif resp.status_code != 202:
        print(f"FAILURE: Expected 202, got {resp.status_code}")
        return

    # 3. Check status immediately
    time.sleep(0.5) # Give it a moment to update flag
    resp = requests.get(f"{BASE_URL}/scraping/status")
    status = resp.json()
    print(f"Status after trigger: {status}")
    
    if not status["is_scraping"]:
        print("FAILURE: Status should be True.")
    else:
        print("SUCCESS: Status is True.")
        
        # 4. Try to trigger again
        print("Attempting concurrent trigger...")
        resp = requests.post(f"{BASE_URL}/scraping/run", json={"target_ids": [target_id]})
        print(f"Concurrent trigger response: {resp.status_code}")
        
        if resp.status_code == 409:
            print("SUCCESS: Concurrent trigger blocked with 409.")
        else:
            print(f"FAILURE: Expected 409, got {resp.status_code}")

if __name__ == "__main__":
    test_status_tracking()
