"""
File: backend/app/api/permohonan.py
Deskripsi: Endpoint untuk mengelola Permohonan Informasi (Submit, Status, Download Berkas).
"""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from typing import Optional, List
from sqlmodel import Session, select, func
from ..db.database import get_db
from ..models.permohonan import PermohonanInformasi, BerkasDokumen
from ..crud.permohonan import create_permohonan_informasi, create_berkas_dokumen, get_permohonan_by_status, get_permohonan_by_id, update_permohonan_status
import shutil
from pathlib import Path
from datetime import datetime
from pydantic import BaseModel

router = APIRouter()

import os

# Gunakan env var atau default ke relative path (untuk dev lokal)
UPLOAD_DIRECTORY = os.getenv("UPLOAD_DIR", "uploads")
Path(UPLOAD_DIRECTORY).mkdir(parents=True, exist_ok=True)

class PermohonanResponse(BaseModel):
    id: int
    no: int
    notiket: str
    pemohon: str
    durasi: str
    status_permohonan: str
    created_at: datetime

class StatusUpdateRequest(BaseModel):
    status: str

def format_duration(duration):
    """
    Format durasi timedelta menjadi string yang mudah dibaca (Hari, Jam, Menit).
    """
    days = duration.days
    seconds = duration.seconds
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60

    parts = []
    if days > 0:
        parts.append(f"{days} hari")
    if hours > 0:
        parts.append(f"{hours} jam")
    if minutes > 0:
        parts.append(f"{minutes} menit")
    
    if not parts:
        return "0 menit"
        
    return ", ".join(parts)

class PaginatedPermohonanResponse(BaseModel):
    items: List[PermohonanResponse]
    total: int

@router.get("/permohonan", response_model=PaginatedPermohonanResponse)
def get_permohonan(
    *,
    session: Session = Depends(get_db),
    status: str = "pending",
    skip: int = 0,
    limit: int = 10
):
    """
    Mendapatkan daftar permohonan informasi dengan filter status dan pagination.
    """
    # Hitung total item untuk status yang diberikan
    if status == "all":
        count_statement = select(func.count(PermohonanInformasi.id_permohonan))
        statement = select(PermohonanInformasi).order_by(PermohonanInformasi.created_at.desc()).offset(skip).limit(limit)
    elif "," in status:
        status_list = status.split(",")
        count_statement = select(func.count(PermohonanInformasi.id_permohonan)).where(PermohonanInformasi.status_permohonan.in_(status_list))
        statement = select(PermohonanInformasi).where(PermohonanInformasi.status_permohonan.in_(status_list)).order_by(PermohonanInformasi.created_at.desc()).offset(skip).limit(limit)
    else:
        count_statement = select(func.count(PermohonanInformasi.id_permohonan)).where(PermohonanInformasi.status_permohonan == status)
        statement = select(PermohonanInformasi).where(PermohonanInformasi.status_permohonan == status).order_by(PermohonanInformasi.created_at.desc()).offset(skip).limit(limit)
    
    total = session.exec(count_statement).one()
    permohonan_list = session.exec(statement).all()
    
    response_list = []
    for i, permohonan in enumerate(permohonan_list):
        if permohonan.id_permohonan is None:
            continue

        if status == "pending":
            durasi = datetime.utcnow() - permohonan.created_at
        else:
            durasi = permohonan.updated_at - permohonan.created_at
            
        response_list.append(
            PermohonanResponse(
                id=permohonan.id_permohonan,
                no=skip + i + 1, # Sesuaikan nomor berdasarkan pagination
                notiket=f"0{permohonan.id_permohonan}/PPID/VI/2025",
                pemohon=permohonan.nama_lengkap,
                durasi=format_duration(durasi),
                status_permohonan=permohonan.status_permohonan,
                created_at=permohonan.created_at
            )
        )
    return PaginatedPermohonanResponse(items=response_list, total=total)

class BerkasResponse(BaseModel):
    id_berkas: int
    jenis_berkas: str
    nama_file_asli: str
    tipe_mime: str
    ukuran_file: int

