from sqlmodel import SQLModel
from app.db.database import engine
from app.models.cache import SemanticCache

def create_tables():
    print("Creating tables...")
    SQLModel.metadata.create_all(engine)
    print("Tables created successfully.")

if __name__ == "__main__":
    create_tables()
