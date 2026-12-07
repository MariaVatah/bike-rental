import sys
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from state_machine import (
    transition,
    InvalidTransition,
    STATES,
)


class RentalStateMachineTests(unittest.TestCase):

    def test_requested_to_active(self):
        result = transition(
            "Requested",
            "paymentConfirmed",
            bicycle_available=True
        )
        self.assertEqual(result, "Active")

    def test_requested_to_cancelled_when_bicycle_unavailable(self):
        result = transition(
            "Requested",
            "paymentConfirmed",
            bicycle_available=False
        )
        self.assertEqual(result, "Cancelled")

    def test_payment_declined(self):
        result = transition("Requested", "paymentDeclined")
        self.assertEqual(result, "Cancelled")

    def test_payment_timeout(self):
        result = transition("Requested", "timeout")
        self.assertEqual(result, "Cancelled")

    def test_bicycle_returned(self):
        result = transition("Active", "bicycleReturned")
        self.assertEqual(result, "Completed")

    def test_duplicate_payment_confirmation(self):
        result = transition(
            "Active",
            "paymentConfirmed",
            duplicate=True
        )
        self.assertEqual(result, "Active")

    def test_undefined_transitions_are_rejected(self):
        events = {
            "paymentConfirmed",
            "paymentDeclined",
            "timeout",
            "bicycleReturned",
        }

        allowed_pairs = {
            ("Requested", "paymentConfirmed"),
            ("Requested", "paymentDeclined"),
            ("Requested", "timeout"),
            ("Active", "paymentConfirmed"),
            ("Active", "bicycleReturned"),
        }

        for state in STATES:
            for event in events:
                if (state, event) not in allowed_pairs:
                    with self.subTest(state=state, event=event):
                        with self.assertRaises(InvalidTransition):
                            transition(
                                state,
                                event,
                                bicycle_available=True,
                                duplicate=True
                            )


if __name__ == "__main__":
    unittest.main()