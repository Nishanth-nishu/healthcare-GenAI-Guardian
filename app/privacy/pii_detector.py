"""
PII/PHI Detector using Microsoft Presidio.

Implements a hybrid detection approach:
1. Presidio's built-in NER (SpaCy) for general PII (names, addresses, etc.)
2. Custom regex-based recognizers for healthcare-specific PHI
3. Context-aware scoring to reduce false positives

Reference: "Privacy Challenges in RAG-Enhanced LLMs for Healthcare" (arXiv, 2025)
"""

import logging
from typing import List, Dict, Optional

from presidio_analyzer import AnalyzerEngine, RecognizerResult
from presidio_analyzer.nlp_engine import NlpEngineProvider

from app.privacy.custom_recognizers import register_custom_recognizers

logger = logging.getLogger(__name__)

# Singleton analyzer instance
_analyzer: Optional[AnalyzerEngine] = None


def get_analyzer() -> AnalyzerEngine:
    """
    Get or create the Presidio analyzer with custom recognizers.
    Uses SpaCy NER model for entity recognition.
    """
    global _analyzer
    if _analyzer is None:
        logger.info("Initializing Presidio Analyzer with SpaCy NLP engine...")

        # Configure SpaCy NLP engine
        nlp_config = {
            "nlp_engine_name": "spacy",
            "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}],
        }
        nlp_engine = NlpEngineProvider(nlp_configuration=nlp_config).create_engine()

        _analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["en"])

        # Register healthcare-specific recognizers
        _analyzer = register_custom_recognizers(_analyzer)

        logger.info(
            "Presidio Analyzer initialized with %d recognizers",
            len(_analyzer.registry.recognizers),
        )

    return _analyzer


# All entity types we detect
SUPPORTED_ENTITIES = [
    # Standard PII
    "PERSON",
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "US_SSN",
    "CREDIT_CARD",
    "LOCATION",
    "DATE_TIME",
    "IP_ADDRESS",
    # Healthcare PHI
    "MEDICAL_RECORD",
    "INSURANCE_ID",
    "DEA_NUMBER",
    "NPI_NUMBER",
    "DATE_OF_BIRTH",
]


def detect_pii(
    text: str,
    entities: Optional[List[str]] = None,
    score_threshold: float = 0.5,
    language: str = "en",
) -> List[Dict]:
    """
    Detect PII/PHI entities in text.

    Args:
        text: Input text to analyze
        entities: Specific entity types to detect (None = all)
        score_threshold: Minimum confidence score (0.0 - 1.0)
        language: Text language code

    Returns:
        List of detected entities with type, location, score, and text
    """
    analyzer = get_analyzer()

    results: List[RecognizerResult] = analyzer.analyze(
        text=text,
        entities=entities or SUPPORTED_ENTITIES,
        language=language,
        score_threshold=score_threshold,
    )

    # Convert to serializable dicts
    detections = []
    for result in results:
        detections.append({
            "entity_type": result.entity_type,
            "start": result.start,
            "end": result.end,
            "score": round(result.score, 3),
            "text": text[result.start:result.end],
            "recognizer": result.recognition_metadata.get(
                "recognizer_name", "unknown"
            ) if result.recognition_metadata else "unknown",
        })

    # Sort by position
    detections.sort(key=lambda x: x["start"])

    logger.info(
        "Detected %d PII/PHI entities (threshold=%.2f)",
        len(detections),
        score_threshold,
    )

    return detections


def get_entity_summary(detections: List[Dict]) -> Dict[str, int]:
    """Summarize detected entities by type (for audit logging)."""
    summary = {}
    for det in detections:
        entity_type = det["entity_type"]
        summary[entity_type] = summary.get(entity_type, 0) + 1
    return summary
