import requests
import json

BASE_URL = "http://localhost:8000/api/chatbot"

def test_chatbot_api():
    print("=== Testing Chatbot API ===\n")
    
    user_id = "test_user_api"
    
    # Test 1: Initial greeting
    print("Test 1: Greeting")
    response = requests.post(f"{BASE_URL}/chat", json={
        "user_id": user_id,
        "message": "Halo"
    })
    print(f"Response: {response.json()}\n")
    
    # Test 2: RAG Query
    print("Test 2: RAG Query")
    response = requests.post(f"{BASE_URL}/chat", json={
        "user_id": user_id,
        "message": "Berikan aku video profil bojonegoro"
    })
    result = response.json()
    print(f"Intent: {result.get('intent')}")
    print(f"Response: {result.get('response')[:200]}...\n")
    
    # Test 3: Start Registration
    print("Test 3: Start Registration")
    response = requests.post(f"{BASE_URL}/chat", json={
        "user_id": user_id,
        "message": "Tolong pandu saya registrasi"
    })
    result = response.json()
    print(f"Intent: {result.get('intent')}")
    print(f"Session Active: {result.get('session_active')}")
    print(f"Response: {result.get('response')}\n")
    
    # Test 4: Continue Registration (Nome)
    print("Test 4: Answer - Nama")
    response = requests.post(f"{BASE_URL}/chat", json={
        "user_id": user_id,
        "message": "John Doe"
    })
    result = response.json()
    print(f"Response: {result.get('response')}\n")
    
    # Test 5: Session Status
    print("Test 5: Check Session Status")
    response = requests.get(f"{BASE_URL}/session/{user_id}")
    print(f"Session: {response.json()}\n")
    
    # Test 6: Reset Session
    print("Test 6: Reset Session")
    response = requests.post(f"{BASE_URL}/reset/{user_id}")
    print(f"Result: {response.json()}\n")

if __name__ == "__main__":
    test_chatbot_api()
