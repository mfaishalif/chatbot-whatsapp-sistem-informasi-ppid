import logging
import sys
import os
from unittest.mock import patch, MagicMock
from sqlmodel import Session, SQLModel, create_engine
from app.rag.llm_scraper_service import run_llm_scraper

# Setup logging
logging.basicConfig(level=logging.INFO)

def test_pagination():
    print("Testing LLM Scraper Pagination...")
    
    # Mock Database Session
    mock_session = MagicMock(spec=Session)
    
    # Mock Responses
    def side_effect_fetch_html(url):
        print(f"Mock Fetching: {url}")
        if url == "http://example.com/news/" or url == "http://example.com/news/page/1/":
            return """
            <html>
                <body>
                    <h1>News Page 1</h1>
                    <h2 class="entry-title"><a href="http://example.com/news/article1">Article 1</a></h2>
                    <h2 class="entry-title"><a href="http://example.com/news/article2">Article 2</a></h2>
                    <a class="next" href="http://example.com/news/page/2/">Next Page</a>
                </body>
            </html>
            """
        elif url == "http://example.com/news/page/2/":
            return """
            <html>
                <body>
                    <h1>News Page 2</h1>
                    <h2 class="entry-title"><a href="http://example.com/news/article3">Article 3</a></h2>
                </body>
            </html>
            """
        elif "article" in url:
            return f"""
            <html>
                <title>Title for {url}</title>
                <body>
                    <h1>Title for {url}</h1>
                    <p>Content for {url}</p>
                </body>
            </html>
            """
        return None

    # Mock scrape_with_llm to avoid actual LLM calls (we just want to test the crawling logic)
    # But wait, run_llm_scraper calls scrape_with_llm. 
    # If we mock scrape_with_llm, we verify that it's called for each article.
    
    with patch('app.rag.llm_scraper_service.fetch_html', side_effect=side_effect_fetch_html) as mock_fetch, \
         patch('app.rag.llm_scraper_service.scrape_with_llm') as mock_scrape, \
         patch('app.rag.llm_scraper_service.get_or_create_content_item') as mock_get_create, \
         patch('app.rag.llm_scraper_service.create_text_content') as mock_create_text, \
         patch('app.rag.llm_scraper_service.create_image_content') as mock_create_image, \
         patch('app.rag.llm_scraper_service.create_document_content') as mock_create_doc:
            
            # Setup mock scrape return value
            mock_scrape.return_value = {
                "title": "Mock Title",
                "content": "Mock Content",
                "images": [],
                "documents": []
            }
            
            # Setup mock CRUD return values (optional, but good for robustness)
            mock_get_create.return_value = MagicMock(id=1)
            
            # Run the crawler
            run_llm_scraper("http://example.com/news/", mock_session, recursive=True, max_pages=3)
            
            # Verification
            print("\n--- Verification ---")
            
            # Check if pages were fetched
            expected_pages = [
                "http://example.com/news/",
                "http://example.com/news/page/2/"
            ]
            # Note: The code constructs page 1 as base_url if page_num is 1.
            
            # Check if articles were scraped
            expected_articles = [
                "http://example.com/news/article1",
                "http://example.com/news/article2",
                "http://example.com/news/article3"
            ]
            
            # Verify scrape_with_llm calls
            called_urls = [call.args[0] for call in mock_scrape.call_args_list]
            print(f"Articles Scraped: {called_urls}")
            
            missing = [url for url in expected_articles if url not in called_urls]
            
            if not missing:
                print("SUCCESS: All expected articles were scraped.")
            else:
                print(f"FAILURE: Missing articles: {missing}")

if __name__ == "__main__":
    test_pagination()