class SinglePermohonanResponse(BaseModel):
    id_permohonan: Optional[int]
    nama_lengkap: str
    nik: str
    alamat: str
    pekerjaan: str
    no_telpon: str
    email: str
    rincian_informasi: str
    tujuan_penggunaan: str
    cara_memperoleh: str
    cara_mendapatkan_salinan: str
    status_permohonan: str
    created_at: datetime
    updated_at: datetime
    updated_at: datetime
    durasi: str
    berkas: List[BerkasResponse] = []

@router.get("/permohonan/{permohonan_id}", response_model=SinglePermohonanResponse)
def get_single_permohonan(
    *,
    session: Session = Depends(get_db),
    permohonan_id: int
):
    """
    Mendapatkan detail satu permohonan beserta berkasnya.
    """
    permohonan = get_permohonan_by_id(session, permohonan_id=permohonan_id)
    if not permohonan:
        raise HTTPException(status_code=404, detail="Permohonan tidak ditemukan")

    if permohonan.status_permohonan == "pending":
        durasi = datetime.utcnow() - permohonan.created_at
    else:
        durasi = permohonan.updated_at - permohonan.created_at
    
    return SinglePermohonanResponse(
        **permohonan.dict(),
        durasi=format_duration(durasi),
        berkas=[BerkasResponse(**b.dict()) for b in permohonan.berkas]
    )

@router.get("/berkas/{berkas_id}/download")
def download_berkas(
    *,
    session: Session = Depends(get_db),
    berkas_id: int
):
    """
    Download berkas (KTP/ToR) yang diupload user.
    """
    berkas = session.get(BerkasDokumen, berkas_id)
    if not berkas:
        raise HTTPException(status_code=404, detail="Berkas tidak ditemukan")
    
    path = Path(berkas.path_file)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File fisik tidak ditemukan di server")
        
    return FileResponse(
        path, 
        filename=berkas.nama_file_asli,
        media_type=berkas.tipe_mime
    )

import httpx
import logging

logger = logging.getLogger(__name__)

async def send_whatsapp_notification(phone_number: str, message: str):
    """
    Mengirim notifikasi WhatsApp menggunakan internal service.
    """
    try:
        # Gunakan internal DNS name 'whatsapp-service' yang didefinisikan di docker-compose
        service_url = "http://whatsapp-service:8001/api/whatsapp/send-test"
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                service_url, 
                params={"phone_number": phone_number, "message": message},
                timeout=10.0
            )
            
            if response.status_code == 200:
                logger.info(f"Notifikasi WhatsApp berhasil dikirim ke {phone_number}")
            else:
                logger.error(f"Gagal mengirim notifikasi WhatsApp: {response.status_code} - {response.text}")
                
    except Exception as e:
        logger.error(f"Error saat mengirim notifikasi WhatsApp: {e}")

@router.put("/permohonan/{permohonan_id}/status", response_model=PermohonanInformasi)
async def update_status(
    *,
    session: Session = Depends(get_db),
    permohonan_id: int,
    status_update: StatusUpdateRequest
):
    """
    Update status permohonan (misal: dari pending ke diproses).
    Dikirim notifikasi WA ke pemohon jika status berubah.
    """
    # Ambil data lama untuk cek nomor HP
    old_permohonan = get_permohonan_by_id(session, permohonan_id)
    if not old_permohonan:
        raise HTTPException(status_code=404, detail="Permohonan tidak ditemukan")

    # Update status
    permohonan = update_permohonan_status(session, permohonan_id=permohonan_id, status=status_update.status)
    
    # Kirim notifikasi jika berhasil update
    if permohonan and permohonan.no_telpon:
        message = ""
        if status_update.status.lower() == "diproses":
            message = f"Halo {permohonan.nama_lengkap}, permohonan informasi Anda dengan tiket *0{permohonan.id_permohonan}/PPID/VI/2025* sedang *DIPROSES*. Mohon tunggu update selanjutnya."
        elif status_update.status.lower() == "selesai":
            message = f"Halo {permohonan.nama_lengkap}, permohonan informasi Anda dengan tiket *0{permohonan.id_permohonan}/PPID/VI/2025* telah *SELESAI*. Silakan cek email atau datang ke kantor untuk pengambilan dokumen."
        elif status_update.status.lower() == "ditolak":
            message = f"Halo {permohonan.nama_lengkap}, mohon maaf permohonan informasi Anda dengan tiket *0{permohonan.id_permohonan}/PPID/VI/2025* *DITOLAK*. Silakan hubungi admin untuk detail lebih lanjut."
        
        if message:
            # Panggil fungsi async sebagai background task atau await langsung
            # Untuk simplisitas di sini kita await langsung (bisa diimprove pakai BackgroundTasks)
            await send_whatsapp_notification(permohonan.no_telpon, message)

    return permohonan

