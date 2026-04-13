"""
Healthcare-specific PHI regex patterns.

Based on HIPAA Safe Harbor de-identification standard (18 identifiers).
Reference: https://www.hhs.gov/hipaa/for-professionals/privacy/special-topics/de-identification
"""

import re
from dataclasses import dataclass
from typing import List


@dataclass
class PHIPattern:
    """A PHI detection pattern with metadata."""
    name: str
    entity_type: str
    pattern: re.Pattern
    score: float  # Confidence score 0.0 - 1.0
    description: str


# HIPAA Safe Harbor: 18 PHI Identifiers
PHI_PATTERNS: List[PHIPattern] = [
    PHIPattern(
        name="US_SSN",
        entity_type="US_SSN",
        pattern=re.compile(r'\b\d{3}-\d{2}-\d{4}\b'),
        score=0.95,
        description="Social Security Number (XXX-XX-XXXX)",
    ),
    PHIPattern(
        name="US_PHONE",
        entity_type="PHONE_NUMBER",
        pattern=re.compile(
            r'\b(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b'
        ),
        score=0.75,
        description="US phone number",
    ),
    PHIPattern(
        name="EMAIL",
        entity_type="EMAIL_ADDRESS",
        pattern=re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        ),
        score=0.95,
        description="Email address",
    ),
    PHIPattern(
        name="MEDICAL_RECORD_NUMBER",
        entity_type="MEDICAL_RECORD",
        pattern=re.compile(r'\b(?:MRN|MR#|Medical Record)\s*[:#]?\s*\d{6,10}\b', re.IGNORECASE),
        score=0.90,
        description="Medical Record Number (MRN)",
    ),
    PHIPattern(
        name="INSURANCE_ID",
        entity_type="INSURANCE_ID",
        pattern=re.compile(
            r'\b(?:Insurance|Policy|Member|Group)\s*(?:ID|#|No|Number)\s*[:#]?\s*[A-Z0-9]{6,15}\b',
            re.IGNORECASE,
        ),
        score=0.85,
        description="Insurance/Policy ID number",
    ),
    PHIPattern(
        name="DATE_OF_BIRTH",
        entity_type="DATE_OF_BIRTH",
        pattern=re.compile(
            r'\b(?:DOB|Date of Birth|Birth Date)\s*[:#]?\s*'
            r'(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}[/-]\d{1,2}[/-]\d{1,2})\b',
            re.IGNORECASE,
        ),
        score=0.90,
        description="Date of Birth",
    ),
    PHIPattern(
        name="US_ZIP_CODE",
        entity_type="ZIP_CODE",
        pattern=re.compile(r'\b\d{5}(?:-\d{4})?\b'),
        score=0.40,  # Low score because many 5-digit numbers aren't ZIP codes
        description="US ZIP code",
    ),
    PHIPattern(
        name="IP_ADDRESS",
        entity_type="IP_ADDRESS",
        pattern=re.compile(
            r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        ),
        score=0.70,
        description="IP address (v4)",
    ),
    PHIPattern(
        name="AADHAAR_NUMBER",
        entity_type="AADHAAR_NUMBER",
        pattern=re.compile(r'\b\d{4}\s?\d{4}\s?\d{4}\b'),
        score=0.60,
        description="Indian Aadhaar-style 12-digit number",
    ),
    PHIPattern(
        name="DEA_NUMBER",
        entity_type="DEA_NUMBER",
        pattern=re.compile(r'\b[ABFGMRabfgmr][A-Za-z]\d{7}\b'),
        score=0.85,
        description="DEA (Drug Enforcement Administration) number",
    ),
    PHIPattern(
        name="NPI_NUMBER",
        entity_type="NPI_NUMBER",
        pattern=re.compile(r'\b(?:NPI)\s*[:#]?\s*\d{10}\b', re.IGNORECASE),
        score=0.90,
        description="National Provider Identifier",
    ),
]


def get_all_patterns() -> List[PHIPattern]:
    """Return all registered PHI patterns."""
    return PHI_PATTERNS


def find_phi_matches(text: str) -> list:
    """
    Quick regex-based PHI scan. Returns list of dicts with match info.
    Used as a fast pre-filter before Presidio NER analysis.
    """
    matches = []
    for phi in PHI_PATTERNS:
        for match in phi.pattern.finditer(text):
            matches.append({
                "entity_type": phi.entity_type,
                "start": match.start(),
                "end": match.end(),
                "text": match.group(),
                "score": phi.score,
                "source": "regex",
            })
    return matches
