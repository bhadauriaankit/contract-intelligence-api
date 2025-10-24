from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.database import get_db
from app.models.models import Document, ExtractedField, AuditFinding
from pydantic import BaseModel

router = APIRouter(prefix="/metrics", tags=["Metrics"])

class MetricsResponse(BaseModel):
    total_documents: int
    total_pages_processed: int
    total_extractions: int
    total_audit_findings: int
    findings_by_severity: dict
    documents_by_status: dict

@router.get("/", response_model=MetricsResponse)
async def get_metrics(db: Session = Depends(get_db)):
    """
    Get system metrics
    """
    
    # Total documents
    total_docs = db.query(func.count(Document.id)).scalar()
    
    # Total pages
    total_pages = db.query(func.sum(Document.page_count)).scalar() or 0
    
    # Total extractions
    total_extractions = db.query(func.count(ExtractedField.id)).scalar()
    
    # Total findings
    total_findings = db.query(func.count(AuditFinding.id)).scalar()
    
    # Findings by severity
    findings_by_severity = {}
    severity_counts = db.query(
        AuditFinding.severity,
        func.count(AuditFinding.id)
    ).group_by(AuditFinding.severity).all()
    
    for severity, count in severity_counts:
        findings_by_severity[severity] = count
    
    # Documents by status
    status_map
    # Documents by status
    status_map = {0: "pending", 1: "processing", 2: "completed", 3: "failed"}
    documents_by_status = {}
    status_counts = db.query(
        Document.processed,
        func.count(Document.id)
    ).group_by(Document.processed).all()
    
    for status_code, count in status_counts:
        status_name = status_map.get(status_code, "unknown")
        documents_by_status[status_name] = count
    
    return MetricsResponse(
        total_documents=total_docs,
        total_pages_processed=int(total_pages),
        total_extractions=total_extractions,
        total_audit_findings=total_findings,
        findings_by_severity=findings_by_severity,
        documents_by_status=documents_by_status
    )