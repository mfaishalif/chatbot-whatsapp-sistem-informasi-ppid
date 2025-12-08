"""
File: backend/app/models/message.py
Deskripsi: Model Pydantic untuk pesan dan payload webhook.
"""
from pydantic import BaseModel
from typing import List, Optional

class Message(BaseModel):
    """Model dasar untuk pesan teks."""
    from_number: str
    text: str

class WebhookPayload(BaseModel):
    """Model untuk payload webhook WhatsApp."""
    object: str
    entry: List[dict]
