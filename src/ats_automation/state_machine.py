from __future__ import annotations

from .enums import ApplicationState


class InvalidTransitionError(ValueError):
    pass


ALLOWED_TRANSITIONS: dict[ApplicationState, frozenset[ApplicationState]] = {
    ApplicationState.DISCOVERED: frozenset(
        {ApplicationState.SCREENED, ApplicationState.BLOCKED, ApplicationState.WITHDRAWN}
    ),
    ApplicationState.SCREENED: frozenset(
        {ApplicationState.ELIGIBLE, ApplicationState.BLOCKED, ApplicationState.WITHDRAWN}
    ),
    ApplicationState.ELIGIBLE: frozenset(
        {ApplicationState.PREPARING, ApplicationState.WITHDRAWN}
    ),
    ApplicationState.PREPARING: frozenset(
        {
            ApplicationState.AUTH_PENDING,
            ApplicationState.PREPARED,
            ApplicationState.BLOCKED,
            ApplicationState.FAILED,
        }
    ),
    ApplicationState.AUTH_PENDING: frozenset(
        {
            ApplicationState.PREPARING,
            ApplicationState.PREPARED,
            ApplicationState.BLOCKED,
            ApplicationState.FAILED,
        }
    ),
    ApplicationState.PREPARED: frozenset(
        {ApplicationState.APPROVAL_PENDING, ApplicationState.WITHDRAWN}
    ),
    ApplicationState.APPROVAL_PENDING: frozenset(
        {ApplicationState.SUBMITTING, ApplicationState.PREPARED, ApplicationState.WITHDRAWN}
    ),
    ApplicationState.SUBMITTING: frozenset(
        {
            ApplicationState.SUBMITTED,
            ApplicationState.SUBMISSION_UNKNOWN,
            ApplicationState.BLOCKED,
            ApplicationState.FAILED,
        }
    ),
    ApplicationState.SUBMISSION_UNKNOWN: frozenset(
        {ApplicationState.SUBMITTED, ApplicationState.WITHDRAWN}
    ),
    ApplicationState.BLOCKED: frozenset(
        {ApplicationState.PREPARING, ApplicationState.WITHDRAWN}
    ),
    ApplicationState.FAILED: frozenset(
        {ApplicationState.PREPARING, ApplicationState.WITHDRAWN}
    ),
    ApplicationState.SUBMITTED: frozenset(),
    ApplicationState.WITHDRAWN: frozenset(),
}


def validate_transition(current: ApplicationState, target: ApplicationState) -> None:
    if target not in ALLOWED_TRANSITIONS[current]:
        raise InvalidTransitionError(f"invalid application transition: {current} -> {target}")

