import requests
import json
import time
import uuid

BASE_URL = "http://localhost:8000/api/whatsapp/webhook"
HEADERS = {"Content-Type": "application/json"}

def send_message(text: str, phone: str = "6281234567890"):
    payload = {
        "object": "whatsapp_business_account",
        "entry": [{
            "id": "123456789",
            "changes": [{
                "value": {
                    "messaging_product": "whatsapp",
                    "metadata": {"display_phone_number": "123456", "phone_number_id": "123456"},
                    "contacts": [{"profile": {"name": "Test User"}, "wa_id": phone}],
                    "messages": [{
                        "from": phone,
                        "id": str(uuid.uuid4()),
                        "timestamp": str(int(time.time())),
                        "text": {"body": text},
                        "type": "text"
                    }]
                },
                "field": "messages"
            }]
        }]
    }
    try:
        response = requests.post(BASE_URL, json=payload, headers=HEADERS)
        return response.status_code
    except Exception as e:
        print(f"Error sending message: {e}")
        return None

def run_test(name: str, steps: list):
    print(f"\n--- Running Test: {name} ---")
    phone = f"628{int(time.time())}" # Unique phone for each test
    
    for i, step in enumerate(steps):
        input_text = step["input"]
        expected_keywords = step.get("expected", [])
        
        print(f"Step {i+1}: Sending '{input_text}'...")
        start_time = time.time()
        status = send_message(input_text, phone)
        latency = time.time() - start_time
        
        if status == 200:
            print(f"  -> Sent (Latency: {latency:.2f}s)")
            # Note: We can't easily check the *response content* here because the webhook 
            # is async (it sends a message back via WhatsApp API). 
            # In a real integration test, we would mock the WhatsApp API to capture the outgoing request.
            # For now, we rely on the server logs and status code 200.
            # However, we CAN check latency for caching tests.
        else:
            print(f"  -> FAILED (Status: {status})")

# --- Test Cases ---

def test_fast_path():
    run_test("Fast Path", [
        {"input": "menu", "expected": ["Menu Utama"]},
        {"input": "batal", "expected": ["dibatalkan"]},
        {"input": "help", "expected": ["bantuan"]}
    ])

def test_rag_flow():
    run_test("RAG Flow", [
        {"input": "Apa syarat permohonan informasi?", "expected": ["KTP", "identitas"]},
        {"input": "Siapa bupati bojonegoro?", "expected": ["tidak ada informasi"]} # Negative test
    ])

def test_registration_flow():
    run_test("Registration Flow", [
        {"input": "daftar", "expected": ["Nama Lengkap"]},
        {"input": "Budi Santoso", "expected": ["NIK"]},
        {"input": "NIK saya 3522000000000001 ya", "expected": ["Alamat"]}, # Smart Extraction
        {"input": "Jl. Merdeka No. 1", "expected": ["Pekerjaan"]},
        {"input": "Wiraswasta", "expected": ["Email"]},
        {"input": "budi@example.com", "expected": ["Nomor HP"]},
        {"input": "081234567890", "expected": ["Rincian"]},
        {"input": "Data Kemiskinan", "expected": ["Tujuan"]},
        {"input": "Penelitian", "expected": ["Cara Memperoleh"]},
        {"input": "Lihat", "expected": ["Cara Mendapat"]},
        {"input": "Unduh", "expected": ["KTP"]},
        {"input": "batal", "expected": ["dibatalkan"]} # Abort at upload step
    ])

def test_status_check():
    run_test("Status Check", [
        {"input": "cek status", "expected": ["Nomor HP"]},
        {"input": "081234567890", "expected": ["Status"]}
    ])

def test_caching():
    print("\n--- Running Test: Semantic Caching ---")
    phone = "628999999999"
    query = "Apa itu PPID?"
    
    # 1. First Request (Cache Miss)
    print(f"1. Sending '{query}' (Expect Cache MISS)...")
    start = time.time()
    send_message(query, phone)
    duration_1 = time.time() - start
    print(f"   Latency: {duration_1:.2f}s")
    
    time.sleep(1)
    
    # 2. Second Request (Cache Hit)
    print(f"2. Sending '{query}' (Expect Cache HIT)...")
    start = time.time()
    send_message(query, phone)
    duration_2 = time.time() - start
    print(f"   Latency: {duration_2:.2f}s")
    
    if duration_2 < duration_1:
        print("   SUCCESS: Second request was faster.")
    else:
        print("   WARNING: Second request was not faster (Cache might not be working or overhead is high).")

