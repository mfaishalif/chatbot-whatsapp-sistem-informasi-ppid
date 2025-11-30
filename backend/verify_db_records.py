#!/usr/bin/env python3
import sys
sys.path.insert(0, '/home/faishal/chatbot-whatsapp-ppid/backend')

from app.db.database import get_db
from app.models.permohonan import PermohonanInformasi, BerkasDokumen
from sqlmodel import select

# Get database session
session_gen = get_db()
session = next(session_gen)

try:
    # Query latest permohonan
    statement = select(PermohonanInformasi).order_by(PermohonanInformasi.created_at.desc()).limit(3)
    permohonan_list = session.exec(statement).all()
    
    print("\n=== Latest Permohonan Informasi ===")
    for p in permohonan_list:
        print(f"\nID: {p.id_permohonan}")
        print(f"Nama: {p.nama_lengkap}")
        print(f"NIK: {p.nik}")
        print(f"Email: {p.email}")
        print(f"No Telp: {p.no_telpon}")
        print(f"Rincian: {p.rincian_informasi}")
        print(f"Status: {p.status_permohonan}")
        print(f"Created: {p.created_at}")
    
    # Query latest berkas
    statement = select(BerkasDokumen).order_by(BerkasDokumen.uploaded_at.desc()).limit(3)
    berkas_list = session.exec(statement).all()
    
    print("\n=== Latest Berkas Dokumen ===")
    for b in berkas_list:
        print(f"\nID: {b.id_berkas}")
        print(f"Permohonan ID: {b.id_permohonan}")
        print(f"Jenis: {b.jenis_berkas}")
        print(f"Nama File: {b.nama_file_asli}")
        print(f"Path: {b.path_file}")
        print(f"Ukuran: {b.ukuran_file} bytes")
        print(f"Uploaded: {b.uploaded_at}")
    
finally:
    session.close()
