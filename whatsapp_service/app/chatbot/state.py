"""
File: backend/app/chatbot/state.py
Deskripsi: Definisi struktur data (TypedDict) untuk state chatbot dan data registrasi.
"""
from typing import TypedDict, List, Optional, Annotated, Dict, Any
from langgraph.graph.message import add_messages

class RegistrationData(TypedDict):
    nama: Optional[str]
    nik: Optional[str]
    alamat: Optional[str]
    pekerjaan: Optional[str]
    email: Optional[str]
    no_hp: Optional[str]
    rincian_informasi: Optional[str]
    tujuan_penggunaan: Optional[str]
    cara_memperoleh: Optional[str]
    cara_mendapat: Optional[str]
    ktp_file: Optional[str]  # Path file setelah upload
    tor_file: Optional[str]  # Path file setelah upload (opsional)
    step: int  # Indeks pertanyaan saat ini (0 sampai 10)
    is_editing: Optional[bool]  # Flag untuk mode editing dari konfirmasi


class ChatState(TypedDict):
    # Riwayat pesan
    messages: Annotated[List[dict], add_messages]
    
    # Identifikasi pengguna
    user_id: str
    
    # Kontrol alur percakapan
    intent: Optional[str]
    
    # State registrasi
    registration_data: Optional[RegistrationData]
    is_active_session: bool
    last_activity: float
    
    # Konteks RAG
    rag_results: Optional[List[Dict[str, Any]]]
