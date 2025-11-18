"""
File: backend/app/chatbot/utils/redis_client.py
Deskripsi: Klien Redis untuk manajemen sesi dan rate limiting.
"""
import os
import redis
import pickle
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class RedisClient:
    def __init__(self):
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        try:
            self.client = redis.from_url(redis_url)
            self.client.ping()
            logger.info(f"Terhubung ke Redis di {redis_url}")
        except redis.ConnectionError as e:
            logger.error(f"Gagal terhubung ke Redis: {e}")
            self.client = None

    def save_session(self, session_id: str, session_data: Dict[str, Any], ttl: int = 86400) -> bool:
        """
        Menyimpan data sesi ke Redis.
        Args:
            session_id: Pengenal sesi unik (misal: nomor HP)
            session_data: Dictionary berisi state sesi
            ttl: Time to live dalam detik (default 24 jam)
        """
        if not self.client:
            return False
            
        try:
            # Serialisasi objek kompleks (seperti pesan LangChain)
            serialized_data = pickle.dumps(session_data)
            self.client.setex(f"session:{session_id}", ttl, serialized_data)
            return True
        except Exception as e:
            logger.error(f"Error menyimpan sesi {session_id}: {e}")
            return False

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Mengambil data sesi dari Redis.
        """
        if not self.client:
            return None
            
        try:
            data = self.client.get(f"session:{session_id}")
            if data:
                return pickle.loads(data)
            return None
        except Exception as e:
            logger.error(f"Error mengambil sesi {session_id}: {e}")
            return None

    def delete_session(self, session_id: str) -> bool:
        """
        Menghapus data sesi dari Redis.
        """
        if not self.client:
            return False
            
        try:
            self.client.delete(f"session:{session_id}")
            return True
        except Exception as e:
            logger.error(f"Error menghapus sesi {session_id}: {e}")
            return False

    def check_rate_limit(self, key: str, limit: int = 10, window: int = 60) -> bool:
        """
        Memeriksa apakah kunci telah melebihi batas laju (rate limit).
        Args:
            key: Pengenal unik (misal: nomor HP)
            limit: Maksimal permintaan yang diizinkan dalam jendela waktu
            window: Jendela waktu dalam detik
        Returns:
            True jika diizinkan, False jika batas terlampaui.
        """
        if not self.client:
            return True # Fail open jika Redis mati
            
        rate_key = f"rate_limit:{key}"
        try:
            # Increment counter
            current = self.client.incr(rate_key)
            
            # Jika ini permintaan pertama, set kedaluwarsa
            if current == 1:
                self.client.expire(rate_key, window)
                
            if current > limit:
                return False
            return True
        except Exception as e:
            logger.error(f"Error memeriksa rate limit untuk {key}: {e}")
            return True # Fail open
