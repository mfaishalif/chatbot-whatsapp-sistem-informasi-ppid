```mermaid
usecaseDiagram
    actor "Admin PPID" as Admin
    actor "Pemohon Informasi" as User

    package "Sistem Chatbot & Web PPID" {
        
        %% Kelola Autentikasi
        usecase "Login" as UC1

        %% Lihat Dashboard
        usecase "Lihat Beranda (Dashboard)" as UC2

        %% Kelola Permohonan
        usecase "Kelola Antrian Permohonan" as UC3
        usecase "Lihat Detail Antrian" as UC3a
        usecase "Lihat Riwayat Permohonan" as UC3b
        usecase "Lihat Detail Riwayat" as UC3c

        %% Kelola Informasi
        usecase "Kelola Daftar Informasi" as UC4
        usecase "Tambah Informasi Baru" as UC4a
        usecase "Edit Detail Informasi" as UC4b

        %% Kelola Scraping
        usecase "Kelola Scraping" as UC5
        usecase "Ubah Pengaturan Jadwal" as UC5a
        usecase "Jalankan Scraping Manual" as UC5b

        %% Registrasi Publik
        usecase "Registrasi Permohonan Informasi" as UC6
        usecase "Isi Form Permohonan" as UC6a
        usecase "Upload Dokumen Syarat" as UC6b
    }

    package "Chatbot WhatsApp PPID" {
        usecase "Tanya Informasi/Dokumen Publik" as UC7
        usecase "Ajukan Permohonan via WhatsApp" as UC8
        usecase "Konfirmasi Data Diri" as UC8a
    }

    %% Relasi Admin
    Admin --> UC1
    Admin --> UC2
    Admin --> UC3
    Admin --> UC4
    Admin --> UC5

    %% Relasi User
    User --> UC6
    User --> UC7
    User --> UC8

    %% Relasi Include/Extend (Detailing)
    UC3 --> UC3a : <<include>>
    UC3 --> UC3b : <<include>>
    UC3b --> UC3c : <<include>>

    UC4 --> UC4a : <<extend>>
    UC4 --> UC4b : <<extend>>

    UC5 --> UC5a : <<extend>>
    UC5 --> UC5b : <<extend>>

    UC6 --> UC6a : <<include>>
    UC6 --> UC6b : <<include>>
    
    UC8 --> UC8a : <<include>>

    %% Dependency Login
    UC2 ..> UC1 : <<include>>
    UC3 ..> UC1 : <<include>>
    UC4 ..> UC1 : <<include>>
    UC5 ..> UC1 : <<include>>
```
