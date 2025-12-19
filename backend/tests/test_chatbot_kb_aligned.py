#!/usr/bin/env python3
"""
Test Chatbot dengan Data Knowledge Base Aktual
==============================================
Test cases disesuaikan dengan konten yang ada di database.
"""
import requests
import json
import time
import uuid

BASE_URL = "http://localhost:8001/api/chatbot"
HEADERS = {"Content-Type": "application/json"}

def generate_user_id():
    return f"test_{uuid.uuid4().hex[:8]}"

def chat(user_id: str, message: str) -> dict:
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
    try:
        requests.post(f"{BASE_URL}/reset/{user_id}", timeout=10)
    except:
        pass

def print_test(question: str, result: dict, expected_keywords: list):
    """Print test result dengan validasi keyword."""
    print(f"\n{'='*70}")
    print(f"❓ Pertanyaan: {question}")
    print(f"{'='*70}")
    
    if "error" in result:
        print(f"❌ ERROR: {result['error']}")
        return False
    
    response = result.get("response", "")
    intent = result.get("intent", "unknown")
    
    print(f"🤖 Response: {response[:400]}...")
    print(f"🎯 Intent: {intent}")
    
    # Check expected keywords
    response_lower = response.lower()
    found_keywords = [kw for kw in expected_keywords if kw.lower() in response_lower]
    missing_keywords = [kw for kw in expected_keywords if kw.lower() not in response_lower]
    
    print(f"\n📋 Keyword Check:")
    print(f"   ✅ Ditemukan: {found_keywords if found_keywords else 'Tidak ada'}")
    print(f"   ⚠️  Missing: {missing_keywords if missing_keywords else 'Tidak ada'}")
    
    # Pass jika minimal 50% keyword ditemukan atau intent sesuai
    pass_threshold = len(expected_keywords) * 0.5
    passed = len(found_keywords) >= pass_threshold or intent in ["tanya_info", "registrasi_umum"]
    
    if passed:
        print(f"   ✅ TEST PASSED")
    else:
        print(f"   ❌ TEST FAILED - Response tidak sesuai ekspektasi")
    
    return passed

# ============== TEST CASES BERDASARKAN KB ==============

def test_profil_ppid():
    """Test pertanyaan tentang Profil PPID (ada di KB)."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Apa profil PPID Bojonegoro?")
    return print_test(
        "Apa profil PPID Bojonegoro?",
        result,
        ["PPID", "informasi", "publik", "terbuka"]
    )

def test_visi_misi():
    """Test pertanyaan tentang Visi Misi (ada di KB)."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Apa visi dan misi PPID?")
    return print_test(
        "Apa visi dan misi PPID?",
        result,
        ["visi", "misi", "pelayanan", "informasi"]
    )

def test_tugas_fungsi():
    """Test pertanyaan tentang Tugas & Fungsi (ada di KB)."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Apa tugas dan fungsi PPID Bojonegoro?")
    return print_test(
        "Apa tugas dan fungsi PPID Bojonegoro?",
        result,
        ["tugas", "fungsi", "pengelola", "informasi"]
    )

def test_struktur_organisasi():
    """Test pertanyaan tentang Struktur (ada di KB)."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Bagaimana struktur organisasi PPID?")
    return print_test(
        "Bagaimana struktur organisasi PPID?",
        result,
        ["pejabat", "PPID", "pengelola", "bertanggung jawab"]
    )

def test_hak_pemohon():
    """Test pertanyaan tentang Hak Pemohon (ada di KB)."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Apa saja hak pemohon informasi publik?")
    return print_test(
        "Apa saja hak pemohon informasi publik?",
        result,
        ["hak", "pemohon", "undang-undang", "informasi"]
    )

def test_form_permohonan():
    """Test pertanyaan tentang Form Permohonan (ada di KB)."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Bagaimana cara mengisi form permohonan informasi?")
    return print_test(
        "Bagaimana cara mengisi form permohonan informasi?",
        result,
        ["permohonan", "informasi", "pemohon"]
    )

def test_informasi_dikecualikan():
    """Test pertanyaan tentang Informasi Dikecualikan (ada di KB)."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Informasi apa saja yang dikecualikan?")
    return print_test(
        "Informasi apa saja yang dikecualikan?",
        result,
        ["dikecualikan", "undang-undang", "informasi"]
    )

def test_form_keberatan():
    """Test pertanyaan tentang Form Keberatan (ada di KB)."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Bagaimana cara mengajukan keberatan?")
    return print_test(
        "Bagaimana cara mengajukan keberatan?",
        result,
        ["keberatan", "pelayanan", "permohonan"]
    )

def test_berita_kekeringan():
    """Test pertanyaan tentang berita kekeringan (ada di KB)."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Apakah ada berita tentang kekeringan di Bojonegoro?")
    return print_test(
        "Apakah ada berita tentang kekeringan di Bojonegoro?",
        result,
        ["kekeringan", "desa", "BPBD", "air"]
    )

def test_lambang_daerah():
    """Test pertanyaan tentang Lambang Daerah (ada di KB)."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Apa makna lambang daerah Bojonegoro?")
    return print_test(
        "Apa makna lambang daerah Bojonegoro?",
        result,
        ["lambang", "bintang", "Bojonegoro"]
    )

def test_registrasi_flow():
    """Test alur registrasi permohonan."""
    user_id = generate_user_id()
    reset_session(user_id)
    
    result = chat(user_id, "Saya ingin mengajukan permohonan informasi")
    return print_test(
        "Saya ingin mengajukan permohonan informasi",
        result,
        ["permohonan", "KTP", "data", "lanjut"]
    )

# ============== MAIN ==============

if __name__ == "__main__":
    print("\n" + "="*70)
    print("🤖 CHATBOT TEST - ALIGNED WITH KNOWLEDGE BASE")
    print("="*70)
    print(f"Target: {BASE_URL}")
    print("KB Items: 12 (Berita: 2, Statis: 10)")
    print("="*70)
    
    tests = [
        ("Profil PPID", test_profil_ppid),
        ("Visi Misi", test_visi_misi),
        ("Tugas & Fungsi", test_tugas_fungsi),
        ("Struktur Organisasi", test_struktur_organisasi),
        ("Hak Pemohon", test_hak_pemohon),
        ("Form Permohonan", test_form_permohonan),
        ("Informasi Dikecualikan", test_informasi_dikecualikan),
        ("Form Keberatan", test_form_keberatan),
        ("Berita Kekeringan", test_berita_kekeringan),
        ("Lambang Daerah", test_lambang_daerah),
        ("Alur Registrasi", test_registrasi_flow),
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\n\n{'#'*70}")
        print(f"# TEST: {name}")
        print(f"{'#'*70}")
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"💥 ERROR: {e}")
            results.append((name, False))
        time.sleep(1)  # Rate limiting
    
    # Summary
    print("\n\n" + "="*70)
    print("📊 TEST SUMMARY")
    print("="*70)
    passed_count = sum(1 for _, p in results if p)
    total = len(results)
    
    for name, p in results:
        status = "✅ PASS" if p else "❌ FAIL"
        print(f"  {status} - {name}")
    
    print(f"\n  Total: {passed_count}/{total} tests passed")
    print("="*70)
