from .base import ATSAdapter, FieldInspection, FormSnapshot, ValidationIssue
from .greenhouse import GreenhouseAdapter
from .structured import AdapterError, BrowserIntegrationRequired, StructuredFormAdapter
from .successfactors import SuccessFactorsAdapter

__all__ = [
    "ATSAdapter",
    "AdapterError",
    "BrowserIntegrationRequired",
    "FieldInspection",
    "FormSnapshot",
    "GreenhouseAdapter",
    "StructuredFormAdapter",
    "SuccessFactorsAdapter",
    "ValidationIssue",
]
