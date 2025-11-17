#!/usr/bin/env python3
"""
RAG Accuracy Test Suite - Verifikasi Response LLM berdasarkan Knowledge Base
============================================================================
Test ini memverifikasi bahwa chatbot:
1. Menggunakan RAG retrieval dengan benar
2. Response mengandung konten aktual dari KB (bukan hallucination)
3. LLM faithful terhadap konteks yang diberikan

Jalankan: cd backend && source .venv/bin/activate && python tests/test_rag_accuracy.py
"""
import requests
import json
import time
import uuid
import psycopg2
from typing import Dict, List, Tuple
import os
from difflib import SequenceMatcher

# Konfigurasi
CHATBOT_URL = "http://localhost:8001/api/chatbot"
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://admin:adminsecret@localhost:5432/ppid")
HEADERS = {"Content-Type": "application/json"}

# Threshold untuk similarity
SIMILARITY_THRESHOLD = 0.3  # Minimal 30% kesamaan dengan KB content
PHRASE_MATCH_THRESHOLD = 2   # Minimal 2 phrase dari KB harus ada di response


def get_all_kb_content() -> List[Dict]:
    """Ambil semua konten dari knowledge base via docker exec."""
    import subprocess
    
    cmd = '''docker exec chatbot-whatsapp-ppid-db-1 psql -d ppid -U admin -t -A -F '|||' -c "SELECT tc.title, tc.content, ci.category FROM content_items ci JOIN text_content tc ON ci.id = tc.content_item_id ORDER BY ci.id"'''
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode != 0:
        raise Exception(f"Docker exec failed: {result.stderr}")
    
    kb_items = []
    for line in result.stdout.strip().split('\n'):
        if line and '|||' in line:
            parts = line.split('|||')
            if len(parts) >= 3:
                kb_items.append({
                    "title": parts[0],
                    "content": parts[1],
                    "category": parts[2]
                })
    
    return kb_items


def extract_key_phrases(text: str, min_words: int = 3) -> List[str]:
    """Ekstrak frasa kunci dari teks (minimal 3 kata)."""
    import re
    # Bersihkan teks
    text = re.sub(r'[^\w\s]', ' ', text.lower())
    words = text.split()
    
    phrases = []
    # Generate n-grams (3-5 kata)
    for n in range(min_words, min(6, len(words) + 1)):
        for i in range(len(words) - n + 1):
            phrase = ' '.join(words[i:i+n])
            if len(phrase) > 10:  # Skip frasa pendek
                phrases.append(phrase)
    
    return phrases[:50]  # Limit untuk performa


def calculate_similarity(text1: str, text2: str) -> float:
    """Hitung similarity ratio antara dua teks."""
    return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()


def count_phrase_matches(response: str, kb_content: str) -> int:
    """Hitung berapa banyak frasa dari KB yang muncul di response."""
    kb_phrases = extract_key_phrases(kb_content)
    response_lower = response.lower()
    
    matches = 0
    for phrase in kb_phrases:
        if phrase in response_lower:
            matches += 1
    
    return matches


def generate_user_id():
    return f"ragtest_{uuid.uuid4().hex[:8]}"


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


# ============== TEST CASES ==============

class RAGTestCase:
    """Test case dengan expected KB content."""
    def __init__(self, name: str, question: str, expected_kb_title: str, 
                 expected_phrases: List[str], expected_intent: str = "tanya_info"):
        self.name = name
        self.question = question
        self.expected_kb_title = expected_kb_title
        self.expected_phrases = expected_phrases
        self.expected_intent = expected_intent


