from app.db.database import get_db
from app.rag.scraper_service import jalankan_scrape_statis
from app.models.content_items import ContentItem, TextContent
from sqlmodel import select

def test_scraper_db():
    url = "https://ppid.bojonegorokab.go.id/profil-ppid/"
    print(f"Testing scraper DB save for: {url}")
    
    session_gen = get_db()
    session = next(session_gen)
    
    try:
        # Run scraper
        jalankan_scrape_statis(url, session)
        
        # Verify ContentItem
        print("Verifying ContentItem...")
        statement = select(ContentItem).where(ContentItem.source_url == url)
        content_item = session.exec(statement).first()
        
        if content_item:
            print(f"[SUCCESS] ContentItem found: ID={content_item.id}")
            
            # Verify TextContent
            print("Verifying TextContent...")
            if content_item.text_content:
                print(f"[SUCCESS] TextContent found: ID={content_item.text_content.id}")
                print(f"Title: {content_item.text_content.title}")
                
                # Verify Embedding (should be generated automatically by update_embedding called in create_text_content)
                # Wait, create_text_content calls update_embedding?
                # Yes, I modified create_text_content in previous session to call update_embedding.
                # Let's check if embedding is present.
                if content_item.text_content.embedding is not None:
                     print("[SUCCESS] Embedding generated!")
                else:
                     print("[WARNING] Embedding is None (might need time or failed).")
            else:
                print("[FAILED] TextContent not found linked to ContentItem")
        else:
            print("[FAILED] ContentItem not found")
            
    finally:
        session.close()

if __name__ == "__main__":
    test_scraper_db()
