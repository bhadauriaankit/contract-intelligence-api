from app.models.database import engine, Base
from app.models.models import Document, ExtractedField, DocumentChunk, AuditFinding

def init_database():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_database()