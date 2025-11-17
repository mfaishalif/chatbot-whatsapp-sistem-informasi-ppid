#!/usr/bin/env python3
"""
Registration Flow Test Suite - Comprehensive Test Cases
========================================================
Test lengkap alur registrasi permohonan informasi:
1. Full registration flow (happy path)
2. Cancellation at various stages
3. Back/Previous navigation
4. Field correction/editing
5. Validation testing

Jalankan: cd backend && source .venv/bin/activate && python tests/test_registration_flow.py
"""
import requests
import json
import time
import uuid
from typing import List, Tuple, Callable

# Konfigurasi
CHATBOT_URL = "http://localhost:8001/api/chatbot"
HEADERS = {"Content-Type": "application/json"}

# Test data
TEST_DATA = {
    "nama": "Budi Santoso",
    "nik": "3522012345678901",
    "alamat": "Jl. Merdeka No. 123, Bojonegoro",
    "pekerjaan": "Pegawai Swasta",
    "email": "budi.santoso@example.com",
    "no_hp": "081234567890",
    "rincian": "Data anggaran pembangunan jalan desa tahun 2024",
    "tujuan": "Untuk keperluan penelitian akademis",
    "cara_memperoleh": "Salinan",
    "cara_mendapat": "Email"
}

# Alternative test data for editing
TEST_DATA_ALT = {
    "nama": "Siti Aminah",
    "nik": "3522019876543210",
    "alamat": "Jl. Kemerdekaan No. 456, Bojonegoro",
    "email": "siti.aminah@example.com"
}


def generate_user_id():
    return f"regtest_{uuid.uuid4().hex[:8]}"


