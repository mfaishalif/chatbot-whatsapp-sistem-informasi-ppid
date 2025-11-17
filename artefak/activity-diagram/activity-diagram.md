```mermaid
flowchart TD
    %% SIAPA YANG MELAKUKAN APA
    subgraph Admin_Section [Aktor: Admin PPID]
        StartAdmin([Mulai]) --> LoginPage[Buka Halaman Login]
        LoginPage --> InputCreds[Input Username & Password]
        InputCreds --> ClickLogin[Klik 'Masuk']
        
        ClickLogin --> CheckCreds{Valid?}
        CheckCreds -- Tidak --> ErrorLogin[Tampilkan Error] --> InputCreds
        CheckCreds -- Ya --> Dashboard[Redirect ke Dashboard]

        Dashboard --> MenuChoice{Pilih Menu}
        
        %% ALUR 1: MANAJEMEN PERMOHONAN
        MenuChoice -- "Antrian Permohonan" --> ViewQueue[Lihat Daftar Antrian]
        ViewQueue --> SelectReq[Pilih Permohonan]
        SelectReq --> ViewDetail[Lihat Detail Permohonan]
        ViewDetail --> VerifyData[Verifikasi Data Pemohon]
        
        %% ALUR 2: MANAJEMEN INFORMASI
        MenuChoice -- "Daftar Informasi" --> ViewInfo[Lihat Tabel Informasi]
        ViewInfo --> ActionInfo{Aksi?}
        ActionInfo -- "Tambah" --> FormAdd[Isi Form Tambah]
        FormAdd --> SaveAdd[Klik Simpan]
        ActionInfo -- "Edit" --> SelectEdit[Pilih Item & Klik Edit]
        SelectEdit --> FormEdit[Ubah Data di Form]
        FormEdit --> SaveEdit[Klik Simpan Perubahan]
        
        %% ALUR 3: SCRAPING
        MenuChoice -- "Kelola Scraping" --> ViewScrape[Lihat Status Scraper]
        ViewScrape --> ActionScrape{Aksi?}
        ActionScrape -- "Ubah Jadwal" --> ChangeSched[Pilih Interval Baru]
        ChangeSched --> SaveSched[Simpan Jadwal]
        ActionScrape -- "Run Manual" --> SelectTarget[Pilih Target]
        SelectTarget --> TriggerRun[Klik Jalankan]
    end

    subgraph User_Section [Aktor: Pemohon Informasi]
        StartUser([Mulai]) --> OpenForm[Buka Form Permohonan]
        OpenForm --> FillData[Isi Data Diri & Rincian]
        FillData --> UploadDocs[Upload KTP]
        UploadDocs --> SubmitForm[Klik Kirim]
        SubmitForm --> ValidateForm{Lengkap?}
        ValidateForm -- Tidak --> ShowErr[Tampilkan Validasi] --> FillData
        ValidateForm -- Ya --> SuccessMsg[Tampilkan Sukses & No. Tiket]
        SuccessMsg --> EndUser([Selesai])
    end

    %% HUBUNGAN ANTAR ALUR (OPSIONAL)
    SuccessMsg -.-> |Data Masuk| ViewQueue
```
