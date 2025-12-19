# 🤖 PPID Bojonegoro WhatsApp Chatbot

Sistem chatbot WhatsApp untuk layanan informasi publik PPID (Pejabat Pengelola Informasi dan Dokumentasi) Kabupaten Bojonegoro.

## 📋 Deskripsi

Sistem ini dirancang untuk mempermudah proses permohonan informasi publik antara **Pemohon** dan **Admin PPID** melalui chatbot WhatsApp yang interaktif. Dengan pendekatan ini, komunikasi menjadi lebih cepat, terstruktur, dan terdokumentasi dengan baik.

---

## 🏗️ Arsitektur Sistem

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   WhatsApp      │────▶│  WhatsApp       │────▶│   PostgreSQL    │
│   (User)        │     │  Service        │     │   + pgvector    │
└─────────────────┘     └────────┬────────┘     └─────────────────┘
                                 │
                        ┌────────▼────────┐     ┌─────────────────┐
                        │   Ollama LLM    │     │     Redis       │
                        │   (AI Engine)   │     │   (Session)     │
                        └─────────────────┘     └─────────────────┘

┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Frontend      │────▶│   Backend API   │────▶│   Scraper       │
│   (React/Vite)  │     │   (FastAPI)     │     │   Service       │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

### Komponen Utama:

| Service | Teknologi | Deskripsi |
|---------|-----------|-----------|
| **Frontend** | React + Vite | Dashboard admin untuk kelola permohonan |
| **Backend** | FastAPI (Python) | REST API untuk frontend |
| **WhatsApp Service** | FastAPI + LangGraph | Chatbot AI untuk WhatsApp |
| **Scraper Service** | FastAPI + Playwright | Scraping knowledge base dari website PPID |
| **Database** | PostgreSQL + pgvector | Penyimpanan data dan vector embeddings |
| **Cache** | Redis | Session management chatbot |
| **AI Engine** | Ollama (Llama 3.2) | LLM untuk intent classification dan RAG |

---

## 🚀 Alur Penggunaan

### Untuk Pemohon (User)

1. **Tanya Informasi via Chatbot**
   - Jika informasi tersedia → chatbot langsung menjawab
   - Jika belum tersedia → diarahkan ke form permohonan

2. **Pengisian Form Permohonan**
   - **Manual:** Chatbot memberikan link form untuk diisi sendiri
   - **Dipandu (Interaktif):** Chatbot menanyakan satu-per-satu dan mengisi otomatis

3. **Menerima Hasil Permohonan**
   - Disetujui → dokumen/informasi dikirim via chatbot
   - Ditolak → alasan penolakan disampaikan via chatbot

### Untuk Admin PPID

1. Akses **Dashboard Admin** untuk melihat daftar permohonan
2. Proses permohonan (Approve/Reject)
3. Kelola Knowledge Base melalui fitur scraping

---

## 💻 Setup Development (Local)

### Prasyarat

| Software | Minimum Version | Cek Instalasi |
|----------|-----------------|---------------|
| Docker | 24.0+ | `docker --version` |
| Docker Compose | 2.20+ | `docker compose version` |
| Python | 3.12+ | `python --version` |
| Node.js | 18+ | `node --version` |
| Git | 2.0+ | `git --version` |

### Instalasi Docker

<details>
<summary><b>🐧 Linux (Ubuntu/Debian)</b></summary>

```bash
# Update package index
sudo apt update

# Install dependencies
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common

# Add Docker GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add user to docker group (logout/login required)
sudo usermod -aG docker $USER

# Verify installation
docker --version
docker compose version
```
</details>

<details>
<summary><b>🍎 macOS</b></summary>

```bash
# Install Docker Desktop via Homebrew
brew install --cask docker

# Atau download dari: https://www.docker.com/products/docker-desktop

# Buka Docker Desktop dan tunggu sampai running
# Verify installation
docker --version
docker compose version
```
</details>

<details>
<summary><b>🪟 Windows</b></summary>

1. **Install WSL2 (jika belum):**
   ```powershell
   wsl --install
   ```

2. **Download Docker Desktop:**
   - Kunjungi: https://www.docker.com/products/docker-desktop
   - Download dan install Docker Desktop for Windows

3. **Konfigurasi Docker Desktop:**
   - Buka Docker Desktop → Settings → General
   - Pastikan "Use WSL 2 based engine" dicentang
   - Settings → Resources → WSL Integration → Enable untuk distro WSL kamu

4. **Verify di WSL/PowerShell:**
   ```bash
   docker --version
   docker compose version
   ```
</details>

---

### Step 1: Clone Repository

```bash
git clone https://github.com/your-org/chatbot-whatsapp-ppid.git
cd chatbot-whatsapp-ppid
```

### Step 2: Jalankan Infrastructure (Docker)

```bash
# Jalankan PostgreSQL, Redis, dan Ollama
docker compose -f docker-compose.dev.yml up -d

# Pastikan containers running
docker ps
```

### Step 3: Setup Backend

<details>
<summary><b>🐧 Linux / 🍎 macOS</b></summary>

