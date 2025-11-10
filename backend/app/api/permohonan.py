from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from typing import Optional
from sqlmodel import Session
from ..db.database import get_db
from ..models.permohonan import PermohonanInformasi, BerkasDokumen
from ..crud.permohonan import create_permohonan_informasi, create_berkas_dokumen
import shutil
from pathlib import Path

router = APIRouter()

UPLOAD_DIRECTORY = "/home/faishal/chatbot-whatsapp-ppid/uploads"
Path(UPLOAD_DIRECTORY).mkdir(parents=True, exist_ok=True)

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

    # Save KTP
    if not ktp.filename:
        raise HTTPException(status_code=400, detail="KTP filename cannot be empty.")
    ktp_path = Path(UPLOAD_DIRECTORY) / ktp.filename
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
        tor_path = Path(UPLOAD_DIRECTORY) / tor.filename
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
