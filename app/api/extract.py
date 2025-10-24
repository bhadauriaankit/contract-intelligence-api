from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.models.database import get_db
from app.models.models import Document, ExtractedField
from app.services.openai_service import OpenAIService
import logging
import json

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/extract", tags=["Extraction"])

openai_service = OpenAIService()

class ExtractionRequest(BaseModel):
    document_id: str

class ExtractionResponse(BaseModel):
    document_id: str
    filename: str
    extracted_fields: dict

@router.post("/", response_model=ExtractionResponse)
async def extract_fields(
    request: ExtractionRequest,
    db: Session = Depends(get_db)
):
    """
    Extract structured fields from a contract document
    """
    
    # Get document
    document = db.query(Document).filter(
        Document.document_id == request.document_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if not document.text_content:
        raise HTTPException(status_code=400, detail="Document has no text content")
    
    try:
        # Extract fields using OpenAI
        extracted_data = openai_service.extract_contract_fields(document.text_content)
        
        # Save extracted fields to database
        for field_name, field_value in extracted_data.items():
            # Convert complex fields to JSON string
            if isinstance(field_value, (dict, list)):
                field_value_str = json.dumps(field_value)
            else:
                field_value_str = str(field_value)
            
            db_field = ExtractedField(
                document_id=request.document_id,
                field_name=field_name,
                field_value=field_value_str,
                confidence=0.85
            )
            db.add(db_field)
        
        db.commit()
        
        logger.info(f"Successfully extracted fields for document: {request.document_id}")
        
        return ExtractionResponse(
            document_id=request.document_id,
            filename=document.filename,
            extracted_fields=extracted_data
        )
        
    except Exception as e:
        logger.error(f"Error extracting fields: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")