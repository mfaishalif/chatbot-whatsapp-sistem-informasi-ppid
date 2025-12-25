
from sqlmodel import select, Session
from app.db.database import engine
from app.models.content_items import TextContent, ContentItem

def verify_scraping():
    with Session(engine) as session:
        print("--- Verifying Scraping for 'Visi Misi' ---")

        # 1. Cek ContentItem (Parent)
        print("1. Memeriksa tabel ContentItem...")
        stmt_ci = select(ContentItem).where(ContentItem.source_url.ilike("%visi-misi%"))
        ci_results = session.exec(stmt_ci).all()
        if ci_results:
            print(f"✅ Ditemukan {len(ci_results)} ContentItem:")
            for ci in ci_results:
                print(f"   [ID: {ci.id}] URL: {ci.source_url} | Type: {ci.scraper_type}")
        else:
            print("❌ Tidak ada ContentItem dengan URL mengandung 'visi-misi'.")

        # 2. Cek TextContent (Child)
        print("\n2. Memeriksa tabel TextContent...")
        # Cari konten yang judulnya mengandung "visi" dan "misi"
        statement = select(TextContent).where(TextContent.title.ilike("%visi%misi%"))
        results = session.exec(statement).all()
        
        if not results:
            print("❌ Belum ada data 'Visi Misi' di TextContent.")
        else:
            print(f"✅ Ditemukan {len(results)} item TextContent:")
            for item in results:
                print(f"   [ID: {item.id}] Judul: {item.title}")
                content_preview = item.content[:100].replace('\n', ' ') + "..." if item.content else "[KONTEN KOSONG]"
                print(f"     -> Cuplikan: {content_preview}")
                
if __name__ == "__main__":
    verify_scraping()
