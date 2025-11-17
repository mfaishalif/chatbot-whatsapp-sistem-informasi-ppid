import requests
import json
import uuid
import os

CHATBOT_URL = "http://localhost:8001/api/chatbot"
HEADERS = {"Content-Type": "application/json"}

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

def chat(user_id, message):
    try:
        response = requests.post(
            f"{CHATBOT_URL}/chat",
            headers=HEADERS,
            json={"user_id": user_id, "message": message},
            timeout=120
        )
        if response.status_code == 200:
            return response.json().get("response", "Error: No response")
        else:
            return f"Error: Status {response.status_code}"
    except Exception as e:
        return f"Error: {str(e)}"

def main():
    user_id = f"eval_{uuid.uuid4().hex[:8]}"
    results = []
    
    print(f"Fetching answers for {len(TEST_QUESTIONS)} questions...")
    
    for q in TEST_QUESTIONS:
        # Reset session to ensure clean context for each question
        requests.post(f"{CHATBOT_URL}/reset/{user_id}") 
        
        print(f"Asking: {q}")
        ans = chat(user_id, q)
        print(f"Answer: {ans[:50]}...")
        results.append({"question": q, "response": ans})
        
    with open("evaluation_raw.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print("Done. Saved to evaluation_raw.json")

if __name__ == "__main__":
    main()
