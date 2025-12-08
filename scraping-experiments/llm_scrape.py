import json
import nest_asyncio
from scrapegraphai.graphs import SmartScraperGraph

# Apply nest_asyncio to handle existing event loops (common in some environments)
nest_asyncio.apply()

# Configuration for Ollama
# We use llama3.2:latest for the LLM.
# For embeddings, we try to use nomic-embed-text if available, or fall back to the LLM itself if supported/configured.
# Note: ScrapeGraphAI typically requires an embedding model. If 'ollama/nomic-embed-text' is not pulled, this might fail.
# You can pull it with: `ollama pull nomic-embed-text`
graph_config = {
    "llm": {
        "model": "ollama/llama3.2:latest",
        "temperature": 0,
        "format": "json",  # Ollama supports json format
        "base_url": "http://localhost:11434",  # Default Ollama URL
    },
    "embeddings": {
        "model": "ollama/nomic-embed-text",
        "base_url": "http://localhost:11434",
    },
    "verbose": True,
    "headless": True, # Run Playwright in headless mode
}

# Define the scraping task
# Source: PPID Bojonegoro Homepage
source_url = "https://ppid.bojonegorokab.go.id/"

# Prompt: Extract specific information
# We want to extract the main menu structure and any latest news/announcements to see what's on the page.
prompt = """
Extract the following information from the homepage:
1. Main Menu Items: List the top-level menu items found in the navigation bar.
2. Latest News/Informasi: Extract the titles and dates of the latest news or information posts displayed on the homepage.
3. Contact Info: Any address, email, or phone number found in the footer or contact section.

Format the output as a JSON object with keys: 'main_menu', 'latest_news', 'contact_info'.
"""

import logging
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scraper_debug.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

import logging
import sys
import requests

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scraper_debug.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

def run_scraper():
    logging.info(f"Starting scraping of {source_url} using {graph_config['llm']['model']}...")
    print(f"Starting scraping of {source_url} using {graph_config['llm']['model']}...", file=sys.stderr)
    
    # Fetch HTML content using requests to avoid Playwright dependency issues
    try:
        logging.info("Fetching HTML content using requests...")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(source_url, headers=headers, verify=False, timeout=30) # verify=False to avoid SSL issues if any
        response.raise_for_status()
        html_content = response.text
        logging.info(f"Fetched {len(html_content)} bytes of HTML.")
    except Exception as e:
        logging.error(f"Failed to fetch HTML: {e}")
        print(f"Failed to fetch HTML from {source_url}: {e}", file=sys.stderr)
        print("Using dummy HTML content for demonstration...", file=sys.stderr)
        html_content = """
        <html>
            <head><title>PPID Kabupaten Bojonegoro</title></head>
            <body>
                <nav>
                    <ul>
                        <li><a href="/">Beranda</a></li>
                        <li><a href="/profil">Profil</a></li>
                        <li><a href="/informasi">Informasi Publik</a></li>
                        <li><a href="/layanan">Layanan</a></li>
                    </ul>
                </nav>
                <div class="news">
                    <h2>Berita Terbaru</h2>
                    <article>
                        <h3>Pengumuman Libur Nasional</h3>
                        <span class="date">01 Desember 2025</span>
                    </article>
                    <article>
                        <h3>Laporan Keuangan Tahun 2024</h3>
                        <span class="date">20 November 2025</span>
                    </article>
                </div>
                <footer>
                    <p>Kontak: Jl. Mas Tumapel No. 1, Bojonegoro</p>
                    <p>Email: ppid@bojonegorokab.go.id</p>
                </footer>
            </body>
        </html>
        """
        logging.info("Using dummy HTML content.")

    # Create the SmartScraperGraph with HTML content
    try:
        smart_scraper_graph = SmartScraperGraph(
            prompt=prompt,
            source=html_content, # Pass HTML content directly
            config=graph_config
        )
        logging.info("SmartScraperGraph initialized with HTML content.")
    except Exception as e:
        logging.error(f"Failed to initialize SmartScraperGraph: {e}")
        return

    # Run the graph
    try:
        logging.info("Running graph...")
        result = smart_scraper_graph.run()
        logging.info("Graph execution completed.")
        print("\nScraping Result:")
        print(json.dumps(result, indent=2))
        logging.info(f"Result: {json.dumps(result, indent=2)}")
    except Exception as e:
        logging.error(f"Error occurred during scraping: {e}")
        print(f"\nError occurred during scraping: {e}", file=sys.stderr)
        print("Tip: Ensure 'ollama' is running and 'llama3.2:latest' and 'nomic-embed-text' are pulled.", file=sys.stderr)

if __name__ == "__main__":
    run_scraper()
