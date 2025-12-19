# PPID WhatsApp Chatbot

## Description

This system is designed to streamline the process of information requests between **Users (information requesters)** and **Admins (information providers)** through an interactive chatbot. With this approach, communication flows become faster, more structured, and properly documented.

---

## System Usage Flow

### User (Information Requester)

1. **General Inquiry via Chatbot**  
   - If the information is available → the chatbot directly provides the answer.  
   - If the information is not available, or if the user wishes to submit an information request → the chatbot directs the user to the request form.  

2. **Form Submission Options**  
   - **Manual:** The chatbot provides a registration link to the request form for the user to complete independently.  
   - **Guided (Interactive):** The chatbot asks the form questions step-by-step and automatically submits the responses to the system.  

3. **Receiving the Request Outcome**  
   - If approved → the user receives the requested document/information through the chatbot.  
   - If rejected → the user receives the reason for rejection as delivered by the chatbot.  

---

### Admin (Information Provider)

1. **Access the Admin Dashboard** to view the list of incoming information requests.  
2. **Process Requests:**  
   - **Approve:** The admin uploads the requested document/information, which is then forwarded to the chatbot for delivery to the user.  
   - **Reject:** The admin provides a reason for rejection, which the chatbot communicates to the user.  
3. **Manage Information Database:**  
   - Admins can add, update, or remove information available to the chatbot through the web dashboard.  

---

## Core System Components

- **Chatbot** → The main interaction channel between users and the system.  
- **Information Request Form** → Used by users to submit formal information requests.  
- **Admin Dashboard** → A management interface for processing requests and maintaining the information database.  
- **Request Documentation** → Every request and response is logged for auditing and transparency purposes.  

---

## Benefits

- **For Users:** Simplifies the process of requesting information with clear guidance.  
- **For Admins:** Provides an efficient, centralized dashboard for managing requests.  
- **For Organizations:** Ensures transparency, accountability, and efficiency in public information services.  

---

## Technical Setup

### 1. Production Setup (Full Docker)
This mode runs all services (Frontend, Backend, Database, Redis, Ollama, Scraper, WhatsApp) in Docker containers.

**Prerequisites:**
- Docker & Docker Compose
- Environment file `.env.prod`

**Steps:**
1. **Configure Environment:**
   Copy `.env.prod.example` to `.env.prod` and adjust values (secret keys, credentials).
   ```bash
   cp .env.prod.example .env.prod
   ```

2. **Run with Docker Compose:**
   ```bash
   docker compose --env-file .env.prod -f docker-compose.prod.yml up -d --build
   ```

3. **Access:**
   - Frontend: `http://localhost`
   - API Docs: `http://localhost/api/docs`

---

### 2. Development Setup (Hybrid Mode)
This mode runs infrastructure (DB, Redis) in Docker, while Backend and Frontend run locally for hot-reloading.

**Prerequisites:**
- Python 3.12+ & pip
- Node.js 18+ & npm
- Docker & Docker Compose

**Step 1: Start Infrastructure (DB & Redis)**
Start PostgreSQL and Redis containers. Ollama is optional (disabled by default in dev).
```bash
docker compose -f docker-compose.dev.yml up -d
```

**Step 2: Setup Backend**
1. Navigate to backend:
   ```bash
   cd backend
   ```
2. Create virtual environment & install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   # .venv\Scripts\activate   # Windows
   pip install -r requirements.txt
   ```
3. Setup Environment Variables:
   Create `.env.local` (ensure `DATABASE_URL` points to localhost):
   ```bash
   cp .env.local.example .env.local
   ```
4. Run Database Migrations (Fix for "relation does not exist"):
   ```bash
   # Enable pgvector extension (if first time)
   docker exec chatbot-whatsapp-ppid-db-1 psql -U postgres -d chatbot_db -c "CREATE EXTENSION IF NOT EXISTS vector;"
   
   # Run migrations
   python -m alembic upgrade head
   ```
5. Start Backend Server:
   ```bash
   uvicorn app.main:app --reload
   ```

**Step 3: Setup Frontend**
1. Navigate to frontend:
   ```bash
   cd frontend/my-app
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start Dev Server:
   ```bash
   npm run dev
   ```
4. Access: `http://localhost:5173`

**Note on Proxy Errors:**
Since `scraper-service` and `whatsapp-service` are not running in this minimal dev setup, you may see proxy errors in the terminal (`ECONNREFUSED`). The frontend Dashboard has been updated to handle these gracefully (showing "Offline" status) without crashing.
