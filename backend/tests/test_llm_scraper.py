from app.db.database import get_db
from app.rag.llm_scraper_service import run_llm_scraper
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_scraper():
    # Use a specific URL for testing
    # We can use the homepage or a specific article if known
    url = "https://ppid.bojonegorokab.go.id/profil-ppid/" 
    
    print(f"Testing LLM Scraper on {url}...")
    
    # Mocking external dependencies for robust testing in restricted environment
    from unittest.mock import patch, MagicMock
    
    # Mock response for image fetch
    mock_img_response = MagicMock()
    mock_img_response.status_code = 200
    mock_img_response.content = b"fake_image_bytes"
    
    # Mock requests.get to return image response when fetching image
    def side_effect_requests_get(url, **kwargs):
        if "placeholder" in url or "png" in url:
            return mock_img_response
        # For other requests (like fetching the page), we let them fail or return dummy if handled in service
        # But wait, the service uses requests.get for the page too.
        # The service has a fallback for the page content if fetch fails.
        # So we can raise exception for page fetch to trigger fallback.
        raise Exception("Network blocked")

    try:
        with patch('requests.get', side_effect=side_effect_requests_get), \
             patch('app.rag.llm_scraper_service.get_ollama_description', return_value="A description of a placeholder image"):
            
            with next(get_db()) as session:
                print("Database session established.")
                run_llm_scraper(url, session)
                print("run_llm_scraper completed.")
                
                # Verify results
                from app.models.content_items import ContentItem
                from sqlmodel import select
                
                item = session.exec(select(ContentItem).where(ContentItem.source_url == url)).first()
                if item:
                    print(f"\n--- Verification Results for {url} ---")
                    print(f"ContentItem ID: {item.id}")
                    
                    if item.text_content:
                        print(f"TextContent: {item.text_content.title}")
                    else:
                        print("TextContent: None")
                    
                    print(f"Images Found: {len(item.image_contents)}")
                    for img in item.image_contents:
                        print(f"  - Image: {img.image_url} (Desc: {img.ai_description})")
                    
                    print(f"Documents Found: {len(item.document_contents)}")
                else:
                    print("ContentItem not found in database.")

    except Exception as e:
        print(f"Error running scraper: {e}")
        import traceback
        traceback.print_exc()

    print("Test completed.")

if __name__ == "__main__":
    test_scraper()
