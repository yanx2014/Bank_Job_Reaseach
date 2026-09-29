from __future__ import annotations

import unittest

from ats_automation.enums import ApplicationState
from ats_automation.state_machine import InvalidTransitionError, validate_transition


class StateMachineTests(unittest.TestCase):
    def test_valid_preparation_path(self) -> None:
        path = [
            ApplicationState.DISCOVERED,
            ApplicationState.SCREENED,
            ApplicationState.ELIGIBLE,
            ApplicationState.PREPARING,
            ApplicationState.PREPARED,
            ApplicationState.APPROVAL_PENDING,
            ApplicationState.SUBMITTING,
            ApplicationState.SUBMITTED,
        ]
        for current, target in zip(path, path[1:]):
            validate_transition(current, target)

    def test_submitted_is_terminal(self) -> None:
        with self.assertRaises(InvalidTransitionError):
            validate_transition(ApplicationState.SUBMITTED, ApplicationState.PREPARING)

    def test_cannot_skip_approval(self) -> None:
        with self.assertRaises(InvalidTransitionError):
            validate_transition(ApplicationState.PREPARED, ApplicationState.SUBMITTING)

    def test_unknown_submission_cannot_be_retried_automatically(self) -> None:
        with self.assertRaises(InvalidTransitionError):
            validate_transition(
                ApplicationState.SUBMISSION_UNKNOWN,
                ApplicationState.SUBMITTING,
            )
        validate_transition(
            ApplicationState.SUBMISSION_UNKNOWN,
            ApplicationState.SUBMITTED,
        )


if __name__ == "__main__":
    unittest.main()
