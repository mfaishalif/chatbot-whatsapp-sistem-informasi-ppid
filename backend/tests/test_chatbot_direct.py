#!/usr/bin/env python3
"""
Test Chatbot Langsung via API (bypass WhatsApp Webhook)
========================================================
Script ini menguji kemampuan chatbot secara langsung melalui 
endpoint /api/chatbot/chat tanpa memerlukan WhatsApp webhook.

Jalankan: python test_chatbot_direct.py
"""
import requests
import json
import time
import uuid

# Konfigurasi
BASE_URL = "http://localhost:8001/api/chatbot"  # whatsapp-service port
HEADERS = {"Content-Type": "application/json"}

def generate_user_id():
    """Generate unique user ID untuk testing."""
    return f"test_{uuid.uuid4().hex[:8]}"

def chat(user_id: str, message: str) -> dict:
    """Kirim pesan ke chatbot dan terima respons."""
    try:
        response = requests.post(
            f"{BASE_URL}/chat",
            headers=HEADERS,
            json={"user_id": user_id, "message": message},
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}

def reset_session(user_id: str):
    """Reset session untuk user."""
    try:
        response = requests.post(f"{BASE_URL}/reset/{user_id}", timeout=10)
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def get_session(user_id: str):
    """Get session info untuk debugging."""
    try:
        response = requests.get(f"{BASE_URL}/session/{user_id}", timeout=10)
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def get_status():
    """Get chatbot/RAG status."""
    try:
        response = requests.get(f"{BASE_URL}/status", timeout=10)
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def print_response(label: str, data: dict):
    """Format dan print response."""
    print(f"\n{'='*60}")
    print(f"📌 {label}")
    print(f"{'='*60}")
    if "error" in data:
        print(f"❌ Error: {data['error']}")
    else:
        if "response" in data:
            print(f"🤖 Response: {data['response'][:500]}...")
            if data.get("intent"):
                print(f"🎯 Intent: {data['intent']}")
            if data.get("session_active"):
                print(f"📝 Session Active: {data['session_active']}")
        else:
            print(json.dumps(data, indent=2, ensure_ascii=False))

def run_test(name: str, test_func):
    """Jalankan test dengan handling error."""
    print(f"\n\n{'#'*60}")
    print(f"# TEST: {name}")
    print(f"{'#'*60}")
    try:
        test_func()
        print(f"\n✅ {name} - PASSED")
        return True
    except AssertionError as e:
        print(f"\n❌ {name} - FAILED: {e}")
        return False
    except Exception as e:
        print(f"\n💥 {name} - ERROR: {e}")
        return False

# ============== TEST CASES ==============

def test_1_status_check():
    """Test 1: Cek status chatbot dan RAG engine."""
    status = get_status()
    print_response("Status Chatbot", status)
    
    assert "error" not in status, f"Status error: {status.get('error')}"
    assert status.get("status") in ["ready", "error"], "Status tidak valid"
    print(f"   Vector count: {status.get('vector_count', 0)}")
    print(f"   Redis: {'Connected' if status.get('redis_connected') else 'Disconnected'}")

def test_2_simple_greeting():
    """Test 2: Tes sapaan sederhana."""
    user_id = generate_user_id()
    
    # Reset dulu
    reset_session(user_id)
    
    # Test sapaan
    result = chat(user_id, "Halo")
    print_response("Sapaan 'Halo'", result)
    
    assert "error" not in result, f"Chat error: {result.get('error')}"
    assert result.get("response"), "Response kosong"

def test_3_rag_query():
    """Test 3: Tes pertanyaan yang membutuhkan RAG."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    questions = [
        "Apa itu PPID?",
        "Bagaimana cara mengajukan permohonan informasi?",
        "Apa saja syarat permohonan informasi publik?"
    ]
    
    for q in questions:
        result = chat(user_id, q)
        print_response(f"RAG Query: '{q}'", result)
        assert "error" not in result
        time.sleep(1)  # Rate limiting

def test_4_registration_flow():
    """Test 4: Tes alur pendaftaran permohonan."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    # Step 1: Mulai pendaftaran
    result = chat(user_id, "Saya ingin mengajukan permohonan informasi")
    print_response("Step 1: Mulai Pendaftaran", result)
    assert "error" not in result
    
    # Check session
    session = get_session(user_id)
    print_response("Session Info", session)

def test_5_status_inquiry():
    """Test 5: Tes cek status permohonan."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Cek status permohonan saya")
    print_response("Cek Status", result)
    assert "error" not in result

def test_6_navigation():
    """Test 6: Tes navigasi menu."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    commands = ["menu", "bantuan", "help"]
    
    for cmd in commands:
        result = chat(user_id, cmd)
        print_response(f"Navigation: '{cmd}'", result)
        assert "error" not in result
        time.sleep(0.5)

def test_7_multi_turn():
    """Test 7: Tes percakapan multi-turn."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    conversation = [
        "Halo",
        "Saya mau tanya tentang PPID",
        "Bagaimana cara mendaftar?",
        "Terima kasih"
    ]
    
    for msg in conversation:
        result = chat(user_id, msg)
        print_response(f"Multi-turn: '{msg}'", result)
        assert "error" not in result
        time.sleep(1)

def test_8_edge_cases():
    """Test 8: Tes edge cases."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    edge_cases = [
        "",  # Empty message
        "a" * 1000,  # Very long message
        "🎉🎊🎁",  # Emoji only
        "SELECT * FROM users;",  # SQL injection attempt
        "<script>alert('xss')</script>",  # XSS attempt
    ]
    
    for msg in edge_cases:
        display_msg = msg[:50] + "..." if len(msg) > 50 else msg
        result = chat(user_id, msg)
        print_response(f"Edge Case: '{display_msg}'", result)
        # Should not crash, may return error gracefully
        time.sleep(0.5)

# ============== MAIN ==============

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🤖 COMPREHENSIVE CHATBOT TEST SUITE")
    print("="*60)
    print("Mode: Direct API (bypass WhatsApp webhook)")
    print(f"Target: {BASE_URL}")
    print("="*60)
    
    tests = [
        ("Status Check", test_1_status_check),
        ("Simple Greeting", test_2_simple_greeting),
        ("RAG Query", test_3_rag_query),
        ("Registration Flow", test_4_registration_flow),
        ("Status Inquiry", test_5_status_inquiry),
        ("Navigation", test_6_navigation),
        ("Multi-turn Conversation", test_7_multi_turn),
        ("Edge Cases", test_8_edge_cases),
    ]
    
    results = []
    for name, test_func in tests:
        passed = run_test(name, test_func)
        results.append((name, passed))
    
    # Summary
    print("\n\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    passed = sum(1 for _, p in results if p)
    total = len(results)
    
    for name, p in results:
        status = "✅ PASS" if p else "❌ FAIL"
        print(f"  {status} - {name}")
    
    print(f"\n  Total: {passed}/{total} tests passed")
    print("="*60)
