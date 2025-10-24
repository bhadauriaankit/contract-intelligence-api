import pytest
from app.services.audit_service import AuditService

def test_audit_service_initialization():
    """Test audit service initialization"""
    service = AuditService()
    assert len(service.rules) > 0

def test_audit_auto_renewal_detection():
    """Test detection of auto-renewal clause"""
    service = AuditService()
    
    text = """
    This agreement will automatically renew for successive one-year terms
    unless either party provides written notice of termination at least
    15 days prior to the end of the current term.
    """
    
    pages = [{"page_number": 1, "text": text}]
    findings = service.audit_document(text, pages)
    
    # Should detect auto-renewal with short notice
    auto_renewal_findings = [f for f in findings if f["finding_type"] == "auto_renewal_short_notice"]
    assert len(auto_renewal_findings) > 0

def test_audit_unlimited_liability_detection():
    """Test detection of unlimited liability"""
    service = AuditService()
    
    text = """
    The vendor shall have unlimited liability for any damages
    arising from this agreement.
    """
    
    pages = [{"page_number": 1, "text": text}]
    findings = service.audit_document(text, pages)
    
    # Should detect unlimited liability
    liability_findings = [f for f in findings if f["finding_type"] == "unlimited_liability"]
    assert len(liability_findings) > 0

def test_audit_no_false_positives():
    """Test that safe contract doesn't trigger false alarms"""
    service = AuditService()
    
    text = """
    This is a standard service agreement. The term is 12 months.
    Either party may terminate with 60 days notice.
    Liability is limited to $100,000.
    """
    
    pages = [{"page_number": 1, "text": text}]
    findings = service.audit_document(text, pages)
    
    # Should have minimal or no critical findings
    critical_findings = [f for f in findings if f["severity"] == "critical"]
    assert len(critical_findings) == 0