def run_rag_test(test_case: RAGTestCase, kb_data: List[Dict]) -> Tuple[bool, dict]:
    """
    Jalankan test RAG dengan verifikasi content.
    
    Returns:
        (passed: bool, details: dict)
    """
    user_id = generate_user_id()
    reset_session(user_id)
    
    # Chat dengan chatbot
    result = chat(user_id, test_case.question)
    
    if "error" in result:
        return False, {"error": result["error"]}
    
    response = result.get("response", "")
    intent = result.get("intent", "unknown")
    
    # Cari KB content yang sesuai
    kb_match = None
    for kb in kb_data:
        if test_case.expected_kb_title.lower() in kb["title"].lower():
            kb_match = kb
            break
    
    # Metrics
    details = {
        "question": test_case.question,
        "response": response[:500] + "..." if len(response) > 500 else response,
        "intent": intent,
        "expected_intent": test_case.expected_intent,
        "kb_title_matched": kb_match["title"] if kb_match else None,
        "checks": {}
    }
    
    # 1. Intent Check
    intent_ok = intent == test_case.expected_intent
    details["checks"]["intent_correct"] = intent_ok
    
    # 2. Phrase Match Check (cek frasa yang diharapkan ada di response)
    phrases_found = []
    phrases_missing = []
    for phrase in test_case.expected_phrases:
        if phrase.lower() in response.lower():
            phrases_found.append(phrase)
        else:
            phrases_missing.append(phrase)
    
    phrase_match_ratio = len(phrases_found) / len(test_case.expected_phrases) if test_case.expected_phrases else 1
    details["checks"]["phrases_found"] = phrases_found
    details["checks"]["phrases_missing"] = phrases_missing
    details["checks"]["phrase_match_ratio"] = f"{phrase_match_ratio:.0%}"
    
    # 3. KB Content Similarity (jika KB ditemukan)
    kb_similarity = 0
    kb_phrase_matches = 0
    if kb_match:
        # Similarity dengan full content
        kb_similarity = calculate_similarity(response, kb_match["content"][:1000])
        details["checks"]["kb_content_similarity"] = f"{kb_similarity:.0%}"
        
        # Phrase matches dari KB content
        kb_phrase_matches = count_phrase_matches(response, kb_match["content"])
        details["checks"]["kb_phrase_matches"] = kb_phrase_matches
    
    # 4. Hallucination Check (response tidak boleh terlalu berbeda dari KB)
    # Jika similarity sangat rendah DAN tidak ada phrase match, kemungkinan hallucination
    likely_hallucination = kb_similarity < 0.1 and kb_phrase_matches < 2 and phrase_match_ratio < 0.5
    details["checks"]["likely_hallucination"] = likely_hallucination
    
    # Overall Pass Criteria
    passed = (
        intent_ok and
        phrase_match_ratio >= 0.5 and  # Minimal 50% expected phrases
        not likely_hallucination
    )
    
    details["passed"] = passed
    
    return passed, details


def print_test_result(test_case: RAGTestCase, passed: bool, details: dict):
    """Print hasil test."""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"\n{'='*70}")
    print(f"{status} | {test_case.name}")
    print(f"{'='*70}")
    print(f"❓ Question: {test_case.question}")
    print(f"🤖 Response: {details.get('response', 'N/A')}")
    print(f"\n📊 Metrics:")
    print(f"   Intent: {details.get('intent')} (expected: {details.get('expected_intent')}) "
          f"{'✓' if details['checks'].get('intent_correct') else '✗'}")
    print(f"   Phrases Found: {details['checks'].get('phrases_found', [])}")
    print(f"   Phrases Missing: {details['checks'].get('phrases_missing', [])}")
    print(f"   Phrase Match: {details['checks'].get('phrase_match_ratio', 'N/A')}")
    
    if 'kb_content_similarity' in details['checks']:
        print(f"   KB Similarity: {details['checks']['kb_content_similarity']}")
        print(f"   KB Phrase Matches: {details['checks']['kb_phrase_matches']}")
    
    if details['checks'].get('likely_hallucination'):
        print(f"   ⚠️  WARNING: Possible hallucination detected!")
    
    return passed


# ============== TEST DEFINITIONS ==============