```bash
# Masuk ke folder backend
cd backend

# Buat virtual environment
python3 -m venv .venv

# Aktifkan virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.local.example .env.local

# Jalankan migrasi database
docker exec chatbot-whatsapp-ppid-db-1 psql -U postgres -d chatbot_db -c "CREATE EXTENSION IF NOT EXISTS vector;"
python -m alembic upgrade head

# Jalankan server
uvicorn app.main:app --reload --port 8000
```
</details>

<details>
<summary><b>🪟 Windows (PowerShell/CMD)</b></summary>

```powershell
# Masuk ke folder backend
cd backend

# Buat virtual environment
python -m venv .venv

# Aktifkan virtual environment
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.local.example .env.local

# Jalankan migrasi database
docker exec chatbot-whatsapp-ppid-db-1 psql -U postgres -d chatbot_db -c "CREATE EXTENSION IF NOT EXISTS vector;"
python -m alembic upgrade head

# Jalankan server
uvicorn app.main:app --reload --port 8000
```
</details>

Backend berjalan di: `http://localhost:8000`
API Docs: `http://localhost:8000/docs`

### Step 4: Setup Frontend

```bash
# Masuk ke folder frontend
cd frontend/my-app

# Install dependencies
npm install

# Jalankan development server
npm run dev
```

Frontend berjalan di: `http://localhost:5173`

---

## 🏭 Setup Production

### Prasyarat
- Server dengan Docker & Docker Compose
- Domain dengan SSL certificate
- WhatsApp Business API credentials

### Step 1: Konfigurasi Environment

```bash
# Copy example file
cp .env.prod.example .env.prod

# Edit dengan nilai production
nano .env.prod
```

Isi variabel berikut:
```bash
# Database
POSTGRES_USER=ppid_admin
POSTGRES_PASSWORD=your_secure_password
POSTGRES_DB=ppid_db

# WhatsApp API (dari Meta Developer Console)
WHATSAPP_ACCESS_TOKEN=your_access_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_id
WHATSAPP_VERIFY_TOKEN=your_verify_token

# Security
SECRET_KEY=$(openssl rand -hex 32)
ALLOW_ORIGINS=["https://yourdomain.com"]
```

### Step 2: Jalankan dengan Docker Compose

```bash
# Build dan jalankan semua services
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build

# Cek status
docker compose -f docker-compose.prod.yml ps

# Lihat logs
docker compose -f docker-compose.prod.yml logs -f
```

### Step 3: Konfigurasi Nginx (Reverse Proxy)

Contoh konfigurasi untuk domain dengan SSL:

```nginx
server {
    listen 443 ssl;
    server_name yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /webhook {
        proxy_pass http://localhost:8001;
        proxy_set_header Host $host;
    }
}
```

### Step 4: Setup WhatsApp Webhook

1. Buka [Meta for Developers](https://developers.facebook.com)
2. Buat/pilih WhatsApp Business App
3. Setup Webhook:
   - Callback URL: `https://yourdomain.com/webhook`
   - Verify Token: sama dengan `WHATSAPP_VERIFY_TOKEN`
4. Subscribe ke events: `messages`

---

## 🧪 Testing

### Jalankan Test Suite

```bash
cd backend
source .venv/bin/activate

# Test RAG Accuracy
python tests/test_rag_accuracy.py

# Test Registration Flow
python tests/test_registration_flow.py

# Test File Upload
python tests/test_file_upload.py
```

### Interactive Chat CLI

```bash
# Dari root project
python chat_cli.py
```

Commands dalam CLI:
- `/reset` - Reset session
- `/status` - Lihat status registrasi
- `/upload ktp <path>` - Upload KTP
- `/upload tor <path>` - Upload TOR
- `/quit` - Keluar

---

## 📁 Struktur Folder

```
chatbot-whatsapp-ppid/
├── backend/              # REST API (FastAPI)
│   ├── app/
│   ├── alembic/          # Database migrations
│   └── tests/
├── frontend/             # Dashboard Admin (React)
│   └── my-app/
├── whatsapp_service/     # Chatbot Service (LangGraph)
│   └── app/
│       ├── chatbot/
│       │   ├── nodes/    # Intent, RAG, Registration
│       │   └── utils/    # Redis, File handler
│       └── api/
├── scraper_service/      # Knowledge Base Scraper
├── nginx/                # Nginx config
├── docker-compose.dev.yml
├── docker-compose.prod.yml
└── chat_cli.py           # Interactive CLI
```

---

## 🔧 Troubleshooting

### Error: "relation does not exist"
```bash
# Enable pgvector extension
docker exec chatbot-whatsapp-ppid-db-1 psql -U postgres -d chatbot_db -c "CREATE EXTENSION IF NOT EXISTS vector;"

# Run migrations
cd backend && python -m alembic upgrade head
```

### Error: "Cannot connect to Ollama"
```bash
# Pastikan Ollama container running
docker ps | grep ollama

# Cek logs
docker logs chatbot-whatsapp-ppid-ollama-1
```

### Error: "ECONNREFUSED" di Frontend
Ini normal di development mode karena tidak semua service berjalan. Dashboard akan menampilkan status "Offline" untuk service yang tidak aktif.

---

## 📞 Kontak

- **Email:** ppid@bojonegorokab.go.id
- **Website:** https://ppid.bojonegorokab.go.id

---

## 📄 Lisensi

© 2024 PPID Kabupaten Bojonegoro. All rights reserved.
