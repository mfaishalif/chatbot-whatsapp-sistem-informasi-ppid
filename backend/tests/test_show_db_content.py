from app.db.database import get_db
from app.models.content_items import ContentItem, TextContent, DocumentContent
from sqlmodel import select

def show_db_content():
    print("Checking Database Content...")
    
    session_gen = get_db()
    session = next(session_gen)
    
    try:
        # Get latest content items
        statement = select(ContentItem).order_by(ContentItem.updated_at.desc()).limit(5)
        results = session.exec(statement).all()
        
        print(f"\nFound {len(results)} recent items:")
        for item in results:
            print(f"\n[ID: {item.id}] Source: {item.source_url}")
            print(f"Category: {item.category}")
            
            types = []
            if item.text_content:
                types.append(f"Text (Title: {item.text_content.title})")
            if item.document_contents:
                types.append(f"Document (Count: {len(item.document_contents)})")
            if item.image_contents:
                types.append(f"Image (Count: {len(item.image_contents)})")
            
            print(f"Types: {', '.join(types)}")
                
    except Exception as e:
        print(f"Error: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    show_db_content()
