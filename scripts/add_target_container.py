
from sqlmodel import Session, select
from app.db.database import engine
from app.models.scraping import ScrapingTarget

def add_target():
    url = "https://ppid.bojonegorokab.go.id/visi-misi/"
    target_type = "statis"
    
    with Session(engine) as session:
        # Check if exists
        statement = select(ScrapingTarget).where(ScrapingTarget.url == url)
        existing = session.exec(statement).first()
        
        if existing:
            print(f"Target already exists: {existing.url} (ID: {existing.id})")
        else:
            new_target = ScrapingTarget(url=url, type=target_type)
            session.add(new_target)
            session.commit()
            session.refresh(new_target)
            print(f"Successfully added target: {new_target.url} (ID: {new_target.id})")

if __name__ == "__main__":
    add_target()
