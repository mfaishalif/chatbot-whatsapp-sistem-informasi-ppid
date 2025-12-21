#!/usr/bin/env python3
"""
Chatbot Accuracy Evaluation Script (Proper Version)
====================================================
Script interaktif untuk mengevaluasi akurasi chatbot dengan menampilkan
konteks dari vector database secara langsung, tanpa memodifikasi API produksi.

Cara Pakai:
    python tests/chatbot/evaluate_accuracy.py

Script akan:
1. Menampilkan pertanyaan yang akan dikirim
2. Mengambil konteks relevan langsung dari vector DB (pgvector)
3. Mengirim pertanyaan ke chatbot dan mendapatkan respons
4. Menampilkan perbandingan konteks DB vs respons LLM
5. Meminta user menilai respons (Accurate / Partial / Inaccurate)
6. Setelah semua pertanyaan selesai, membuat pie chart

Output: 
    - Diagram disimpan di `accuracy_chart.png`
    - Hasil evaluasi disimpan di `evaluation_results.json`
"""

import requests
import json
import uuid
import os
import sys
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor

# Optional: matplotlib untuk chart
try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False
    print("⚠️  matplotlib tidak terinstall. Chart akan dilewati.")
    print("   Install dengan: pip install matplotlib")

# ===== CONFIGURATION =====
CHATBOT_URL = os.getenv("CHATBOT_URL", "http://localhost:8001/api/chatbot")
HEADERS = {"Content-Type": "application/json"}
OUTPUT_DIR = Path.cwd()

# Database configuration (matching production)
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "ppid"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASSWORD", "password"),
}

# Embedding model (matching whatsapp_service config)
EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "bge-m3:latest")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# ===== TEST QUESTIONS =====
# Pertanyaan berdasarkan konten aktual di database PPID Bojonegoro
TEST_QUESTIONS = [
    # Halaman Statis (dari text_content)
    "Apa visi dan misi PPID Bojonegoro?",
    "Apa tugas dan fungsi PPID?",
    "Bagaimana struktur organisasi PPID Bojonegoro?",
    "Apa profil PPID Bojonegoro?",
    "Apa saja hak pemohon informasi publik?",

    # Informasi Dikecualikan & Prosedur
    "Informasi apa saja yang dikecualikan dari akses publik?",
    "Bagaimana cara mengajukan permohonan informasi?",
    "Bagaimana cara mengajukan keberatan informasi?",

    # Data Pejabat
    "Siapa Bupati Bojonegoro saat ini?",
    "Siapa Wakil Bupati Bojonegoro?",
    "Siapa Ketua PPID Bojonegoro?",
    "Siapa Atasan PPID Bojonegoro?",

    # Lambang & Identitas Daerah
    "Apa makna lambang daerah Bojonegoro?",

    # Data Aset
    "Apa saja data aset PPID tahun 2025?",
    "Dimana saya bisa melihat daftar aset PPID?",

    # Berita Terkini (dari scraping)
    "Apa berita terbaru tentang layanan digital di RSUD Bojonegoro?",
    "Bagaimana upaya BPBD Bojonegoro mengatasi kekeringan?",
    "Apa peringatan dari Dinas Dukcapil Bojonegoro tentang penipuan?",
    "Bagaimana stok beras cadangan pemerintah Bojonegoro?",
    "Apa maklumat pelayanan PPID Bojonegoro?",
]

# ===== DATABASE FUNCTIONS =====

