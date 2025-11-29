from app.rag.rag_pipeline import RAGPipeline
from app.db.database import get_db
from sqlmodel import Session

class ChatbotService:
    def process_message(self, message: str) -> str:
        # Create a new session for each request
        # In a real app, we should handle session lifecycle better (e.g. dependency injection)
        # For now, we'll create a generator and get the session
        session_gen = get_db()
        session = next(session_gen)
        
        try:
            pipeline = RAGPipeline(session)
            result = pipeline.run(message)
            return result["answer"]
        finally:
            session.close()

cbot_service = ChatbotService()