TEST_CASES = [
    RAGTestCase(
        name="Profil PPID",
        question="Apa profil PPID Bojonegoro?",
        expected_kb_title="Profil PPID",
        expected_phrases=["PPID", "informasi", "publik", "terbuka", "Bojonegoro"]
    ),
    RAGTestCase(
        name="Visi Misi PPID",
        question="Jelaskan visi dan misi PPID Kabupaten Bojonegoro",
        expected_kb_title="Visi Misi",
        expected_phrases=["visi", "misi", "pelayanan", "informasi", "dokumentasi"]
    ),
    RAGTestCase(
        name="Tugas dan Fungsi",
        question="Apa tugas dan fungsi PPID?",
        expected_kb_title="Tugas & Fungsi",
        expected_phrases=["tugas", "fungsi", "pengelola", "informasi", "dokumentasi"]
    ),
    RAGTestCase(
        name="Struktur Organisasi",
        question="Bagaimana struktur organisasi PPID Bojonegoro?",
        expected_kb_title="Struktur",
        expected_phrases=["PPID", "pejabat", "pengelola"]
    ),
    RAGTestCase(
        name="Hak Pemohon Informasi",
        question="Sebutkan hak-hak pemohon informasi publik",
        expected_kb_title="Hak Pemohon",
        expected_phrases=["hak", "pemohon", "informasi"]
    ),
    RAGTestCase(
        name="Informasi Dikecualikan",
        question="Informasi apa saja yang dikecualikan dari keterbukaan?",
        expected_kb_title="Informasi Dikecualikan",
        expected_phrases=["dikecualikan", "informasi", "undang-undang"]
    ),
    RAGTestCase(
        name="Form Permohonan",
        question="Bagaimana cara mengisi form permohonan informasi publik?",
        expected_kb_title="Form Permohonan",
        expected_phrases=["permohonan", "informasi", "pemohon"]
    ),
    RAGTestCase(
        name="Form Keberatan",
        question="Bagaimana prosedur pengajuan keberatan atas permohonan informasi?",
        expected_kb_title="Form Keberatan",
        expected_phrases=["keberatan", "permohonan", "pelayanan"]
    ),
    RAGTestCase(
        name="Lambang Daerah",
        question="Jelaskan makna lambang daerah Kabupaten Bojonegoro",
        expected_kb_title="Lambang Daerah",
        expected_phrases=["lambang", "Bojonegoro"]
    ),
    RAGTestCase(
        name="Berita Kekeringan",
        question="Apakah ada informasi tentang bantuan air bersih untuk desa yang kekeringan?",
        expected_kb_title="Kekeringan",
        expected_phrases=["kekeringan", "air", "desa"]
    ),
]


# ============== MAIN ==============

if __name__ == "__main__":
    print("\n" + "="*70)
    print("🧪 RAG ACCURACY TEST SUITE")
    print("="*70)
    print("Verifikasi bahwa LLM response berdasarkan konten Knowledge Base")
    print(f"Chatbot URL: {CHATBOT_URL}")
    print(f"Similarity Threshold: {SIMILARITY_THRESHOLD:.0%}")
    print("="*70)
    
    # Load KB data
    print("\n📚 Mengambil data Knowledge Base...")
    try:
        kb_data = get_all_kb_content()
        print(f"   Ditemukan {len(kb_data)} item di KB")
    except Exception as e:
        print(f"❌ Gagal mengambil KB data: {e}")
        print("   Pastikan DATABASE_URL sudah benar atau gunakan docker exec.")
        exit(1)
    
    # Run tests
    results = []
    for test_case in TEST_CASES:
        print(f"\n\n{'#'*70}")
        print(f"# TEST: {test_case.name}")
        print(f"{'#'*70}")
        
        try:
            passed, details = run_rag_test(test_case, kb_data)
            print_test_result(test_case, passed, details)
            results.append((test_case.name, passed, details))
        except Exception as e:
            print(f"💥 Error: {e}")
            results.append((test_case.name, False, {"error": str(e)}))
        
        time.sleep(1)  # Rate limiting
    
    # Summary
    print("\n\n" + "="*70)
    print("📊 RAG ACCURACY TEST SUMMARY")
    print("="*70)
    
    passed_count = sum(1 for _, p, _ in results if p)
    total = len(results)
    
    for name, passed, details in results:
        status = "✅" if passed else "❌"
        extra = ""
        if not passed and details.get("checks", {}).get("likely_hallucination"):
            extra = " (hallucination?)"
        print(f"  {status} {name}{extra}")
    
    print(f"\n  📈 Accuracy: {passed_count}/{total} ({passed_count/total*100:.0f}%)")
    
    # Hallucination check
    hallucinations = sum(1 for _, _, d in results 
                        if d.get("checks", {}).get("likely_hallucination"))
    if hallucinations > 0:
        print(f"  ⚠️  Potential Hallucinations: {hallucinations}")
    
    print("="*70)
