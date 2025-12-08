import requests
from bs4 import BeautifulSoup
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def fetch_page_html(url):
    """Mengambil HTML dari URL menggunakan requests."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, verify=False, timeout=30)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"[!] Error fetching URL {url}: {e}")
        return None

def extract_video_data(html_source):
    """Ekstrak data video dari iframe."""
    soup = BeautifulSoup(html_source, 'html.parser')
    content_div = soup.find('div', id='content')
    
    results = []
    if not content_div:
        return results

    # Find all iframes
    iframes = content_div.find_all('iframe')
    
    for iframe in iframes:
        src = iframe.get('src')
        title = iframe.get('title')
        
        if src:
            item = {
                "judul": title or "Video Profil PPID",
                "rag_text": f"Video Profil: {title or 'Tanpa Judul'}. Link Video: {src}",
                "url": src,
                "kategori": "Video Profil",
                "tahun": "", 
                "tipe_data": "Video"
            }
            results.append(item)
            
    return results

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html = fetch_page_html(url)
    if html:
        return extract_video_data(html)
    return []

if __name__ == "__main__":
    # Test run
    url = "https://ppid.bojonegorokab.go.id/video-profil/"
    print(scrape(url))
