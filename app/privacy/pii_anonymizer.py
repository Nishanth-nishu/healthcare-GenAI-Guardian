"""
PII/PHI Anonymizer using Microsoft Presidio.

Supports multiple anonymization strategies:
- Replace: Replace with entity type placeholder [PERSON], [PHONE_NUMBER]
- Hash: One-way hash for pseudonymization
- Mask: Partial masking (e.g., ***-**-1234)
- Redact: Complete removal

Design follows the Analyzer/Anonymizer separation pattern for modularity.
"""

import logging
from typing import List, Dict, Optional

from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import (
    RecognizerResult as AnonymizerRecognizerResult,
    OperatorConfig,
)

from app.privacy.pii_detector import detect_pii

logger = logging.getLogger(__name__)

# Singleton anonymizer
_anonymizer: Optional[AnonymizerEngine] = None


def get_anonymizer() -> AnonymizerEngine:
    """Get or create anonymizer instance."""
    global _anonymizer
    if _anonymizer is None:
        _anonymizer = AnonymizerEngine()
    return _anonymizer


# Default operator configs per entity type
DEFAULT_OPERATORS: Dict[str, OperatorConfig] = {
    "PERSON": OperatorConfig("replace", {"new_value": "[PERSON]"}),
    "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "[EMAIL]"}),
    "PHONE_NUMBER": OperatorConfig("replace", {"new_value": "[PHONE]"}),
    "US_SSN": OperatorConfig("mask", {"masking_char": "*", "chars_to_mask": 5, "from_end": False}),
    "CREDIT_CARD": OperatorConfig("mask", {"masking_char": "*", "chars_to_mask": 12, "from_end": False}),
    "LOCATION": OperatorConfig("replace", {"new_value": "[LOCATION]"}),
    "DATE_TIME": OperatorConfig("replace", {"new_value": "[DATE]"}),
    "IP_ADDRESS": OperatorConfig("replace", {"new_value": "[IP_ADDRESS]"}),
    # Healthcare-specific
    "MEDICAL_RECORD": OperatorConfig("replace", {"new_value": "[MRN_REDACTED]"}),
    "INSURANCE_ID": OperatorConfig("replace", {"new_value": "[INSURANCE_ID_REDACTED]"}),
    "DEA_NUMBER": OperatorConfig("replace", {"new_value": "[DEA_REDACTED]"}),
    "NPI_NUMBER": OperatorConfig("replace", {"new_value": "[NPI_REDACTED]"}),
    "DATE_OF_BIRTH": OperatorConfig("replace", {"new_value": "[DOB_REDACTED]"}),
    # Default fallback
    "DEFAULT": OperatorConfig("replace", {"new_value": "[REDACTED]"}),
}


def anonymize_text(
    text: str,
    detections: Optional[List[Dict]] = None,
    operators: Optional[Dict[str, OperatorConfig]] = None,
    score_threshold: float = 0.5,
) -> Dict:
    """
    Anonymize PII/PHI in text using detected entities.

    Args:
        text: Original text containing PII/PHI
        detections: Pre-computed detections (if None, will detect)
        operators: Custom operator configs (if None, uses defaults)
        score_threshold: Minimum score for detection

    Returns:
        Dict with anonymized text, detected entities, and mapping
    """
    # Detect PII if not provided
    if detections is None:
        detections = detect_pii(text, score_threshold=score_threshold)

    if not detections:
        return {
            "original_text": text,
            "anonymized_text": text,
            "entities_detected": [],
            "entities_count": 0,
        }

    # Convert to Presidio format
    analyzer_results = []
    for det in detections:
        analyzer_results.append(
            AnonymizerRecognizerResult(
                entity_type=det["entity_type"],
                start=det["start"],
                end=det["end"],
                score=det["score"],
            )
        )

    # Use provided or default operators
    ops = operators or DEFAULT_OPERATORS

    anonymizer = get_anonymizer()
    result = anonymizer.anonymize(
        text=text,
        analyzer_results=analyzer_results,
        operators=ops,
    )

    logger.info(
        "Anonymized %d entities in text (%d chars → %d chars)",
        len(detections),
        len(text),
        len(result.text),
    )

    return {
        "original_text": text,
        "anonymized_text": result.text,
        "entities_detected": detections,
        "entities_count": len(detections),
    }


def mask_pii_for_logging(text: str) -> str:
    """
    Quick PII masking for audit logs.
    Always masks — never stores raw PII in logs.
    """
    result = anonymize_text(text, score_threshold=0.4)
    return result["anonymized_text"]
