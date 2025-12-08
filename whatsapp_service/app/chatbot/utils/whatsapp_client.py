"""
File: backend/app/chatbot/utils/whatsapp_client.py
Deskripsi: Klien untuk WhatsApp Business Cloud API.
"""
import os
import requests
from typing import Optional, Dict, Any
from pathlib import Path
import base64

class WhatsAppClient:
    """Klien untuk WhatsApp Business Cloud API."""
    
    def __init__(self):
        self.access_token = os.getenv("WHATSAPP_ACCESS_TOKEN")
        self.phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
        self.api_version = os.getenv("WHATSAPP_API_VERSION", "v21.0")
        self.base_url = f"https://graph.facebook.com/{self.api_version}"
        
        if not self.access_token:
            print("PERINGATAN: WHATSAPP_ACCESS_TOKEN tidak diatur")
        if not self.phone_number_id:
            print("PERINGATAN: WHATSAPP_PHONE_NUMBER_ID tidak diatur")
    
    def _get_headers(self) -> Dict[str, str]:
        """Mendapatkan header permintaan API."""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    def send_message(self, to: str, message_payload: Dict[str, Any]) -> bool:
        """
        Mengirim pesan melalui WhatsApp API.
        
        Args:
            to: Nomor telepon penerima
            message_payload: Payload pesan (dari whatsapp_parser.create_*_message)
        
        Returns:
            Status keberhasilan
        """
        if not self.access_token or not self.phone_number_id:
            print("Kredensial WhatsApp tidak dikonfigurasi")
            return False
        
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        
        try:
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=message_payload,
                timeout=10
            )
            response.raise_for_status()
            print(f"Pesan berhasil dikirim ke {to}")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"Error mengirim pesan WhatsApp: {e}")
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}")
            return False
    
    def download_media(self, media_id: str, save_path: Path) -> Optional[str]:
        """
        Mengunduh media dari server WhatsApp.
        
        Args:
            media_id: ID media WhatsApp
            save_path: Path lokal untuk menyimpan file
        
        Returns:
            Path file lokal atau None jika error
        """
        if not self.access_token:
            print("Token akses WhatsApp tidak dikonfigurasi")
            return None
        
        try:
            # Langkah 1: Dapatkan URL media
            url = f"{self.base_url}/{media_id}"
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            media_url = response.json().get("url")
            
            if not media_url:
                print("Tidak ada URL media dalam respons")
                return None
            
            # Langkah 2: Unduh media
            media_response = requests.get(
                media_url,
                headers=self._get_headers(),
                timeout=30
            )
            media_response.raise_for_status()
            
            # Langkah 3: Simpan ke file
            save_path.parent.mkdir(parents=True, exist_ok=True)
            with open(save_path, 'wb') as f:
                f.write(media_response.content)
            
            print(f"Media diunduh ke {save_path}")
            return str(save_path)
            
        except requests.exceptions.RequestException as e:
            print(f"Error mengunduh media: {e}")
            return None
    
    def mark_message_read(self, message_id: str) -> bool:
        """
        Menandai pesan sebagai sudah dibaca.
        
        Args:
            message_id: ID pesan WhatsApp
        
        Returns:
            Status keberhasilan
        """
        if not self.access_token or not self.phone_number_id:
            return False
        
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        
        payload = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id
        }
        
        try:
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"Error menandai pesan sebagai dibaca: {e}")
            return False
    
    def get_business_profile(self) -> Optional[Dict[str, Any]]:
        """Mendapatkan informasi profil bisnis WhatsApp."""
        if not self.access_token or not self.phone_number_id:
            return None
        
        url = f"{self.base_url}/{self.phone_number_id}/whatsapp_business_profile"
        
        try:
            response = requests.get(
                url,
                headers=self._get_headers(),
                params={"fields": "about,address,description,email,profile_picture_url,websites"},
                timeout=10
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Error mendapatkan profil bisnis: {e}")
            return None
