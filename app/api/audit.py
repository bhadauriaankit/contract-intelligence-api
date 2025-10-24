from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from app.models.database import get_db
from app.models.models import Document, AuditFinding
from app.services.audit_service import AuditService
import logging
import json

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/audit", tags=["Audit"])

audit_service = AuditService()

class AuditRequest(BaseModel):
    document_id: str

class FindingResponse(BaseModel):
    finding_type: str
    name: str
    severity: str
    description: str
    evidence: str
    page_number: int

class AuditResponse(BaseModel):
    document_id: str
    filename: str
    total_findings: int
    findings: List[FindingResponse]
    summary: dict

@router.post("/", response_model=AuditResponse)
async def audit_document(
    request: AuditRequest,
    db: Session = Depends(get_db)
):
    """
    Audit a contract for risky clauses
    Returns list of findings with severity levels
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
        # Parse metadata to get pages
        metadata = document.metadata if document.metadata else {}
        pages = metadata.get("pages", [])
        
        # Run audit
        findings = audit_service.audit_document(document.text_content, pages)
        
        # Delete old findings for this document
        db.query(AuditFinding).filter(
            AuditFinding.document_id == request.document_id
        ).delete()
        
        # Save findings to database
        for finding in findings:
            db_finding = AuditFinding(
                document_id=request.document_id,
                finding_type=finding["finding_type"],
                severity=finding["severity"],
                description=finding["description"],
                evidence=finding["evidence"],
                page_number=finding["page_number"]
            )
            db.add(db_finding)
        
        db.commit()
        
        # Create summary
        severity_counts = {}
        for finding in findings:
            severity = finding["severity"]
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        summary = {
            "critical": severity_counts.get("critical", 0),
            "high": severity_counts.get("high", 0),
            "medium": severity_counts.get("medium", 0),
            "low": severity_counts.get("low", 0)
        }
        
        logger.info(f"Audit completed for document: {request.document_id}")
        
        return AuditResponse(
            document_id=request.document_id,
            filename=document.filename,
            total_findings=len(findings),
            findings=[FindingResponse(**f) for f in findings],
            summary=summary
        )
        
    except Exception as e:
        logger.error(f"Error auditing document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Audit failed: {str(e)}")