# from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Float, ForeignKey
# from sqlalchemy.orm import relationship
# from datetime import datetime
# from .database import Base

# class Document(Base):
#     __tablename__ = "documents"
    
#     id = Column(Integer, primary_key=True, index=True)
#     document_id = Column(String, unique=True, index=True)
#     filename = Column(String)
#     file_path = Column(String)
#     file_size = Column(Integer)
#     upload_date = Column(DateTime, default=datetime.utcnow)
#     processed = Column(Integer, default=0)  # 0=pending, 1=processing, 2=completed, 3=failed
#     text_content = Column(Text)
#     page_count = Column(Integer)
#     metadata = Column(JSON)
    
#     # Relationships
#     extracted_fields = relationship("ExtractedField", back_populates="document", cascade="all, delete-orphan")
#     chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")

# class ExtractedField(Base):
#     __tablename__ = "extracted_fields"
    
#     id = Column(Integer, primary_key=True, index=True)
#     document_id = Column(String, ForeignKey("documents.document_id"))
#     field_name = Column(String)
#     field_value = Column(Text)
#     confidence = Column(Float)
#     extracted_at = Column(DateTime, default=datetime.utcnow)
    
#     document = relationship("Document", back_populates="extracted_fields")

# class DocumentChunk(Base):
#     __tablename__ = "document_chunks"
    
#     id = Column(Integer, primary_key=True, index=True)
#     document_id = Column(String, ForeignKey("documents.document_id"))
#     chunk_index = Column(Integer)
#     chunk_text = Column(Text)
#     page_number = Column(Integer)
#     char_start = Column(Integer)
#     char_end = Column(Integer)
#     embedding = Column(JSON)  # Store as JSON array
    
#     document = relationship("Document", back_populates="chunks")

# class AuditFinding(Base):
#     __tablename__ = "audit_findings"
    
#     id = Column(Integer, primary_key=True, index=True)
#     document_id = Column(String, ForeignKey("documents.document_id"))
#     finding_type = Column(String)
#     severity = Column(String)  # low, medium, high, critical
#     description = Column(Text)
#     evidence = Column(Text)
#     page_number = Column(Integer)
#     created_at = Column(DateTime, default=datetime.utcnow)
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Float, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(String, unique=True, index=True)
    filename = Column(String)
    file_path = Column(String)
    file_size = Column(Integer)
    upload_date = Column(DateTime, default=datetime.utcnow)
    processed = Column(Integer, default=0)  # 0=pending, 1=processing, 2=completed, 3=failed
    text_content = Column(Text)
    page_count = Column(Integer)
    doc_metadata = Column(JSON)  # ✅ Renamed from 'metadata' to avoid conflict

    # Relationships
    extracted_fields = relationship("ExtractedField", back_populates="document", cascade="all, delete-orphan")
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")

class ExtractedField(Base):
    __tablename__ = "extracted_fields"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(String, ForeignKey("documents.document_id"))
    field_name = Column(String)
    field_value = Column(Text)
    confidence = Column(Float)
    extracted_at = Column(DateTime, default=datetime.utcnow)
    
    document = relationship("Document", back_populates="extracted_fields")

class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(String, ForeignKey("documents.document_id"))
    chunk_index = Column(Integer)
    chunk_text = Column(Text)
    page_number = Column(Integer)
    char_start = Column(Integer)
    char_end = Column(Integer)
    embedding = Column(JSON)  # Store as JSON array
    
    document = relationship("Document", back_populates="chunks")

class AuditFinding(Base):
    __tablename__ = "audit_findings"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(String, ForeignKey("documents.document_id"))
    finding_type = Column(String)
    severity = Column(String)  # low, medium, high, critical
    description = Column(Text)
    evidence = Column(Text)
    page_number = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)