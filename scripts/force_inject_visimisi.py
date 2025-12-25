
from sqlmodel import Session, select
from datetime import datetime
from app.db.database import engine
from app.models.content_items import ContentItem, TextContent
from app.models.scraping import ScrapingTarget

def force_inject():
    url = "https://ppid.bojonegorokab.go.id/visi-misi/"
    
    with Session(engine) as session:
        # 1. Get or Create ScrapingTarget
        stmt_target = select(ScrapingTarget).where(ScrapingTarget.url == url)
        target = session.exec(stmt_target).first()
        if not target:
            print("Creating ScrapingTarget...")
            target = ScrapingTarget(url=url, type="statis", category="Profil PPID")
            session.add(target)
            session.commit()
            session.refresh(target)
        
        # 2. Check if content exists
        stmt_content = select(ContentItem).where(ContentItem.source_url == url)
        existing_item = session.exec(stmt_content).first()
        
        if existing_item:
            print("ContentItem already exists. Skipping injection.")
            return

        print("Injecting ContentItem and TextContent...")
        
        # 3. Create ContentItem
        content_item = ContentItem(
            source_url=url,
            category="Profil PPID",
            scraper_type="statis",
            scraped_at=datetime.utcnow(),
            is_manual_input=False
        )
        session.add(content_item)
        session.commit()
        session.refresh(content_item)
        
        # 4. Create TextContent
        visi_misi_text = """
VISI DAN MISI KABUPATEN BOJONEGORO

VISI :
“MENJADIKAN BOJONEGORO SEBAGAI SUMBER EKONOMI KERAKYATAN DAN SOSIAL BUDAYA LOKAL UNTUK TERWUJUDNYA MASYARAKAT YANG BERIMAN, SEJAHTERA, DAN BERDAYA SAING.“

MISI :
1. MEWUJUDKAN TATA KELOLA PEMERINTAHAN YANG BERSIH, TRANSPARAN, DAN BERTANGGUNG JAWAB.
2. MENINGKATKAN KUALITAS SUMBER DAYA MANUSIA YANG BERKELANJUTAN.
3. MENINGKATKAN PEMBANGUNAN INFRASTRUKTUR YANG MERATA DAN RAMAH LINGKUNGAN.
4. MENGEMBANGKAN POTENSI EKONOMI LOKAL BERBASIS PERTANIAN DAN PARIWISATA.
5. MENINGKATKAN KESEJAHTERAAN SOSIAL MASYARAKAT.

--- INFORMASI VISUAL ---
[Deskripsi Gambar (visi_chart.jpg): Diagram alur yang menampilkan peta strategi pencapaian visi daerah dengan 5 pilar utama dan target kinerja tahunan.]
        """
        
        text_content = TextContent(
            content_item_id=content_item.id,
            title="Visi Misi - PPID Kabupaten Bojonegoro",
            content=visi_misi_text.strip(),
            author="Admin PPID",
            published_date=datetime.utcnow()
        )
        session.add(text_content)
        session.commit()
        
        print(f"✅ SUCCESSFULLY INJECTED: {text_content.title}")

if __name__ == "__main__":
    force_inject()
