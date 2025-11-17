from sqlmodel import Session, delete
from app.db.database import engine
from app.models.content_items import ContentItem, ScrapingLog, TextContent, ImageContent, DocumentContent

def reset_data():
    print("Connecting to database...")
    with Session(engine) as session:
        print("Deleting all scraping logs...")
        session.exec(delete(ScrapingLog))
        
        print("Deleting all content items (cascading to child tables)...")
        # Note: SQLModel/SQLAlchemy might not cascade automatically if not configured in DB, 
        # but the models have cascade="all, delete-orphan". 
        # However, simple delete() statement might skip ORM cascade logic if not loading objects.
        # To be safe and efficient, we can delete child tables first or rely on DB FK cascade.
        # Let's try deleting parent and see. If DB has FK cascade, it works. 
        # If not, we might need to delete children first.
        # Given the definitions in content_items.py, the relationship has cascade options, 
        # but that applies to session operations on objects, not necessarily raw DELETE queries 
        # unless the DB schema has ON DELETE CASCADE.
        # Let's explicitly delete children to be sure.
        
        session.exec(delete(TextContent))
        session.exec(delete(ImageContent))
        session.exec(delete(DocumentContent))
        session.exec(delete(ContentItem))
        
        session.commit()
        print("Successfully cleared all scraping data.")

if __name__ == "__main__":
    reset_data()
