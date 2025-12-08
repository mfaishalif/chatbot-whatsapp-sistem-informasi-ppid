import os
import redis
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def clear_sessions():
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    try:
        client = redis.from_url(redis_url)
        client.ping()
        logger.info(f"Connected to Redis at {redis_url}")
        
        # Find all session keys
        keys = client.keys("session:*")
        if not keys:
            logger.info("No active sessions found.")
            return

        # Delete keys
        client.delete(*keys)
        logger.info(f"Successfully deleted {len(keys)} sessions.")
        
    except redis.ConnectionError as e:
        logger.error(f"Failed to connect to Redis: {e}")
    except Exception as e:
        logger.error(f"An error occurred: {e}")

if __name__ == "__main__":
    clear_sessions()
