#!/usr/bin/env python3
"""
PPID Bojonegoro Chatbot - Interactive CLI
==========================================
Skrip untuk melakukan percakapan dengan chatbot PPID.
Menampilkan: chat history, intent, dan status session registrasi.
Mendukung upload file KTP dan Term of Reference.

Jalankan: python chat_cli.py
"""
import requests
import os
import sys
import uuid
import base64
from pathlib import Path
from datetime import datetime

# Konfigurasi
CHATBOT_URL = os.getenv("CHATBOT_URL", "http://localhost:8001/api/chatbot")

# File size limits
MAX_KTP_SIZE = 2 * 1024 * 1024  # 2MB
MAX_TOR_SIZE = 5 * 1024 * 1024  # 5MB

# Allowed extensions
KTP_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.pdf'}
TOR_EXTENSIONS = {'.pdf', '.doc', '.docx'}


class ChatCLI:
    def __init__(self):
        self.user_id = f"cli_{uuid.uuid4().hex[:8]}"
        self.history = []
        self.session_active = False
        self.last_intent = None
        
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def print_header(self):
        print("\n" + "═" * 60)
        print("  🤖 PPID Bojonegoro Chatbot - Interactive CLI")
        print("═" * 60)
        print(f"  📋 User ID: {self.user_id}")
        print(f"  🔗 Server:  {CHATBOT_URL}")
        print("─" * 60)
        print("  Commands:")
        print("    /reset, /status, /history, /clear, /quit")
        print("    /upload ktp <path>  - Upload foto KTP")
        print("    /upload tor <path>  - Upload dokumen TOR")
        print("═" * 60 + "\n")
        
    def print_status_bar(self):
        # Status bar
        intent_emoji = {
            "basa_basi": "💬",
            "tanya_info": "❓",
            "registrasi_umum": "📝",
            "cek_status": "🔍",
            "ambigu": "❔"
        }.get(self.last_intent, "⚪")
        
        session_status = "🟢 ACTIVE" if self.session_active else "⚪ Inactive"
        intent_display = f"{intent_emoji} {self.last_intent}" if self.last_intent else "⚪ None"
        
        print("┌" + "─" * 58 + "┐")
        print(f"│ Intent: {intent_display:20} │ Session: {session_status:15} │")
        print("└" + "─" * 58 + "┘")
        
    def print_history(self):
        if not self.history:
            print("\n  📭 Belum ada percakapan\n")
            return
            
        print("\n" + "─" * 60)
        print("  📜 CHAT HISTORY")
        print("─" * 60)
        
        for entry in self.history:
            time_str = entry['time'].strftime("%H:%M:%S")
            
            # User message
            print(f"\n  [{time_str}] 👤 You:")
            user_display = entry['user']
            # Truncate upload commands
            if user_display.startswith("upload:"):
                parts = user_display.split(":", 3)
                if len(parts) >= 3:
                    user_display = f"[Upload {parts[1]}: {parts[2]}]"
            for line in user_display.split('\n'):
                print(f"     {line}")
            
            # Bot response
            print(f"\n  [{time_str}] 🤖 Bot ({entry['intent']}):")
            response_lines = entry['bot'].split('\n')
            for line in response_lines:
                while len(line) > 50:
                    print(f"     {line[:50]}")
                    line = line[50:]
                print(f"     {line}")
                
            if entry['session']:
                print(f"     📝 [Session Active]")
                
        print("\n" + "─" * 60)
        
    def chat(self, message: str) -> dict:
        """Kirim pesan ke chatbot."""
        try:
            response = requests.post(
                f"{CHATBOT_URL}/chat",
                json={"user_id": self.user_id, "message": message},
                timeout=60
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"error": "❌ Tidak bisa terhubung ke server. Pastikan chatbot berjalan."}
        except requests.exceptions.Timeout:
            return {"error": "❌ Request timeout. Server mungkin sibuk."}
        except Exception as e:
            return {"error": f"❌ Error: {str(e)}"}
    
    def upload_file(self, file_type: str, file_path: str) -> dict:
        """Upload file KTP atau TOR."""
        # Validate file type
        if file_type not in ['ktp', 'tor']:
            return {"error": "❌ Tipe file harus 'ktp' atau 'tor'"}
        
        # Expand path
        file_path = os.path.expanduser(file_path)
        path = Path(file_path)
        
        # Check file exists
        if not path.exists():
            return {"error": f"❌ File tidak ditemukan: {file_path}"}
        
        if not path.is_file():
            return {"error": f"❌ Bukan file: {file_path}"}
        
        # Check extension
        ext = path.suffix.lower()
        if file_type == 'ktp':
            allowed = KTP_EXTENSIONS
            max_size = MAX_KTP_SIZE
            max_size_str = "2MB"
        else:
            allowed = TOR_EXTENSIONS
            max_size = MAX_TOR_SIZE
            max_size_str = "5MB"
            
        if ext not in allowed:
            return {"error": f"❌ Format tidak didukung: {ext}\n   Gunakan: {', '.join(allowed)}"}
        
        # Check file size
        file_size = path.stat().st_size
        if file_size > max_size:
            size_mb = file_size / (1024 * 1024)
            return {"error": f"❌ File terlalu besar: {size_mb:.1f}MB (max {max_size_str})"}
        
        # Read and encode file
        try:
            with open(path, 'rb') as f:
                file_data = f.read()
            base64_data = base64.b64encode(file_data).decode('utf-8')
        except Exception as e:
            return {"error": f"❌ Gagal membaca file: {e}"}
        
        # Create upload command
        filename = path.name
        upload_cmd = f"upload:{file_type}:{filename}:{base64_data}"
        
        print(f"\n  📤 Uploading {file_type.upper()}: {filename} ({file_size/1024:.1f}KB)...")
        
        # Send to chatbot
        return self.chat(upload_cmd)
            
    def reset_session(self):
        """Reset session."""
        try:
            requests.post(f"{CHATBOT_URL}/reset/{self.user_id}", timeout=10)
            self.history = []
            self.session_active = False
            self.last_intent = None
            print("\n  ✅ Session direset!\n")
        except:
            print("\n  ❌ Gagal reset session\n")
            
    def get_session_status(self):
        """Get session status detail."""
        try:
            response = requests.get(f"{CHATBOT_URL}/session/{self.user_id}", timeout=10)
            data = response.json()
            
            print("\n" + "─" * 60)
            print("  📊 SESSION STATUS")
            print("─" * 60)
            
            if data.get("registration_data"):
                reg = data["registration_data"]
                print(f"  📝 Registration Active: Yes")
                print(f"  📍 Current Step: {reg.get('step', 'N/A')}")
                print(f"  ✏️  Is Editing: {reg.get('is_editing', False)}")
                print("\n  📋 Data Collected:")
                for key in ['nama', 'nik', 'alamat', 'pekerjaan', 'email', 'no_hp', 
                           'rincian_informasi', 'tujuan_penggunaan', 'cara_memperoleh',
                           'cara_mendapat', 'ktp_file', 'tor_file']:
                    value = reg.get(key)
                    if value and value != "skip":
                        # Mask sensitive data
                        if key == 'nik' and len(str(value)) > 6:
                            value = str(value)[:4] + "****" + str(value)[-4:]
                        elif key in ['ktp_file', 'tor_file']:
                            value = "✓ Uploaded" if value else "✗ Not uploaded"
                        print(f"     • {key}: {value}")
            else:
                print("  📝 Registration Active: No")
                print("  📍 No active session data")
                
            print("─" * 60 + "\n")
        except Exception as e:
            print(f"\n  ❌ Error: {e}\n")
    
    def show_upload_help(self):
        """Show upload help."""
        print("\n" + "─" * 60)
        print("  📤 FILE UPLOAD HELP")
        print("─" * 60)
        print("\n  Format:")
        print("    /upload ktp <path>  - Upload foto KTP")
        print("    /upload tor <path>  - Upload dokumen TOR")
        print("\n  Contoh:")
        print("    /upload ktp ~/Documents/ktp.jpg")
        print("    /upload ktp /home/user/foto_ktp.png")
        print("    /upload tor ./proposal.pdf")
        print("\n  KTP: .jpg, .jpeg, .png, .pdf (max 2MB)")
        print("  TOR: .pdf, .doc, .docx (max 5MB)")
        print("─" * 60 + "\n")
            
    def run(self):
        """Main loop."""
        self.clear_screen()
        self.print_header()
        
        print("  💬 Ketik pesan untuk memulai percakapan...")
        print("  📖 Contoh: 'Halo', 'Apa itu PPID?', 'Saya mau daftar'\n")
        
        while True:
            try:
                self.print_status_bar()
                
                # Input
                user_input = input("\n  👤 You: ").strip()
                
                if not user_input:
                    continue
                    
                # Handle commands
                if user_input.startswith("/"):
                    parts = user_input.split(maxsplit=2)
                    cmd = parts[0].lower()
                    
                    if cmd == "/reset":
                        self.reset_session()
                    elif cmd == "/status":
                        self.get_session_status()
                    elif cmd == "/history":
                        self.print_history()
                    elif cmd == "/clear":
                        self.clear_screen()
                        self.print_header()
                    elif cmd in ["/quit", "/exit", "/q"]:
                        print("\n  👋 Sampai jumpa!\n")
                        break
                    elif cmd == "/upload":
                        if len(parts) < 3:
                            self.show_upload_help()
                            continue
                        
                        file_type = parts[1].lower()
                        file_path = parts[2]
                        
                        result = self.upload_file(file_type, file_path)
                        
                        if "error" in result:
                            print(f"\n  {result['error']}\n")
                            continue
                        
                        # Process result same as normal chat
                        response = result.get("response", "...")
                        self.last_intent = result.get("intent", "unknown")
                        self.session_active = result.get("session_active", False)
                        
                        # Add to history
                        self.history.append({
                            "time": datetime.now(),
                            "user": f"[Upload {file_type}: {Path(file_path).name}]",
                            "bot": response,
                            "intent": self.last_intent,
                            "session": self.session_active
                        })
                        
                        # Print response
                        print(f"\n  🤖 Bot ({self.last_intent}):")
                        for line in response.split('\n'):
                            print(f"     {line}")
                            
                        if self.session_active:
                            print(f"\n  📝 [Registration Session Active]")
                    else:
                        print(f"\n  ❓ Command tidak dikenal: {cmd}")
                        print("  📖 Commands: /reset, /status, /history, /clear, /quit")
                        print("              /upload ktp <path>, /upload tor <path>\n")
                    continue
                
                # Send message
                result = self.chat(user_input)
                
                if "error" in result:
                    print(f"\n  {result['error']}\n")
                    continue
                    
                # Update state
                response = result.get("response", "...")
                self.last_intent = result.get("intent", "unknown")
                self.session_active = result.get("session_active", False)
                
                # Add to history
                self.history.append({
                    "time": datetime.now(),
                    "user": user_input,
                    "bot": response,
                    "intent": self.last_intent,
                    "session": self.session_active
                })
                
                # Print response
                print(f"\n  🤖 Bot ({self.last_intent}):")
                for line in response.split('\n'):
                    print(f"     {line}")
                    
                if self.session_active:
                    print(f"\n  📝 [Registration Session Active]")
                    
            except KeyboardInterrupt:
                print("\n\n  👋 Sampai jumpa!\n")
                break
            except Exception as e:
                print(f"\n  ❌ Error: {e}\n")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--help":
        print("""
PPID Bojonegoro Chatbot CLI
===========================

Usage:
  python chat_cli.py              # Start interactive chat
  python chat_cli.py --help       # Show this help

Commands (dalam chat):
  /reset              - Reset session
  /status             - Lihat status session
  /history            - Lihat history chat
  /clear              - Clear screen
  /quit               - Keluar

  /upload ktp <path>  - Upload foto KTP
  /upload tor <path>  - Upload dokumen TOR

File Requirements:
  KTP: .jpg, .jpeg, .png, .pdf (max 2MB)
  TOR: .pdf, .doc, .docx (max 5MB)

Environment:
  CHATBOT_URL - URL chatbot (default: http://localhost:8001/api/chatbot)

Examples:
  /upload ktp ~/Documents/ktp.jpg
  /upload tor ./proposal.pdf
        """)
        return
        
    cli = ChatCLI()
    cli.run()


if __name__ == "__main__":
    main()
