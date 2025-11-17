
import sys
import os
from dotenv import load_dotenv

# Load env prod
load_dotenv('.env.prod')

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend')))

from sqlmodel import select, Session, delete
from app.db.database import engine
from app.models.content_items import ContentItem, TextContent
from app.models.scraping import ScrapingTarget

def clean_visimisi():
    with Session(engine) as session:
        # 1. Find Text Content
        print("Searching for 'Visi Misi' content...")
        statement = select(TextContent).where(TextContent.title.ilike("%visi%misi%"))
        text_contents = session.exec(statement).all()
        
        if not text_contents:
            print("No 'Visi Misi' content found.")
        
        for text in text_contents:
            print(f"Found Content: {text.title} (ID: {text.id})")
            
            # Get Parent ContentItem
            if text.content_item_id:
                content_item = session.get(ContentItem, text.content_item_id)
                if content_item:
                    print(f"  Parent Item: {content_item.source_url} (ID: {content_item.id})")
                    
                    # 2. Check and Delete ScrapingTarget
                    if content_item.source_url:
                        target_stmt = select(ScrapingTarget).where(ScrapingTarget.url == content_item.source_url)
                        target = session.exec(target_stmt).first()
                        if target:
                            print(f"  Deleting SchemaTarget: {target.url}")
                            session.delete(target)
                    
                    # 3. Delete ContentItem (Cascades to TextContent)
                    print(f"  Deleting ContentItem...")
                    session.delete(content_item)
            else:
                # Orphaned TextContent
                print("  Deleting orphaned TextContent...")
                session.delete(text)
                
        # Commit
        session.commit()
        print("Cleanup complete.")

if __name__ == "__main__":
    clean_visimisi()