def test_navigation_flow():
    run_test("Navigation Flow (Back & Jump)", [
        {"input": "daftar", "expected": ["Nama Lengkap"]},
        {"input": "Budi Salah", "expected": ["NIK"]},
        {"input": "kembali", "expected": ["Nama Lengkap"]}, # Back works
        {"input": "Budi Benar", "expected": ["NIK"]},
        {"input": "3522000000000001", "expected": ["Alamat"]},
        {"input": "ganti nama", "expected": ["Nama Lengkap"]}, # Jump works
        {"input": "Budi Final", "expected": ["NIK"]}, # Resume from jump
        {"input": "batal", "expected": ["dibatalkan"]}
    ])

def test_relaxed_navigation():
    run_test("Relaxed Navigation (Informal)", [
        {"input": "daftar", "expected": ["Nama Lengkap"]},
        {"input": "Budi", "expected": ["NIK"]},
        {"input": "salah isi", "expected": ["Nama Lengkap"]}, # Informal Back
        {"input": "Budi", "expected": ["NIK"]},
        {"input": "3522000000000001", "expected": ["Alamat"]},
        {"input": "eh salah nama", "expected": ["Nama Lengkap"]}, # Informal Jump
        {"input": "batal", "expected": ["dibatalkan"]}
    ])

def test_regex_expansion():
    run_test("Regex Expansion (New Patterns)", [
        # Basa Basi Variations
        {"input": "assalamualaikum", "expected": ["Halo"]},
        {"input": "ping", "expected": ["Halo"]},
        {"input": "makasih min", "expected": ["sama-sama", "bantu"]}, 
        
        # Registration Variations
        {"input": "mau bikin permohonan", "expected": ["manual", "pandu"]},
        {"input": "butuh data", "expected": ["manual", "pandu"]},
        
        # Status Check Variations
        {"input": "gimana status permohonan saya", "expected": ["Nomor HP"]},
        {"input": "nasib permohonan", "expected": ["Nomor HP"]},
        
        # Ticket ID Variations
        {"input": "cek status tiket 123", "expected": ["tidak ditemukan", "Status"]},
        {"input": "pantau nomor #123", "expected": ["tidak ditemukan", "Status"]},
        {"input": "status 123-PPID", "expected": ["tidak ditemukan", "Status"]}
    ])

def test_registration_ux():
    run_test("Registration UX (Preview & Transitions)", [
        # 1. Happy Path: Daftar -> Preview -> Lanjut -> Nama
        {"input": "daftar", "expected": ["Persiapan Permohonan", "Foto KTP", "Lanjut"]},
        {"input": "lanjut", "expected": ["Nama Lengkap"]},
        {"input": "batal", "expected": ["dibatalkan"]},
        
        # 2. Wait Path: Daftar -> Bentar -> Wait Msg -> Siap -> Nama
        {"input": "daftar", "expected": ["Persiapan Permohonan"]},
        {"input": "bentar min siapkan ktp", "expected": ["disiapkan dulu", "Lanjut"]},
        {"input": "oke siap", "expected": ["Nama Lengkap"]},
        {"input": "batal", "expected": ["dibatalkan"]},
        
        # 3. Cancel Path: Daftar -> Gajadi
        {"input": "daftar", "expected": ["Persiapan Permohonan"]},
        {"input": "gajadi deh", "expected": ["dibatalkan"]}
    ])

def test_contextual_rag():
    print("\n--- Running Test: Contextual RAG ---")
    # 1. Ask initial question
    send_message("Apa syarat permohonan informasi?")
    time.sleep(2)
    
    # 2. Ask follow-up with reference ("itu")
    print("Step 2: Sending 'Kalau tidak punya itu gimana?' (Contextual)...")
    send_message("Kalau tidak punya itu gimana?")
    time.sleep(2)
    # We can't easily assert the answer content here without reading logs, 
    # but we can ensure it doesn't crash and returns a response.
    # Ideally we'd check if the rewritten query in logs is correct.

def test_rate_limiting():
    print("\n--- Running Test: Rate Limiting ---")
    # Send 12 messages rapidly
    for i in range(12):
        print(f"Sending spam message {i+1}...")
        send_message(f"Spam {i}")
        time.sleep(0.1)
    
    # The last few should trigger the warning.
    # We'll manually verify the logs or response.

if __name__ == "__main__":
    test_fast_path()
    test_rag_flow()
    test_contextual_rag() # New
    test_status_check()
    test_registration_ux()
    test_registration_flow()
    test_navigation_flow()
    test_relaxed_navigation()
    test_regex_expansion()
    test_caching()
    test_rate_limiting() # Run last to avoid blocking other tests
