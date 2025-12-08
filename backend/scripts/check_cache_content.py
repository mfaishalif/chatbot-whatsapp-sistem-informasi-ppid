from sqlmodel import Session, select
from app.db.database import engine
from app.models.cache import SemanticCache

def check_cache():
    with Session(engine) as session:
        statement = select(SemanticCache)
        results = session.exec(statement).all()
        print(f"Total Cache Entries: {len(results)}")
        for r in results:
            print(f"ID: {r.id} | Query: {r.query_text} | Response Length: {len(r.response_text)}")

if __name__ == "__main__":
    check_cache()
