#!/usr/bin/env python3
"""
File Upload Test Suite - KTP and Term of Reference Upload Tests
================================================================
Test file upload handling during registration:
1. Valid file format and size
2. Invalid file format
3. File size exceeds limit
4. Skip file upload
5. Invalid upload command format

File validation rules:
- KTP: .jpg, .jpeg, .png, .pdf (max 2MB)
- TOR: .pdf, .doc, .docx (max 5MB)

Jalankan: cd backend && source .venv/bin/activate && python tests/test_file_upload.py
"""
import requests
import base64
import time
import uuid
import os
from typing import Tuple

# Konfigurasi
CHATBOT_URL = "http://localhost:8001/api/chatbot"
HEADERS = {"Content-Type": "application/json"}

# Test data untuk registrasi
TEST_DATA = {
    "nama": "Test User",
    "nik": "3522012345678901",
    "alamat": "Jl. Test No. 123",
    "pekerjaan": "Tester",
    "email": "test@example.com",
    "no_hp": "081234567890",
    "rincian": "Data test untuk file upload",
    "tujuan": "Testing file upload",
    "cara_memperoleh": "Salinan",
    "cara_mendapat": "Email"
}


def generate_user_id():
    return f"filetest_{uuid.uuid4().hex[:8]}"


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


def generate_fake_file(size_bytes: int, content_prefix: str = "TEST") -> bytes:
    """Generate fake file content dengan ukuran tertentu."""
    # Generate random bytes
    content = (content_prefix * (size_bytes // len(content_prefix) + 1))[:size_bytes]
    return content.encode('utf-8')


def generate_fake_image(size_bytes: int) -> bytes:
    """Generate fake JPEG header followed by padding."""
    # JPEG magic bytes + padding
    jpeg_header = bytes([0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46, 0x49, 0x46])
    padding = b'\x00' * (size_bytes - len(jpeg_header))
    return jpeg_header + padding


def create_upload_command(file_type: str, filename: str, file_bytes: bytes) -> str:
    """Create upload command string."""
    base64_data = base64.b64encode(file_bytes).decode('utf-8')
    return f"upload:{file_type}:{filename}:{base64_data}"


def navigate_to_ktp_step(user_id: str) -> bool:
    """Navigate through registration to KTP upload step."""
    reset_session(user_id)
    
    # Start registration
    chat(user_id, "Saya mau daftar")
    chat(user_id, "Lanjut")
    
    # Fill all fields up to step 10 (KTP)
    for value in [TEST_DATA["nama"], TEST_DATA["nik"], TEST_DATA["alamat"], 
                  TEST_DATA["pekerjaan"], TEST_DATA["email"], TEST_DATA["no_hp"],
                  TEST_DATA["rincian"], TEST_DATA["tujuan"], TEST_DATA["cara_memperoleh"],
                  TEST_DATA["cara_mendapat"]]:
        res = chat(user_id, value)
        if "error" in res:
            return False
        time.sleep(0.2)
    
    return True


class TestResult:
    def __init__(self, name: str):
        self.name = name
        self.steps = []
        self.passed = True
    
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


# ============== TEST CASES ==============

def test_01_ktp_valid_jpg_format():
    """Test: KTP dengan format JPG yang valid."""
    result = TestResult("KTP Valid JPG Format")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False, "Navigation failed")
        return result
    
    result.add_step("Navigate to KTP step", True)
    
    # Create valid JPG file (under 2MB)
    file_bytes = generate_fake_image(500 * 1024)  # 500KB
    upload_cmd = create_upload_command("ktp", "ktp_test.jpg", file_bytes)
    
    res = chat(user_id, upload_cmd)
    # Should proceed to TOR step
    passed = "tor" in res.get("response", "").lower() or "reference" in res.get("response", "").lower()
    result.add_step("Upload KTP JPG (500KB) → Proceed to TOR", passed, res.get("response", "")[:80])
    
    return result


def test_02_ktp_valid_png_format():
    """Test: KTP dengan format PNG yang valid."""
    result = TestResult("KTP Valid PNG Format")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    # Create valid PNG-like file
    file_bytes = bytes([0x89, 0x50, 0x4E, 0x47]) + generate_fake_file(300 * 1024)
    upload_cmd = create_upload_command("ktp", "ktp_test.png", file_bytes)
    
    res = chat(user_id, upload_cmd)
    passed = "tor" in res.get("response", "").lower() or "reference" in res.get("response", "").lower()
    result.add_step("Upload KTP PNG (300KB) → Proceed to TOR", passed, res.get("response", "")[:80])
    
    return result


def test_03_ktp_valid_pdf_format():
    """Test: KTP dengan format PDF yang valid."""
    result = TestResult("KTP Valid PDF Format")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    # Create PDF-like file
    file_bytes = b"%PDF-1.4" + generate_fake_file(400 * 1024)
    upload_cmd = create_upload_command("ktp", "ktp_test.pdf", file_bytes)
    
    res = chat(user_id, upload_cmd)
    passed = "tor" in res.get("response", "").lower() or "reference" in res.get("response", "").lower()
    result.add_step("Upload KTP PDF (400KB) → Proceed to TOR", passed, res.get("response", "")[:80])
    
    return result


def test_04_ktp_invalid_format():
    """Test: KTP dengan format tidak didukung (docx)."""
    result = TestResult("KTP Invalid Format (DOCX)")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    file_bytes = generate_fake_file(100 * 1024)
    upload_cmd = create_upload_command("ktp", "ktp_test.docx", file_bytes)
    
    res = chat(user_id, upload_cmd)
    # Should show error about format
    response_lower = res.get("response", "").lower()
    passed = "format" in response_lower or "tidak didukung" in response_lower or "gunakan" in response_lower
    result.add_step("Upload KTP DOCX → Format error", passed, res.get("response", "")[:80])
    
    return result


def test_05_ktp_exceeds_size_limit():
    """Test: KTP melebihi batas ukuran (>2MB)."""
    result = TestResult("KTP Exceeds Size Limit (>2MB)")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    # Create file larger than 2MB
    file_bytes = generate_fake_image(3 * 1024 * 1024)  # 3MB
    upload_cmd = create_upload_command("ktp", "ktp_large.jpg", file_bytes)
    
    res = chat(user_id, upload_cmd)
    response_lower = res.get("response", "").lower()
    passed = "ukuran" in response_lower or "besar" in response_lower or "maksimal" in response_lower
    result.add_step("Upload KTP 3MB → Size error", passed, res.get("response", "")[:80])
    
    return result


def test_06_ktp_skip():
    """Test: Skip KTP upload."""
    result = TestResult("KTP Skip Upload")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    res = chat(user_id, "skip")
    # Should proceed to TOR
    passed = "tor" in res.get("response", "").lower() or "reference" in res.get("response", "").lower()
    result.add_step("Type 'skip' → Proceed to TOR", passed, res.get("response", "")[:80])
    
    return result


def test_07_tor_valid_pdf_format():
    """Test: TOR dengan format PDF yang valid."""
    result = TestResult("TOR Valid PDF Format")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    # Skip KTP
    chat(user_id, "skip")
    
    # Upload TOR PDF
    file_bytes = b"%PDF-1.4" + generate_fake_file(1 * 1024 * 1024)  # 1MB
    upload_cmd = create_upload_command("tor", "proposal.pdf", file_bytes)
    
    res = chat(user_id, upload_cmd)
    response_lower = res.get("response", "").lower()
    passed = "benar" in response_lower or "konfirmasi" in response_lower or "data" in response_lower
    result.add_step("Upload TOR PDF (1MB) → Show confirmation", passed, res.get("response", "")[:100])
    
    return result


def test_08_tor_valid_docx_format():
    """Test: TOR dengan format DOCX yang valid."""
    result = TestResult("TOR Valid DOCX Format")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    chat(user_id, "skip")
    
    # DOCX magic bytes
    file_bytes = bytes([0x50, 0x4B, 0x03, 0x04]) + generate_fake_file(500 * 1024)
    upload_cmd = create_upload_command("tor", "proposal.docx", file_bytes)
    
    res = chat(user_id, upload_cmd)
    response_lower = res.get("response", "").lower()
    passed = "benar" in response_lower or "konfirmasi" in response_lower or "data" in response_lower
    result.add_step("Upload TOR DOCX (500KB) → Show confirmation", passed, res.get("response", "")[:100])
    
    return result


def test_09_tor_invalid_format():
    """Test: TOR dengan format tidak didukung (jpg)."""
    result = TestResult("TOR Invalid Format (JPG)")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    chat(user_id, "skip")
    
    file_bytes = generate_fake_image(100 * 1024)
    upload_cmd = create_upload_command("tor", "proposal.jpg", file_bytes)
    
    res = chat(user_id, upload_cmd)
    response_lower = res.get("response", "").lower()
    passed = "format" in response_lower or "tidak didukung" in response_lower or "gunakan" in response_lower
    result.add_step("Upload TOR JPG → Format error", passed, res.get("response", "")[:80])
    
    return result


def test_10_tor_exceeds_size_limit():
    """Test: TOR melebihi batas ukuran (>5MB)."""
    result = TestResult("TOR Exceeds Size Limit (>5MB)")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    chat(user_id, "skip")
    
    # Create file larger than 5MB
    file_bytes = b"%PDF-1.4" + generate_fake_file(6 * 1024 * 1024)  # 6MB
    upload_cmd = create_upload_command("tor", "large_proposal.pdf", file_bytes)
    
    res = chat(user_id, upload_cmd)
    response_lower = res.get("response", "").lower()
    passed = "ukuran" in response_lower or "besar" in response_lower or "maksimal" in response_lower
    result.add_step("Upload TOR 6MB → Size error", passed, res.get("response", "")[:80])
    
    return result


def test_11_tor_skip():
    """Test: Skip TOR upload (optional field)."""
    result = TestResult("TOR Skip Upload")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    chat(user_id, "skip")  # Skip KTP
    res = chat(user_id, "skip")  # Skip TOR
    
    response_lower = res.get("response", "").lower()
    passed = "benar" in response_lower or "konfirmasi" in response_lower or "data" in response_lower
    result.add_step("Skip both files → Show confirmation", passed, res.get("response", "")[:100])
    
    return result


def test_12_invalid_upload_format():
    """Test: Format command upload tidak valid."""
    result = TestResult("Invalid Upload Command Format")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    # Invalid format - missing parts
    res = chat(user_id, "upload:ktp:test.jpg")  # Missing base64 data
    response_lower = res.get("response", "").lower()
    passed = "format" in response_lower or "salah" in response_lower or "upload" in response_lower
    result.add_step("Missing base64 data → Format error", passed, res.get("response", "")[:80])
    
    return result


def test_13_wrong_file_type():
    """Test: Tipe file tidak sesuai step (mengirim tor di step ktp)."""
    result = TestResult("Wrong File Type at Step")
    user_id = generate_user_id()
    
    if not navigate_to_ktp_step(user_id):
        result.add_step("Navigate to KTP step", False)
        return result
    result.add_step("Navigate to KTP step", True)
    
    # Send TOR at KTP step
    file_bytes = b"%PDF-1.4" + generate_fake_file(100 * 1024)
    upload_cmd = create_upload_command("tor", "proposal.pdf", file_bytes)  # Wrong type
    
    res = chat(user_id, upload_cmd)
    response_lower = res.get("response", "").lower()
    passed = "ktp" in response_lower or "tipe" in response_lower or "salah" in response_lower
    result.add_step("Upload TOR at KTP step → Type error", passed, res.get("response", "")[:80])
    
    return result


# ============== MAIN ==============

if __name__ == "__main__":
    print("\n" + "="*70)
    print("📁 FILE UPLOAD TEST SUITE")
    print("="*70)
    print(f"Target: {CHATBOT_URL}")
    print("Testing: KTP & TOR upload - format, size, validation")
    print("KTP: .jpg/.jpeg/.png/.pdf (max 2MB)")
    print("TOR: .pdf/.doc/.docx (max 5MB)")
    print("="*70)
    
    tests = [
        test_01_ktp_valid_jpg_format,
        test_02_ktp_valid_png_format,
        test_03_ktp_valid_pdf_format,
        test_04_ktp_invalid_format,
        test_05_ktp_exceeds_size_limit,
        test_06_ktp_skip,
        test_07_tor_valid_pdf_format,
        test_08_tor_valid_docx_format,
        test_09_tor_invalid_format,
        test_10_tor_exceeds_size_limit,
        test_11_tor_skip,
        test_12_invalid_upload_format,
        test_13_wrong_file_type,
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
            results.append(r)
        
        time.sleep(0.5)
    
    # Summary
    print("\n\n" + "="*70)
    print("📊 FILE UPLOAD TEST SUMMARY")
    print("="*70)
    
    passed_count = sum(1 for r in results if r.passed)
    total = len(results)
    
    print("\n📄 KTP Tests:")
    for r in results[:6]:
        status = "✅" if r.passed else "❌"
        print(f"  {status} {r.name}")
    
    print("\n📋 TOR Tests:")
    for r in results[6:11]:
        status = "✅" if r.passed else "❌"
        print(f"  {status} {r.name}")
    
    print("\n⚠️  Edge Cases:")
    for r in results[11:]:
        status = "✅" if r.passed else "❌"
        print(f"  {status} {r.name}")
    
    print(f"\n  📈 Total: {passed_count}/{total} ({passed_count/total*100:.0f}%)")
    print("="*70)