def chat(user_id: str, message: str) -> dict:
    """Kirim pesan ke chatbot."""
    try:
        response = requests.post(
            f"{CHATBOT_URL}/chat",
            headers=HEADERS,
            json={"user_id": user_id, "message": message},
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def reset_session(user_id: str):
    try:
        requests.post(f"{CHATBOT_URL}/reset/{user_id}", timeout=10)
    except:
        pass


def get_session(user_id: str) -> dict:
    try:
        response = requests.get(f"{CHATBOT_URL}/session/{user_id}", timeout=10)
        return response.json()
    except:
        return {}


class TestResult:
    def __init__(self, name: str):
        self.name = name
        self.steps = []
        self.passed = True
        self.error = None
    
    def add_step(self, desc: str, passed: bool, details: str = ""):
        self.steps.append((desc, passed, details))
        if not passed:
            self.passed = False
    
    def print_result(self):
        status = "✅ PASS" if self.passed else "❌ FAIL"
        print(f"\n{'='*70}")
        print(f"{status} | {self.name}")
        print(f"{'='*70}")
        for desc, passed, details in self.steps:
            s = "✓" if passed else "✗"
            print(f"  {s} {desc}")
            if details and not passed:
                print(f"      └─ {details[:100]}")


# ============== TEST HELPER FUNCTIONS ==============

def assert_contains(response: dict, keywords: List[str], step_name: str) -> Tuple[bool, str]:
    """Check if response contains expected keywords."""
    if "error" in response:
        return False, f"Error: {response['error']}"
    
    text = response.get("response", "").lower()
    missing = [kw for kw in keywords if kw.lower() not in text]
    
    if missing:
        return False, f"Missing: {missing}"
    return True, ""


def start_registration(user_id: str) -> Tuple[dict, bool]:
    """Start registration flow and confirm preview."""
    result = chat(user_id, "Saya ingin mengajukan permohonan informasi")
    if "error" in result:
        return result, False
    
    # Should show preview
    if "persiapan" not in result.get("response", "").lower():
        return result, False
    
    # Confirm to start
    result = chat(user_id, "Lanjut")
    return result, "nama" in result.get("response", "").lower()


# ============== TEST CASES ==============

def test_01_full_registration_happy_path():
    """Test 1: Complete registration flow (happy path)."""
    result = TestResult("Full Registration Happy Path")
    user_id = generate_user_id()
    reset_session(user_id)
    
    # Step 1: Trigger registration
    res = chat(user_id, "Saya ingin mengajukan permohonan informasi")
    passed, detail = assert_contains(res, ["siap", "lanjut"], "Preview")
    result.add_step("Trigger registration → Show preview", passed, detail)
    if not passed: return result
    
    # Step 2: Start
    res = chat(user_id, "Lanjut")
    passed, detail = assert_contains(res, ["nama", "lengkap"], "Start")
    result.add_step("Type 'Lanjut' → Ask nama", passed, detail)
    if not passed: return result
    
    # Step 3-14: Fill all fields
    fields = [
        ("nama", TEST_DATA["nama"]),
        ("nik", TEST_DATA["nik"]),
        ("alamat", TEST_DATA["alamat"]),
        ("pekerjaan", TEST_DATA["pekerjaan"]),
        ("email", TEST_DATA["email"]),
        ("no_hp", TEST_DATA["no_hp"]),
        ("rincian", TEST_DATA["rincian"]),
        ("tujuan", TEST_DATA["tujuan"]),
        ("cara_memperoleh", TEST_DATA["cara_memperoleh"]),
        ("cara_mendapat", TEST_DATA["cara_mendapat"]),
        ("ktp", "skip"),
        ("tor", "skip"),
    ]
    
    for i, (field, value) in enumerate(fields):
        res = chat(user_id, value)
        if i < len(fields) - 1:
            # Should ask next field
            result.add_step(f"Fill {field} → Next question", "error" not in res, 
                          res.get("error", "")[:50] if "error" in res else "")
        else:
            # Should show confirmation
            passed = "benar" in res.get("response", "").lower() or "konfirmasi" in res.get("response", "").lower()
            result.add_step("Fill all fields → Show confirmation", passed, res.get("response", "")[:80])
        
        if "error" in res:
            return result
        time.sleep(0.3)
    
    # Step 15: Confirm
    res = chat(user_id, "Ya")
    passed = "berhasil" in res.get("response", "").lower() or "registrasi" in res.get("response", "").lower()
    result.add_step("Confirm 'Ya' → Registration success", passed, res.get("response", "")[:100])
    
    return result


def test_02_cancel_at_preview():
    """Test 2: Cancel at preview stage."""
    result = TestResult("Cancel at Preview Stage")
    user_id = generate_user_id()
    reset_session(user_id)
    
    # Trigger
    res = chat(user_id, "Saya mau daftar permohonan")
    passed, _ = assert_contains(res, ["siap"], "Preview")
    result.add_step("Trigger registration", passed)
    
    # Cancel
    res = chat(user_id, "Batal")
    passed = "batal" in res.get("response", "").lower() or "dibatalkan" in res.get("response", "").lower()
    result.add_step("Type 'Batal' → Session cancelled", passed, res.get("response", "")[:50])
    
    # Verify session cleared
    session = get_session(user_id)
    passed = not session.get("registration_active", False)
    result.add_step("Session cleared", passed)
    
    return result


def test_03_cancel_mid_flow():
    """Test 3: Cancel in the middle of registration."""
    result = TestResult("Cancel Mid-Flow")
    user_id = generate_user_id()
    reset_session(user_id)
    
    # Start
    chat(user_id, "Saya ingin mengajukan permohonan")
    chat(user_id, "Lanjut")
    chat(user_id, TEST_DATA["nama"])  # Step 0
    chat(user_id, TEST_DATA["nik"])   # Step 1
    chat(user_id, TEST_DATA["alamat"]) # Step 2
    
    result.add_step("Fill 3 fields (nama, nik, alamat)", True)
    
    # Cancel mid-way
    res = chat(user_id, "Batal")
    passed = "batal" in res.get("response", "").lower()
    result.add_step("Type 'Batal' at step 3 → Session cancelled", passed, res.get("response", "")[:50])
    
    # Verify
    session = get_session(user_id)
    passed = not session.get("registration_active", False)
    result.add_step("Session cleared after cancel", passed)
    
    return result


def test_04_cancel_variations():
    """Test 4: Various cancel keywords."""
    result = TestResult("Cancel Keyword Variations")
    
    cancel_words = ["batal", "cancel", "tidak jadi", "ga jadi", "stop"]
    
    for word in cancel_words:
        user_id = generate_user_id()
        reset_session(user_id)
        
        chat(user_id, "Saya mau daftar")
        res = chat(user_id, word)
        passed = "batal" in res.get("response", "").lower() or "dibatalkan" in res.get("response", "").lower()
        result.add_step(f"Cancel with '{word}'", passed, res.get("response", "")[:40])
        time.sleep(0.3)
    
    return result


def test_05_back_navigation():
    """Test 5: Back navigation to previous step."""
    result = TestResult("Back Navigation")
    user_id = generate_user_id()
    reset_session(user_id)
    
    # Start and fill a few fields
    chat(user_id, "Saya mau daftar")
    chat(user_id, "Lanjut")
    chat(user_id, TEST_DATA["nama"])  # Step 0
    chat(user_id, TEST_DATA["nik"])   # Step 1
    
    result.add_step("Fill nama & nik", True)
    
    # Go back
    res = chat(user_id, "kembali")
    passed = "ulangi" in res.get("response", "").lower() or "nik" in res.get("response", "").lower()
    result.add_step("Type 'kembali' → Return to NIK", passed, res.get("response", "")[:60])
    
    # Fill again with different value
    res = chat(user_id, "3522010987654321")  # Different NIK
    result.add_step("Fill NIK again → Continue flow", "error" not in res)
    
    return result


def test_06_back_variations():
    """Test 6: Various back keywords."""
    result = TestResult("Back Keyword Variations")
    
    back_words = ["kembali", "back", "mundur", "sebelumnya", "ulangi"]
    
    for word in back_words:
        user_id = generate_user_id()
        reset_session(user_id)
        
        chat(user_id, "Saya mau daftar")
        chat(user_id, "Lanjut")
        chat(user_id, TEST_DATA["nama"])
        chat(user_id, TEST_DATA["nik"])
        
        res = chat(user_id, word)
        passed = any(kw in res.get("response", "").lower() for kw in ["ulangi", "nik", "sebelum"])
        result.add_step(f"Back with '{word}'", passed, res.get("response", "")[:40])
        time.sleep(0.3)
    
    return result


def test_07_edit_specific_field():
    """Test 7: Edit a specific field mid-flow."""
    result = TestResult("Edit Specific Field Mid-Flow")
    user_id = generate_user_id()
    reset_session(user_id)
    
    # Start and fill several fields
    chat(user_id, "Saya mau daftar")
    chat(user_id, "Lanjut")
    chat(user_id, TEST_DATA["nama"])
    chat(user_id, TEST_DATA["nik"])
    chat(user_id, TEST_DATA["alamat"])
    chat(user_id, TEST_DATA["pekerjaan"])
    
    result.add_step("Fill 4 fields (nama, nik, alamat, pekerjaan)", True)
    
    # Want to change nama
    res = chat(user_id, "ganti nama")
    passed = "nama" in res.get("response", "").lower() and ("masukkan" in res.get("response", "").lower() or "silakan" in res.get("response", "").lower())
    result.add_step("Type 'ganti nama' → Prompt for new nama", passed, res.get("response", "")[:60])
    
    # Provide new name
    res = chat(user_id, TEST_DATA_ALT["nama"])
    result.add_step("Input new nama → Continue flow", "error" not in res)
    
    return result


def test_08_edit_at_confirmation():
    """Test 8: Edit field at confirmation stage."""
    result = TestResult("Edit at Confirmation Stage")
    user_id = generate_user_id()
    reset_session(user_id)
    
    # Complete all fields quickly
    chat(user_id, "Saya mau daftar")
    chat(user_id, "Lanjut")
    
    for value in [TEST_DATA["nama"], TEST_DATA["nik"], TEST_DATA["alamat"], 
                  TEST_DATA["pekerjaan"], TEST_DATA["email"], TEST_DATA["no_hp"],
                  TEST_DATA["rincian"], TEST_DATA["tujuan"], TEST_DATA["cara_memperoleh"],
                  TEST_DATA["cara_mendapat"], "skip", "skip"]:
        chat(user_id, value)
        time.sleep(0.2)
    
    result.add_step("Complete all fields → At confirmation", True)
    
    # Say no to edit
    res = chat(user_id, "Tidak, ganti email")
    passed = "email" in res.get("response", "").lower() or "masukkan" in res.get("response", "").lower()
    result.add_step("Say 'Tidak, ganti email' → Prompt for new email", passed, res.get("response", "")[:60])
    
    # Provide new email
    res = chat(user_id, TEST_DATA_ALT["email"])
    passed = "benar" in res.get("response", "").lower() or "konfirmasi" in res.get("response", "").lower()
    result.add_step("Input new email → Back to confirmation", passed, res.get("response", "")[:60])
    
    return result


def test_09_edit_without_specifying_field():
    """Test 9: Say 'tidak' at confirmation without specifying field."""
    result = TestResult("Edit Without Specifying Field")
    user_id = generate_user_id()
    reset_session(user_id)
    
    # Complete all fields
    chat(user_id, "Saya mau daftar")
    chat(user_id, "Lanjut")
    
    for value in [TEST_DATA["nama"], TEST_DATA["nik"], TEST_DATA["alamat"], 
                  TEST_DATA["pekerjaan"], TEST_DATA["email"], TEST_DATA["no_hp"],
                  TEST_DATA["rincian"], TEST_DATA["tujuan"], TEST_DATA["cara_memperoleh"],
                  TEST_DATA["cara_mendapat"], "skip", "skip"]:
        chat(user_id, value)
        time.sleep(0.2)
    
    result.add_step("Complete all fields", True)
    
    # Say just 'tidak'
    res = chat(user_id, "Tidak")
    passed = "bagian mana" in res.get("response", "").lower() or "diperbaiki" in res.get("response", "").lower()
    result.add_step("Say 'Tidak' → Ask which field to edit", passed, res.get("response", "")[:80])
    
    # Specify field
    res = chat(user_id, "alamat")
    passed = "alamat" in res.get("response", "").lower() or "masukkan" in res.get("response", "").lower()
    result.add_step("Say 'alamat' → Prompt for new alamat", passed, res.get("response", "")[:60])
    
    return result


def test_10_validation_nik():
    """Test 10: NIK validation (must be 16 digits)."""
    result = TestResult("NIK Validation")
    user_id = generate_user_id()
    reset_session(user_id)
    
    chat(user_id, "Saya mau daftar")
    chat(user_id, "Lanjut")
    chat(user_id, TEST_DATA["nama"])
    
    result.add_step("Ready to input NIK", True)
    
    # Invalid NIK (too short)
    res = chat(user_id, "12345")
    passed = "16 digit" in res.get("response", "").lower() or "tidak valid" in res.get("response", "").lower()
    result.add_step("Input '12345' → Validation error", passed, res.get("response", "")[:60])
    
    # Invalid NIK (with letters)
    res = chat(user_id, "1234abcd56789012")
    passed = "16 digit" in res.get("response", "").lower() or "angka" in res.get("response", "").lower() or "nik" in res.get("response", "").lower()
    result.add_step("Input with letters → Validation error", passed, res.get("response", "")[:60])
    
    # Valid NIK
    res = chat(user_id, TEST_DATA["nik"])
    passed = "alamat" in res.get("response", "").lower()
    result.add_step("Input valid NIK → Proceed to alamat", passed, res.get("response", "")[:60])
    
    return result


def test_11_validation_email():
    """Test 11: Email validation."""
    result = TestResult("Email Validation")
    user_id = generate_user_id()
    reset_session(user_id)
    
    chat(user_id, "Saya mau daftar")
    chat(user_id, "Lanjut")
    chat(user_id, TEST_DATA["nama"])
    chat(user_id, TEST_DATA["nik"])
    chat(user_id, TEST_DATA["alamat"])
    chat(user_id, TEST_DATA["pekerjaan"])
    
    result.add_step("Ready to input email", True)
    
    # Invalid email
    res = chat(user_id, "bukan.email")
    passed = "email" in res.get("response", "").lower() and ("tidak valid" in res.get("response", "").lower() or "format" in res.get("response", "").lower())
    result.add_step("Input 'bukan.email' → Validation error", passed, res.get("response", "")[:60])
    
    # Valid email
    res = chat(user_id, TEST_DATA["email"])
    passed = "hp" in res.get("response", "").lower() or "whatsapp" in res.get("response", "").lower()
    result.add_step("Input valid email → Proceed to HP", passed, res.get("response", "")[:60])
    
    return result


def test_12_session_persistence():
    """Test 12: Session persists across messages."""
    result = TestResult("Session Persistence")
    user_id = generate_user_id()
    reset_session(user_id)
    
    # Start
    chat(user_id, "Saya mau daftar")
    chat(user_id, "Lanjut")
    chat(user_id, TEST_DATA["nama"])
    
    # Check session
    session = get_session(user_id)
    passed = session.get("registration_active", False)
    result.add_step("After 3 messages → Session active", passed, str(session))
    
    chat(user_id, TEST_DATA["nik"])
    chat(user_id, TEST_DATA["alamat"])
    
    session = get_session(user_id)
    result.add_step("After 5 messages → Session still active", session.get("registration_active", False))
    
    return result


# ============== MAIN ==============

if __name__ == "__main__":
    print("\n" + "="*70)
    print("📋 REGISTRATION FLOW TEST SUITE")
    print("="*70)
    print(f"Target: {CHATBOT_URL}")
    print("Testing: Full flow, Cancellation, Back, Edit, Validation")
    print("="*70)
    
    tests = [
        test_01_full_registration_happy_path,
        test_02_cancel_at_preview,
        test_03_cancel_mid_flow,
        test_04_cancel_variations,
        test_05_back_navigation,
        test_06_back_variations,
        test_07_edit_specific_field,
        test_08_edit_at_confirmation,
        test_09_edit_without_specifying_field,
        test_10_validation_nik,
        test_11_validation_email,
        test_12_session_persistence,
    ]
    
    results = []
    for test_func in tests:
        print(f"\n\n{'#'*70}")
        print(f"# Running: {test_func.__name__}")
        print(f"{'#'*70}")
        
        try:
            result = test_func()
            result.print_result()
            results.append(result)
        except Exception as e:
            print(f"💥 Error: {e}")
            r = TestResult(test_func.__name__)
            r.passed = False
            r.error = str(e)
            results.append(r)
        
        time.sleep(0.5)
    
    # Summary
    print("\n\n" + "="*70)
    print("📊 REGISTRATION FLOW TEST SUMMARY")
    print("="*70)
    
    passed_count = sum(1 for r in results if r.passed)
    total = len(results)
    
    for r in results:
        status = "✅" if r.passed else "❌"
        print(f"  {status} {r.name}")
    
    print(f"\n  📈 Total: {passed_count}/{total} ({passed_count/total*100:.0f}%)")
    print("="*70)