@router.post("/permohonan", response_model=PermohonanInformasi)
def submit_permohonan(
    *, 
    session: Session = Depends(get_db),
    nama_lengkap: str = Form(...),
    nik: str = Form(...),
    alamat: str = Form(...),
    pekerjaan: str = Form(...),
    no_telpon: str = Form(...),
    email: str = Form(...),
    rincian_informasi: str = Form(...),
    tujuan_penggunaan: str = Form(...),
    cara_memperoleh: str = Form(...),
    cara_mendapatkan_salinan: str = Form(...),
    ktp: UploadFile = File(...),
    tor: Optional[UploadFile] = File(None)
):
    """
    Submit permohonan informasi baru beserta upload file KTP dan ToR (opsional).
    """
    permohonan = PermohonanInformasi(
        nama_lengkap=nama_lengkap,
        nik=nik,
        alamat=alamat,
        pekerjaan=pekerjaan,
        no_telpon=no_telpon,
        email=email,
        rincian_informasi=rincian_informasi,
        tujuan_penggunaan=tujuan_penggunaan,
        cara_memperoleh=cara_memperoleh,
        cara_mendapatkan_salinan=cara_mendapatkan_salinan
    )
    permohonan = create_permohonan_informasi(session, permohonan)

    if not permohonan.id_permohonan:
        raise HTTPException(status_code=500, detail="Gagal membuat permohonan dan mendapatkan ID.")
        
    request_upload_dir = Path(UPLOAD_DIRECTORY) / "applications" / str(permohonan.id_permohonan)
    request_upload_dir.mkdir(parents=True, exist_ok=True)

    # Simpan KTP
    if not ktp.filename:
        raise HTTPException(status_code=400, detail="Nama file KTP tidak boleh kosong.")
    
    # Prefix filename with unique ID to prevent collision (Standardized)
    import uuid
    safe_ktp_name = "".join([c if c.isalnum() or c in "._-" else "_" for c in ktp.filename])
    ktp_filename = f"ktp_{str(uuid.uuid4())[:8]}_{safe_ktp_name}"
    ktp_path = request_upload_dir / ktp_filename
    with ktp_path.open("wb") as buffer:
        shutil.copyfileobj(ktp.file, buffer)
    
    berkas_ktp = BerkasDokumen(
        id_permohonan=permohonan.id_permohonan,
        jenis_berkas="ktp",
        nama_file_asli=ktp.filename,
        path_file=str(ktp_path),
        tipe_mime=ktp.content_type,
        ukuran_file=ktp.size
    )
    create_berkas_dokumen(session, berkas_ktp)

    # Simpan ToR jika ada
    if tor and tor.filename:
        # Standardized naming
        safe_tor_name = "".join([c if c.isalnum() or c in "._-" else "_" for c in tor.filename])
        tor_filename = f"tor_{str(uuid.uuid4())[:8]}_{safe_tor_name}"
        tor_path = request_upload_dir / tor_filename
        with tor_path.open("wb") as buffer:
            shutil.copyfileobj(tor.file, buffer)

        berkas_tor = BerkasDokumen(
            id_permohonan=permohonan.id_permohonan,
            jenis_berkas="tor",
            nama_file_asli=tor.filename,
            path_file=str(tor_path),
            tipe_mime=tor.content_type,
            ukuran_file=tor.size
        )
        create_berkas_dokumen(session, berkas_tor)

    session.refresh(permohonan)
    return permohonan
