"""
File: backend/app/chatbot/utils/extraction.py
Deskripsi: Utilitas untuk ekstraksi entitas dari pesan pengguna (Regex & LLM).
"""
import re
import os
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

# --- Pola Regex ---
PATTERNS = {
    "nik": r"\b\d{16}\b",
    "email": r"[\w\.-]+@[\w\.-]+\.\w+",
    "phone": r"(\+62|62|0)8[1-9][0-9]{6,11}"
}

# --- Setup LLM ---
def get_llm():
    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    return ChatOllama(
        model="llama3.2:latest", # Gunakan kembali model 3B
        base_url=ollama_host,
        temperature=0,
        format="json" # Paksa output JSON
    )

EXTRACTION_PROMPT = ChatPromptTemplate.from_template("""
Extract the {entity_name} from the user's message.
Return JSON format: {{ "value": "extracted_value" }}
If not found, return {{ "value": null }}

User Message: {message}
""")

def extract_data(entity_name: str, message: str) -> str | None:
    """
    Mengekstrak data menggunakan Regex terlebih dahulu, kemudian fallback ke LLM.
    """
    # 1. Coba Regex
    if entity_name in PATTERNS:
        match = re.search(PATTERNS[entity_name], message)
        if match:
            print(f"DEBUG: Ekstraksi Regex ({entity_name}) -> {match.group(0)}")
            return match.group(0)
            
    # 2. Coba LLM (Fallback)
    # Hanya gunakan LLM untuk entitas kompleks atau jika regex gagal tapi pengguna mungkin memberikannya dengan cara aneh
    # Untuk saat ini, kita hanya menggunakan fallback LLM untuk Nama dan Alamat (yang tidak memiliki regex)
    # atau jika kita ingin fleksibel dengan NIK (misal "NIK ku 123 spasi 456")
    
    if entity_name in ["nama", "alamat", "pekerjaan", "rincian_informasi", "tujuan_penggunaan"]:
        # Untuk field teks bebas, kita mungkin hanya mengembalikan pesan apa adanya,
        # kecuali kita ingin membersihkannya (misal menghapus "Nama saya adalah ")
        # Mari gunakan LLM untuk membersihkannya.
        try:
            llm = get_llm()
            chain = EXTRACTION_PROMPT | llm
            response = chain.invoke({"entity_name": entity_name, "message": message})
            import json
            data = json.loads(response.content)
            result = data.get("value")
            if result:
                 print(f"DEBUG: Ekstraksi LLM ({entity_name}) -> {result}")
                 return str(result)
        except Exception as e:
            print(f"Error dalam ekstraksi LLM: {e}")
            
    # Default: Kembalikan pesan apa adanya (jika bukan field regex ketat)
    # Jika ITU ADALAH field regex ketat (seperti NIK) dan regex gagal, kita kembalikan None (tidak valid)
    if entity_name in PATTERNS:
        return None
        
    return message.strip()