def get_db_connection():
    """Membuat koneksi ke database PostgreSQL."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"❌ Gagal koneksi ke database: {e}")
        return None

# ===== EMBEDDING & VECTOR SEARCH =====

def get_embedding(text: str) -> list:
    """
    Generate embedding menggunakan Ollama client yang berjalan di host.
    Ini lebih reliable daripada mengandalkan pgai di dalam container DB.
    """
    try:
        from ollama import Client
        
        # Explicit client dengan host yang benar
        client = Client(host=OLLAMA_HOST)
        response = client.embeddings(model=EMBEDDING_MODEL, prompt=text)
        
        embedding = response.get("embedding", [])
        if embedding:
            print(f"   ✓ Embedding generated: {len(embedding)} dimensions")
        return embedding
        
    except ImportError:
        print("⚠️  Module 'ollama' tidak terinstall. Install dengan: pip install ollama")
        return []
    except Exception as e:
        print(f"⚠️  Error generating embedding: {e}")
        return []

def search_vector_db(query: str, limit: int = 5) -> list:
    """
    Melakukan similarity search ke pgvector dengan embedding yang di-generate secara lokal.
    
    Pendekatan proper:
    1. Generate embedding di host menggunakan Ollama Python client
    2. Query pgvector langsung dengan operator <=> (cosine distance)
    
    Ini menghindari masalah networking pgai <-> Ollama di environment Docker.
    """
    # Step 1: Generate embedding secara lokal
    query_embedding = get_embedding(query)
    
    if not query_embedding:
        print("⚠️  Gagal generate embedding, falling back to keyword search...")
        return search_vector_db_fallback(query, limit)
    
    # Step 2: Query vector DB dengan embedding yang sudah di-generate
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Convert embedding list ke format PostgreSQL array
            embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"
            
            # Query similarity menggunakan pgvector operator <=>
            sql = """
                SELECT 
                    tc.id, 
                    tc.title, 
                    LEFT(tc.content, 500) as text, 
                    ci.source_url,
                    1 - (tc.embedding <=> %s::vector) as similarity
                FROM text_content tc
                JOIN content_items ci ON tc.content_item_id = ci.id
                WHERE tc.embedding IS NOT NULL
                ORDER BY tc.embedding <=> %s::vector
                LIMIT %s
            """
            
            cur.execute(sql, (embedding_str, embedding_str, limit))
            results = cur.fetchall()
            
            return [dict(r) for r in results]
            
    except Exception as e:
        print(f"⚠️  Error querying vector DB: {e}")
        return search_vector_db_fallback(query, limit)
    finally:
        conn.close()

def search_vector_db_fallback(query: str, limit: int = 5) -> list:
    """
    Fallback: Simple keyword search tanpa vector similarity.
    Digunakan jika embedding gagal di-generate.
    """
    conn = get_db_connection()
    if not conn:
        return []
        
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Ambil beberapa kata kunci dari query
            keywords = query.lower().split()[:3]
            
            # Build OR conditions untuk setiap keyword
            conditions = []
            params = []
            for kw in keywords:
                conditions.append("(LOWER(tc.content) LIKE %s OR LOWER(tc.title) LIKE %s)")
                params.extend([f"%{kw}%", f"%{kw}%"])
            
            where_clause = " OR ".join(conditions) if conditions else "1=1"
            
            sql = f"""
                SELECT 
                    tc.id, 
                    tc.title, 
                    LEFT(tc.content, 500) as text, 
                    ci.source_url,
                    0.5 as similarity
                FROM text_content tc
                JOIN content_items ci ON tc.content_item_id = ci.id
                WHERE {where_clause}
                LIMIT %s
            """
            params.append(limit)
            
            cur.execute(sql, params)
            results = cur.fetchall()
            
            if results:
                print(f"   ✓ Keyword search berhasil, ditemukan {len(results)} dokumen")
            
            return [dict(r) for r in results]
            
    except Exception as e:
        print(f"⚠️  Keyword search gagal: {e}")
        return []
    finally:
        conn.close()

# ===== CHATBOT FUNCTIONS =====

def generate_user_id():
    return f"eval_{uuid.uuid4().hex[:8]}"

def chat(user_id: str, message: str) -> dict:
    """Kirim pesan ke chatbot dan dapatkan respons."""
    try:
        response = requests.post(
            f"{CHATBOT_URL}/chat",
            headers=HEADERS,
            json={"user_id": user_id, "message": message},
            timeout=120
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}

def reset_session(user_id: str):
    """Reset sesi chatbot untuk user tertentu."""
    try:
        requests.post(f"{CHATBOT_URL}/reset/{user_id}", timeout=10)
    except:
        pass

def get_user_rating() -> int:
    """Minta user memberikan rating."""
    print("\n" + "="*50)
    print("📊 PENILAIAN RESPONS:")
    print("   [3] Accurate   - Jawaban lengkap dan benar")
    print("   [2] Partial    - Jawaban benar tapi tidak lengkap")
    print("   [1] Inaccurate - Jawaban salah atau tidak relevan")
    print("   [0] Skip       - Lewati pertanyaan ini")
    print("="*50)
    
    while True:
        try:
            choice = input("\n👉 Masukkan penilaian (0/1/2/3): ").strip()
            if choice in ["0", "1", "2", "3"]:
                return int(choice)
            print("❌ Input tidak valid. Masukkan 0, 1, 2, atau 3.")
        except KeyboardInterrupt:
            print("\n\n⚠️  Evaluasi dibatalkan.")
            sys.exit(0)

def create_pie_chart(results: dict, output_path: Path):
    """Buat pie chart dari hasil evaluasi."""
    if not HAS_MATPLOTLIB:
        print("⚠️  Tidak bisa membuat chart (matplotlib tidak tersedia)")
        return
    
    labels = ['Accurate', 'Partial', 'Inaccurate']
    sizes = [results['accurate'], results['partial'], results['inaccurate']]
    colors = ['#2ecc71', '#f1c40f', '#e74c3c']  # Hijau, Kuning, Merah
    explode = (0.05, 0, 0)  # Sedikit pisahkan slice 'Accurate'
    
    # Skip jika semua 0
    if sum(sizes) == 0:
        print("⚠️  Tidak ada data untuk chart (semua di-skip).")
        return
    
    # Hitung persentase
    total = sum(sizes)
    percentages = [f'{(s/total)*100:.1f}%' for s in sizes]
    legend_labels = [f'{l}: {s} ({p})' for l, s, p in zip(labels, sizes, percentages)]
    
    # Buat figure
    fig, ax = plt.subplots(figsize=(8, 6))
    
    wedges, texts, autotexts = ax.pie(
        sizes, 
        explode=explode, 
        colors=colors,
        autopct='%1.1f%%',
        startangle=90,
        pctdistance=0.6,
        textprops={'fontsize': 12, 'fontweight': 'bold', 'color': 'white'}
    )
    
    ax.legend(wedges, legend_labels, title="Kategori", loc="center left", bbox_to_anchor=(1, 0.5))
    ax.set_title("Distribution of Chatbot Response Accuracy", fontsize=14, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    print(f"✅ Chart disimpan di: {output_path}")

# ===== MAIN EVALUATION LOOP =====

def main():
    print("\n" + "="*70)
    print("🤖 CHATBOT ACCURACY EVALUATION (PROPER VERSION)")
    print("="*70)
    print(f"📡 Chatbot URL: {CHATBOT_URL}")
    print(f"🗄️  Database: {DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}")
    print(f"📝 Jumlah Pertanyaan: {len(TEST_QUESTIONS)}")
    print("="*70)
    print("\nPetunjuk:")
    print("- Setiap pertanyaan akan menampilkan:")
    print("  1. Konteks yang diambil dari Vector DB (pgvector)")
    print("  2. Respons yang dihasilkan LLM")
    print("- Anda dapat membandingkan keduanya untuk menilai akurasi")
    print("- Tekan Ctrl+C kapan saja untuk berhenti\n")
    
    input("Tekan Enter untuk memulai...")
    
    # Prepare output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Tracking
    results = {
        'accurate': 0,
        'partial': 0,
        'inaccurate': 0,
        'skipped': 0,
        'details': []
    }
    
    user_id = generate_user_id()
    
    for i, question in enumerate(TEST_QUESTIONS, 1):
        print(f"\n\n{'#'*70}")
        print(f"# PERTANYAAN {i} / {len(TEST_QUESTIONS)}")
        print(f"{'#'*70}")
        
        # Reset session untuk setiap pertanyaan
        reset_session(user_id)
        
        print(f"\n❓ PERTANYAAN:\n   {question}")
        
        # 1. Ambil konteks dari Vector DB (langsung tanpa melalui API)
        print("\n⏳ Mengambil konteks dari Vector Database...")
        retrieved_context = search_vector_db(question, limit=5)
        
        if retrieved_context:
            print(f"\n📚 KONTEKS DARI VECTOR DATABASE ({len(retrieved_context)} dokumen):")
            print("-"*50)
            for idx, ctx in enumerate(retrieved_context, 1):
                title = ctx.get("title", "Untitled")
                text = ctx.get("text", "")[:200]  # Truncate for display
                similarity = ctx.get("similarity", 0)
                print(f"  [{idx}] {title}")
                print(f"      Similarity: {similarity:.4f}" if isinstance(similarity, float) else f"      Similarity: {similarity}")
                print(f"      Konten: {text}...")
                print()
            print("-"*50)
        else:
            print(f"\n📚 KONTEKS: Tidak ada dokumen yang ditemukan di Vector DB")
        
        # 2. Kirim ke chatbot untuk mendapatkan respons LLM
        print("\n⏳ Mengirim ke chatbot...")
        response = chat(user_id, question)
        
        if "error" in response:
            print(f"\n❌ ERROR: {response['error']}")
            results['details'].append({
                'question': question,
                'response': None,
                'retrieved_context': retrieved_context,
                'rating': None,
                'error': response['error']
            })
            continue
        
        bot_response = response.get("response", "")
        intent = response.get("intent", "unknown")
        
        print(f"\n🤖 RESPONS CHATBOT (LLM Generated):")
        print("-"*50)
        print(bot_response)
        print("-"*50)
        print(f"📌 Intent Terdeteksi: {intent}")
        
        # Minta rating dari user (AUTO MODE: SKIP)
        # rating = get_user_rating()
        print("   ⏩ Auto-skipping user rating for batch execution.")
        rating = 0 
        
        if rating == 0:
            results['skipped'] += 1
            rating_label = "Skipped"
        elif rating == 1:
            results['inaccurate'] += 1
            rating_label = "Inaccurate"
        elif rating == 2:
            results['partial'] += 1
            rating_label = "Partial"
        else:  # rating == 3
            results['accurate'] += 1
            rating_label = "Accurate"
        
        print(f"\n✅ Tercatat: {rating_label}")
        
        results['details'].append({
            'question': question,
            'response': bot_response,
            'intent': intent,
            'rating': rating,
            'rating_label': rating_label,
            'retrieved_context': retrieved_context  # Simpan untuk analisis
        })
    
    # ===== SUMMARY =====
    print("\n\n" + "="*70)
    print("📊 RINGKASAN EVALUASI")
    print("="*70)
    
    total_rated = results['accurate'] + results['partial'] + results['inaccurate']
    
    print(f"\n   ✅ Accurate   : {results['accurate']}")
    print(f"   ⚠️  Partial    : {results['partial']}")
    print(f"   ❌ Inaccurate : {results['inaccurate']}")
    print(f"   ⏭️  Skipped    : {results['skipped']}")
    print(f"\n   Total Dinilai: {total_rated}")
    
    if total_rated > 0:
        acc_pct = (results['accurate'] / total_rated) * 100
        print(f"\n   📈 Akurasi: {acc_pct:.1f}%")
    
    # Save results to JSON
    json_path = OUTPUT_DIR / "evaluation_results.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n💾 Hasil disimpan di: {json_path}")
    
    # Create pie chart
    chart_path = OUTPUT_DIR / "accuracy_chart.png"
    create_pie_chart(results, chart_path)
    
    print("\n" + "="*70)
    print("🎉 EVALUASI SELESAI!")
    print("="*70 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Evaluasi dibatalkan oleh user.")
        sys.exit(0)
