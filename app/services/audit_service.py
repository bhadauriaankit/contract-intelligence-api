import re
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class AuditService:
    """Rule-based contract audit system"""
    
    def __init__(self):
        self.rules = self._load_rules()
    
    def _load_rules(self) -> List[Dict]:
        """Define audit rules"""
        return [
            {
                "id": "auto_renewal_short_notice",
                "name": "Auto-Renewal with Short Notice",
                "severity": "high",
                "patterns": [
                    r"auto(?:matic)?(?:ally)?\s+renew",
                    r"automatic\s+renewal",
                    r"automatically\s+extend"
                ],
                "anti_patterns": [
                    r"(?:60|90|120)\s+days?\s+(?:notice|notification)",
                    r"(?:two|three)\s+months?\s+(?:notice|notification)"
                ],
                "description": "Contract has auto-renewal clause with less than 30 days notice period"
            },
            {
                "id": "unlimited_liability",
                "name": "Unlimited Liability",
                "severity": "critical",
                "patterns": [
                    r"unlimited\s+liability",
                    r"no\s+(?:cap|limit)\s+on\s+liability",
                    r"liability\s+shall\s+not\s+be\s+limited"
                ],
                "anti_patterns": [
                    r"liability\s+(?:is\s+)?limited\s+to",
                    r"cap(?:ped)?\s+at",
                    r"shall\s+not\s+exceed"
                ],
                "description": "Contract contains unlimited liability clause"
            },
            {
                "id": "broad_indemnity",
                "name": "Broad Indemnification",
                "severity": "high",
                "patterns": [
                    r"indemnify.*?against\s+all",
                    r"indemnify.*?any\s+and\s+all",
                    r"hold\s+harmless.*?all\s+claims"
                ],
                "anti_patterns": [
                    r"except\s+for",
                    r"excluding",
                    r"limited\s+to"
                ],
                "description": "Contract has broad indemnification clause"
            },
            {
                "id": "no_termination_clause",
                "name": "Missing Termination Clause",
                "severity": "medium",
                "patterns": [],
                "anti_patterns": [
                    r"termination",
                    r"terminate\s+this\s+agreement",
                    r"either\s+party\s+may\s+terminate"
                ],
                "description": "Contract lacks clear termination provisions"
            },
            {
                "id": "unilateral_changes",
                "name": "Unilateral Modification Rights",
                "severity": "high",
                "patterns": [
                    r"(?:we|company)\s+(?:may|can|reserve(?:s)?\s+the\s+right)\s+(?:to\s+)?(?:modify|change|alter|amend)",
                    r"at\s+(?:our|its)\s+sole\s+discretion"
                ],
                "anti_patterns": [
                    r"mutual\s+(?:agreement|consent)",
                    r"both\s+parties",
                    r"written\s+consent"
                ],
                "description": "Contract allows unilateral changes without consent"
            },
            {
                "id": "short_payment_terms",
                "name": "Very Short Payment Terms",
                "severity": "medium",
                "patterns": [
                    r"(?:due|payable)\s+(?:within|in)\s+(?:1|2|3|4|5|6|7)\s+days?",
                    r"(?:due|payable)\s+(?:immediately|upon\s+receipt)"
                ],
                "anti_patterns": [],
                "description": "Payment due in less than 7 days"
            }
        ]
    
    def audit_document(self, text_content: str, pages: List[Dict]) -> List[Dict]:
        """
        Audit document for risky clauses
        Returns list of findings
        """
        findings = []
        text_lower = text_content.lower()
        
        for rule in self.rules:
            # Check if patterns match
            pattern_matches = []
            
            if rule["patterns"]:
                for pattern in rule["patterns"]:
                    matches = list(re.finditer(pattern, text_lower, re.IGNORECASE))
                    pattern_matches.extend(matches)
            
            # Check anti-patterns (things that would negate the risk)
            anti_pattern_found = False
            if rule["anti_patterns"]:
                for anti_pattern in rule["anti_patterns"]:
                    if re.search(anti_pattern, text_lower, re.IGNORECASE):
                        anti_pattern_found = True
                        break
            
            # Special case for "no_termination_clause" - triggered by absence
            if rule["id"] == "no_termination_clause":
                if anti_pattern_found:
                    continue  # Termination clause exists, no finding
                else:
                    findings.append({
                        "finding_type": rule["id"],
                        "name": rule["name"],
                        "severity": rule["severity"],
                        "description": rule["description"],
                        "evidence": "No termination clause found in the contract",
                        "page_number": 1
                    })
                    continue
            
            # For other rules, need pattern match and no anti-pattern
            if pattern_matches and not anti_pattern_found:
                for match in pattern_matches[:3]:  # Limit to 3 findings per rule
                    # Find which page this match is on
                    page_num = self._find_page_number(match.start(), pages)
                    evidence = self._extract_evidence(text_content, match.start(), match.end())
                    
                    findings.append({
                        "finding_type": rule["id"],
                        "name": rule["name"],
                        "severity": rule["severity"],
                        "description": rule["description"],
                        "evidence": evidence,
                        "page_number": page_num
                    })
        
        logger.info(f"Audit complete. Found {len(findings)} issues.")
        return findings
    
    def _find_page_number(self, char_position: int, pages: List[Dict]) -> int:
        """Find which page a character position belongs to"""
        cumulative_length = 0
        for page in pages:
            page_length = len(page.get("text", ""))
            if char_position < cumulative_length + page_length:
                return page.get("page_number", 1)
            cumulative_length += page_length
        return 1
    
    def _extract_evidence(self, text: str, start: int, end: int, context: int = 100) -> str:
        """Extract evidence text with context"""
        context_start = max(0, start - context)
        context_end = min(len(text), end + context)
        evidence = text[context_start:context_end].strip()
        
        if context_start > 0:
            evidence = "..." + evidence
        if context_end < len(text):
            evidence = evidence + "..."
        
        return evidence