"""Secret-safe ATS application workflow foundation."""

from .enums import AccountState, ApplicationState, AuthAction, EventType
from .eligibility import EligibilityEngine, EligibilityPolicy, EligibilityStatus
from .preflight import PreflightAction, PreflightService
from .service import WorkflowService

__all__ = [
    "AccountState",
    "ApplicationState",
    "AuthAction",
    "EligibilityEngine",
    "EligibilityPolicy",
    "EligibilityStatus",
    "EventType",
    "PreflightAction",
    "PreflightService",
    "WorkflowService",
]
__version__ = "0.4.0"
