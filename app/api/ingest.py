from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.models.database import get_db
from app.models.models import Document, DocumentChunk
from app.services.pdf_processor import PDFProcessor
import logging
from app.services.openai_service import OpenAIService
from app.services.vector_store import VectorStore

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ingest", tags=["Ingestion"])


pdf_processor = PDFProcessor()
openai_service = OpenAIService()
vector_store = VectorStore()

@router.post("/")
async def ingest_documents(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process PDF documents
    Returns list of document IDs
    """
    result = {
        "uploaded": [],
        "failed": []
    }
    
    for file in files:
        try:
            # Validate file type
            if not file.filename.endswith('.pdf'):
                result["failed"].append({
                    "filename": file.filename,
                    "error": "Only PDF files are allowed"
                })
                continue
            
            # Read file content
            content = await file.read()
            
            # Save PDF
            document_id, file_path, file_size = pdf_processor.save_pdf(content, file.filename)
           
            
            # Extract text
            extraction_result = pdf_processor.extract_text_pymupdf(file_path)
            
            # Create chunks
            chunks = pdf_processor.create_chunks(
                extraction_result["text_content"],
                extraction_result["pages"]
            )
            
            # Save to database
            db_document = Document(
                document_id=document_id,
                filename=file.filename,
                file_path=file_path,
                file_size=file_size,
                text_content=extraction_result["text_content"],
                page_count=extraction_result["page_count"],
                processed=2,  # Completed
                metadata={"pages": extraction_result["pages"]}
            )
            db.add(db_document)
            db.flush()
            
            # Save chunks
            for chunk in chunks:
                db_chunk = DocumentChunk(
                    document_id=document_id,
                    chunk_index=chunk["chunk_index"],
                    chunk_text=chunk["chunk_text"],
                    page_number=chunk["page_number"],
                    char_start=chunk["char_start"],
                    char_end=chunk["char_end"]
                )
                db.add(db_chunk)
                
            
            db.commit()
             # Generate embeddings for chunks
            chunk_texts = [chunk["chunk_text"] for chunk in chunks]
            embeddings = openai_service.generate_embeddings(chunk_texts)

            # Store embeddings
            vector_store.store_embeddings(db, document_id, embeddings)

            
            result["uploaded"].append({
                "document_id": document_id,
                "filename": file.filename,
                "pages": extraction_result["page_count"],
                "chunks": len(chunks)
            })
            
            
            logger.info(f"Successfully ingested document: {document_id}")
            
      
            
        except Exception as e:
            logger.error(f"Error processing {file.filename}: {str(e)}")
            result["failed"].append({
                "filename": file.filename,
                "error": str(e)
            })
            db.rollback()
    
    return result