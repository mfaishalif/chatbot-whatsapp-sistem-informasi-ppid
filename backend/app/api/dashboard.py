"""
File: backend/app/api/dashboard.py
Deskripsi: Endpoint untuk data dashboard (Statistik Aktivitas).
"""
from fastapi import APIRouter, Depends
from sqlmodel import Session, select, func
from ..db.database import get_db
from ..models.permohonan import PermohonanInformasi
from datetime import datetime, timedelta
from typing import List, Dict

router = APIRouter()

@router.get("/dashboard/activity")
def get_dashboard_activity(session: Session = Depends(get_db)):
    """
    Mendapatkan statistik aktivitas harian selama 30 hari terakhir.
    Saat ini mengembalikan data real untuk Permohonan dan 0 untuk Chatbot (karena belum dipersistenkan).
    """
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=30)
    
    # Query jumlah Permohonan dikelompokkan berdasarkan tanggal
    # Catatan: SQLite tidak memiliki date_trunc sederhana, jadi kita mungkin perlu fetch dan agregasi di Python
    # atau gunakan fungsi SQL spesifik tergantung DB. 
    # Untuk kesederhanaan dan agnostik DB dengan data kecil, kita fetch dan agregasi di Python.
    
    statement = select(PermohonanInformasi.created_at).where(
        PermohonanInformasi.created_at >= start_date
    )
    results = session.exec(statement).all()
    
    # Inisialisasi dictionary dengan 0 untuk 30 hari terakhir
    activity_map = {}
    for i in range(31):
        date = (start_date + timedelta(days=i)).strftime("%Y-%m-%d")
        activity_map[date] = {"requests": 0, "chats": 0}
        
    # Agregasi data Permohonan
    for created_at in results:
        date_str = created_at.strftime("%Y-%m-%d")
        if date_str in activity_map:
            activity_map[date_str]["requests"] += 1
            
    # Format untuk frontend
    chart_data = []
    for date, counts in activity_map.items():
        # Format tanggal sebagai 'dd MMM' (contoh: '01 Nov')
        display_date = datetime.strptime(date, "%Y-%m-%d").strftime("%d %b")
        chart_data.append({
            "date": display_date,
            "requests": counts["requests"],
            "chats": counts["chats"] # Placeholder untuk saat ini
        })
        
    return chart_data
