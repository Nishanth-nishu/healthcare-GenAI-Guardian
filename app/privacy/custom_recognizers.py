"""
Custom Presidio recognizers for healthcare-specific PHI entities.

Extends Microsoft Presidio's built-in recognizers with domain-specific
patterns for Medical Record Numbers, Insurance IDs, DEA numbers, etc.
"""

from presidio_analyzer import PatternRecognizer, Pattern, RecognizerResult
from presidio_analyzer import AnalyzerEngine


class MedicalRecordRecognizer(PatternRecognizer):
    """Recognizer for Medical Record Numbers (MRN)."""

    PATTERNS = [
        Pattern(
            "MRN_PATTERN_1",
            r"\b(?:MRN|MR#|Medical\s*Record)\s*[:#]?\s*\d{6,10}\b",
            0.9,
        ),
        Pattern(
            "MRN_PATTERN_2",
            r"\b(?:Patient\s*ID)\s*[:#]?\s*[A-Z]{0,3}\d{6,10}\b",
            0.85,
        ),
    ]

    CONTEXT = ["medical", "record", "patient", "chart", "mrn", "hospital"]

    def __init__(self):
        super().__init__(
            supported_entity="MEDICAL_RECORD",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="en",
        )


class InsuranceIDRecognizer(PatternRecognizer):
    """Recognizer for Insurance/Policy ID numbers."""

    PATTERNS = [
        Pattern(
            "INSURANCE_ID_1",
            r"\b(?:Insurance|Policy|Member|Group)\s*(?:ID|#|No\.?|Number)\s*[:#]?\s*[A-Z0-9]{6,15}\b",
            0.85,
        ),
        Pattern(
            "INSURANCE_ID_2",
            r"\b(?:Subscriber|Enrollee)\s*(?:ID|#)\s*[:#]?\s*[A-Z0-9]{8,15}\b",
            0.80,
        ),
    ]

    CONTEXT = [
        "insurance", "policy", "member", "group", "subscriber",
        "coverage", "plan", "enrollee", "claim",
    ]

    def __init__(self):
        super().__init__(
            supported_entity="INSURANCE_ID",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="en",
        )


class DEANumberRecognizer(PatternRecognizer):
    """Recognizer for DEA (Drug Enforcement Administration) numbers."""

    PATTERNS = [
        Pattern(
            "DEA_NUMBER",
            r"\b[ABFGMRabfgmr][A-Za-z]\d{7}\b",
            0.85,
        ),
    ]

    CONTEXT = ["dea", "prescriber", "controlled", "substance", "prescription"]

    def __init__(self):
        super().__init__(
            supported_entity="DEA_NUMBER",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="en",
        )


class NPIRecognizer(PatternRecognizer):
    """Recognizer for National Provider Identifier (NPI)."""

    PATTERNS = [
        Pattern(
            "NPI_WITH_LABEL",
            r"\b(?:NPI)\s*[:#]?\s*\d{10}\b",
            0.90,
        ),
    ]

    CONTEXT = ["provider", "npi", "physician", "doctor", "practitioner", "clinician"]

    def __init__(self):
        super().__init__(
            supported_entity="NPI_NUMBER",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="en",
        )


class DateOfBirthRecognizer(PatternRecognizer):
    """Recognizer for Date of Birth fields."""

    PATTERNS = [
        Pattern(
            "DOB_WITH_LABEL",
            r"(?:DOB|Date\s*of\s*Birth|Birth\s*Date)\s*[:#]?\s*\d{1,2}[/-]\d{1,2}[/-]\d{2,4}",
            0.90,
        ),
    ]

    CONTEXT = ["dob", "birth", "born", "age", "birthday"]

    def __init__(self):
        super().__init__(
            supported_entity="DATE_OF_BIRTH",
            patterns=self.PATTERNS,
            context=self.CONTEXT,
            supported_language="en",
        )


def get_custom_recognizers() -> list:
    """Return all custom healthcare recognizers."""
    return [
        MedicalRecordRecognizer(),
        InsuranceIDRecognizer(),
        DEANumberRecognizer(),
        NPIRecognizer(),
        DateOfBirthRecognizer(),
    ]


def register_custom_recognizers(analyzer: AnalyzerEngine) -> AnalyzerEngine:
    """Register all custom recognizers with the Presidio analyzer."""
    for recognizer in get_custom_recognizers():
        analyzer.registry.add_recognizer(recognizer)
    return analyzer
