import os
import requests
from typing import Optional, Dict, Any
from pathlib import Path
import base64

class WhatsAppClient:
    """Client for WhatsApp Business Cloud API."""
    
    def __init__(self):
        self.access_token = os.getenv("WHATSAPP_ACCESS_TOKEN")
        self.phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
        self.api_version = os.getenv("WHATSAPP_API_VERSION", "v21.0")
        self.base_url = f"https://graph.facebook.com/{self.api_version}"
        
        if not self.access_token:
            print("WARNING: WHATSAPP_ACCESS_TOKEN not set")
        if not self.phone_number_id:
            print("WARNING: WHATSAPP_PHONE_NUMBER_ID not set")
    
    def _get_headers(self) -> Dict[str, str]:
        """Get API request headers."""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    def send_message(self, to: str, message_payload: Dict[str, Any]) -> bool:
        """
        Send message via WhatsApp API.
        
        Args:
            to: Recipient phone number
            message_payload: Message payload (from whatsapp_parser.create_*_message)
        
        Returns:
            Success status
        """
        if not self.access_token or not self.phone_number_id:
            print("WhatsApp credentials not configured")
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
            print(f"Message sent successfully to {to}")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"Error sending WhatsApp message: {e}")
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}")
            return False
    
    def download_media(self, media_id: str, save_path: Path) -> Optional[str]:
        """
        Download media from WhatsApp servers.
        
        Args:
            media_id: WhatsApp media ID
            save_path: Local path to save the file
        
        Returns:
            Local file path or None on error
        """
        if not self.access_token:
            print("WhatsApp access token not configured")
            return None
        
        try:
            # Step 1: Get media URL
            url = f"{self.base_url}/{media_id}"
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            media_url = response.json().get("url")
            
            if not media_url:
                print("No media URL in response")
                return None
            
            # Step 2: Download media
            media_response = requests.get(
                media_url,
                headers=self._get_headers(),
                timeout=30
            )
            media_response.raise_for_status()
            
            # Step 3: Save to file
            save_path.parent.mkdir(parents=True, exist_ok=True)
            with open(save_path, 'wb') as f:
                f.write(media_response.content)
            
            print(f"Media downloaded to {save_path}")
            return str(save_path)
            
        except requests.exceptions.RequestException as e:
            print(f"Error downloading media: {e}")
            return None
    
    def mark_message_read(self, message_id: str) -> bool:
        """
        Mark message as read.
        
        Args:
            message_id: WhatsApp message ID
        
        Returns:
            Success status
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
            print(f"Error marking message as read: {e}")
            return False
    
    def get_business_profile(self) -> Optional[Dict[str, Any]]:
        """Get WhatsApp business profile information."""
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
            print(f"Error getting business profile: {e}")
            return None
