import logging
import sys
import json
from unittest.mock import patch, MagicMock
from sqlmodel import Session
from app.rag.llm_scraper_service import run_llm_scraper, scrape_with_llm, process_scraped_data

# Setup logging
logging.basicConfig(level=logging.INFO)

def test_schema_extraction():
    print("Testing LLM Scraper Schema Extraction...")
    
    # Mock Database Session
    mock_session = MagicMock(spec=Session)
    
    # Mock HTML Content
    mock_html = """
    <html>
        <body>
            <h1>Financial Report 2024</h1>
            <p>The fiscal year is 2024. The total budget allocated is 1 Billion IDR.</p>
        </body>
    </html>
    """
    
    # Mock Ollama Response
    mock_ollama_response = {
        'message': {
            'content': json.dumps({
                "fiscal_year": 2024,
                "budget": "1 Billion IDR"
            })
        }
    }
    
    # Schema to extract
    schema = {
        "fiscal_year": "int",
        "budget": "str"
    }
    
    with patch('app.rag.llm_scraper_service.fetch_html', return_value=mock_html), \
         patch('ollama.chat', return_value=mock_ollama_response) as mock_chat, \
         patch('app.rag.llm_scraper_service.get_or_create_content_item') as mock_get_create, \
         patch('app.rag.llm_scraper_service.create_text_content') as mock_create_text:
            
            # 1. Test scrape_with_llm directly
            print("\n--- Testing scrape_with_llm ---")
            result = scrape_with_llm("http://example.com/report", schema=schema)
            
            if result and "structured_data" in result:
                print("SUCCESS: Structured data found in result.")
                print(f"Data: {result['structured_data']}")
                
                # Verify Ollama was called with schema
                call_args = mock_chat.call_args
                if call_args:
                    prompt_sent = call_args[1]['messages'][0]['content']
                    if "fiscal_year" in prompt_sent:
                        print("SUCCESS: Schema was included in the prompt.")
                    else:
                        print("FAILURE: Schema missing from prompt.")
            else:
                print("FAILURE: Structured data NOT found in result.")
                
            # 2. Test process_scraped_data formatting
            print("\n--- Testing process_scraped_data formatting ---")
            mock_get_create.return_value = MagicMock(id=1)
            
            process_scraped_data(mock_session, "http://example.com/report", result)
            
            # Check content passed to create_text_content
            call_args = mock_create_text.call_args
            if call_args:
                content_passed = call_args[1]['content']
                print(f"Content passed to DB:\n{content_passed}")
                
                if "--- DATA TERSTRUKTUR ---" in content_passed and "fiscal_year: 2024" in content_passed:
                    print("SUCCESS: Structured data formatted correctly in content.")
                else:
                    print("FAILURE: Structured data formatting incorrect.")
            else:
                print("FAILURE: create_text_content not called.")

if __name__ == "__main__":
    test_schema_extraction()
