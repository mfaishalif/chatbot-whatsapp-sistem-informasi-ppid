from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from typing import Optional, List
from sqlmodel import Session
from ..db.database import get_db
from ..models.permohonan import PermohonanInformasi, BerkasDokumen
from ..crud.permohonan import create_permohonan_informasi, create_berkas_dokumen, get_permohonan_by_status, get_permohonan_by_id, update_permohonan_status
import shutil
from pathlib import Path
from datetime import datetime
from pydantic import BaseModel

router = APIRouter()

UPLOAD_DIRECTORY = "/home/faishal/chatbot-whatsapp-ppid/uploads"
Path(UPLOAD_DIRECTORY).mkdir(parents=True, exist_ok=True)

class PermohonanResponse(BaseModel):
    id: int
    no: int
    notiket: str
    pemohon: str
    durasi: str
    status_permohonan: str

class StatusUpdateRequest(BaseModel):
    status: str

def format_duration(duration):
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

@router.get("/permohonan", response_model=List[PermohonanResponse])
def get_permohonan(
    *,
    session: Session = Depends(get_db),
    status: str = "pending"
):
    permohonan_list = get_permohonan_by_status(session, status=status)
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
                no=i + 1,
                notiket=f"0{permohonan.id_permohonan}/PPID/VI/2025", # This ticket number generation is just a placeholder
                pemohon=permohonan.nama_lengkap,
                durasi=format_duration(durasi),
                status_permohonan=permohonan.status_permohonan
            )
        )
    return response_list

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
    permohonan = get_permohonan_by_id(session, permohonan_id=permohonan_id)
    if not permohonan:
        raise HTTPException(status_code=404, detail="Permohonan not found")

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
    berkas = session.get(BerkasDokumen, berkas_id)
    if not berkas:
        raise HTTPException(status_code=404, detail="Berkas not found")
    
    path = Path(berkas.path_file)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found on server")
        
    return FileResponse(
        path, 
        filename=berkas.nama_file_asli,
        media_type=berkas.tipe_mime
    )

@router.put("/permohonan/{permohonan_id}/status", response_model=PermohonanInformasi)
def update_status(
    *,
    session: Session = Depends(get_db),
    permohonan_id: int,
    status_update: StatusUpdateRequest
):
    permohonan = update_permohonan_status(session, permohonan_id=permohonan_id, status=status_update.status)
    if not permohonan:
        raise HTTPException(status_code=404, detail="Permohonan not found")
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
        raise HTTPException(status_code=500, detail="Failed to create permohonan and get ID.")
        
    request_upload_dir = Path(UPLOAD_DIRECTORY) / str(permohonan.id_permohonan)
    request_upload_dir.mkdir(parents=True, exist_ok=True)

    # Save KTP
    if not ktp.filename:
        raise HTTPException(status_code=400, detail="KTP filename cannot be empty.")
    ktp_path = request_upload_dir / ktp.filename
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

    # Save ToR if provided
    if tor and tor.filename:
        tor_path = request_upload_dir / tor.filename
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
