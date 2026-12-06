import sqlite3
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from appointment_assistant.api import create_app
from appointment_assistant.store import BookingStore
from appointment_assistant.tools import check_availability


class AppointmentAssistantTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "test.sqlite3"
        self.app = create_app(self.database)
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        self.client.close()
        self.temp_dir.cleanup()

    def chat(self, conversation_id: str, message: str):
        return self.client.post(
            "/chat",
            json={"conversation_id": conversation_id, "message": message},
        )

    def test_booking_requires_confirmation_and_can_be_recalled(self) -> None:
        offered = self.chat(
            "confirm-flow",
            "Book a consultation on 2027-01-05 at 10:00",
        )
        self.assertEqual(offered.json()["status"], "awaiting_confirmation")
        self.assertIn("check_availability", offered.json()["actions"])

        confirmed = self.chat("confirm-flow", "yes")
        self.assertEqual(confirmed.json()["status"], "booked")
        self.assertIn("create_booking", confirmed.json()["actions"])

        recalled = self.chat("confirm-flow", "What did I book?")
        self.assertEqual(recalled.json()["status"], "booking_recalled")
        self.assertIn("consultation on 2027-01-05 at 10:00", recalled.json()["reply"])

    def test_slot_filling_retains_context_across_turns(self) -> None:
        first = self.chat("slot-flow", "I need a haircut")
        self.assertEqual(first.json()["status"], "collecting_slots")
        self.assertIn("date", first.json()["reply"].lower())

        second = self.chat("slot-flow", "2027-01-06")
        self.assertEqual(second.json()["status"], "collecting_slots")
        self.assertIn("time", second.json()["reply"].lower())

        third = self.chat("slot-flow", "11:00")
        self.assertEqual(third.json()["status"], "awaiting_confirmation")
        state = self.client.get("/conversations/slot-flow").json()
        self.assertEqual(state["service"], "haircut")
        self.assertEqual(state["appointment_date"], "2027-01-06")
        self.assertEqual(state["appointment_time"], "11:00")

    def test_weekend_slot_is_rejected_with_alternatives(self) -> None:
        response = self.chat(
            "weekend-flow",
            "Book a check-up on 2027-01-10 at 10:00",
        )
        self.assertEqual(response.json()["status"], "unavailable")
        self.assertIn("Monday through Friday", response.json()["reply"])
        self.assertIn("2027-01-11", response.json()["reply"])
        self.assertIsNone(self.app.state.store.get_latest_booking("weekend-flow"))

    def test_declining_confirmation_does_not_create_booking(self) -> None:
        offered = self.chat(
            "declined-flow",
            "Book a consultation on 2027-01-12 at 14:30",
        )
        self.assertEqual(offered.json()["status"], "awaiting_confirmation")

        declined = self.chat("declined-flow", "no")
        self.assertEqual(declined.json()["status"], "cancelled")
        self.assertIsNone(self.app.state.store.get_latest_booking("declined-flow"))

    def test_changing_time_rechecks_before_confirmation(self) -> None:
        offered = self.chat(
            "change-time-flow",
            "Book a consultation on 2027-01-05 at 10:00",
        )
        self.assertEqual(offered.json()["status"], "awaiting_confirmation")

        changed = self.chat("change-time-flow", "Actually, 11:00 works better")
        self.assertEqual(changed.json()["status"], "awaiting_confirmation")
        self.assertIn("11:00", changed.json()["reply"])
        state = self.client.get("/conversations/change-time-flow").json()
        self.assertEqual(state["appointment_time"], "11:00")
        self.assertEqual(state["pending_confirmation"], 1)
        self.assertIsNone(
            self.app.state.store.get_latest_booking("change-time-flow")
        )

        confirmed = self.chat("change-time-flow", "yes")
        self.assertEqual(confirmed.json()["status"], "booked")
        booking = self.app.state.store.get_latest_booking("change-time-flow")
        self.assertEqual(booking["appointment_time"], "11:00")

    def test_a_confirmed_slot_cannot_be_double_booked(self) -> None:
        first = self.chat(
            "first-customer",
            "Book a consultation on 2027-01-07 at 10:00",
        )
        self.assertEqual(first.json()["status"], "awaiting_confirmation")
        self.assertEqual(self.chat("first-customer", "yes").json()["status"], "booked")

        second = self.chat(
            "second-customer",
            "Book a haircut on 2027-01-07 at 10:00",
        )
        self.assertEqual(second.json()["status"], "unavailable")
        self.assertIn("already been booked", second.json()["reply"])

    def test_state_survives_app_recreation(self) -> None:
        self.chat("persistent-flow", "I need a consultation")
        self.client.close()
        self.app = create_app(self.database)
        self.client = TestClient(self.app)

        response = self.chat("persistent-flow", "2027-01-08")
        self.assertEqual(response.json()["status"], "collecting_slots")
        self.assertIn("time", response.json()["reply"].lower())
        state = self.client.get("/conversations/persistent-flow").json()
        self.assertEqual(state["service"], "consultation")
        self.assertEqual(state["appointment_date"], "2027-01-08")

    def test_twelve_hour_time_is_normalized(self) -> None:
        response = self.chat(
            "twelve-hour-time",
            "Book a check-up on 2027-01-08 at 2:30 PM",
        )
        self.assertEqual(response.json()["status"], "awaiting_confirmation")
        state = self.client.get("/conversations/twelve-hour-time").json()
        self.assertEqual(state["appointment_time"], "14:30")

    def test_invalid_calendar_date_is_rejected(self) -> None:
        response = self.chat(
            "invalid-date",
            "Book a consultation on 2027-02-30 at 10:00",
        )
        self.assertEqual(response.json()["status"], "invalid_input")
        self.assertIn("date is invalid", response.json()["reply"])

    def test_unsupported_service_is_not_booked(self) -> None:
        response = self.chat(
            "unsupported-service",
            "Book a massage on 2027-01-05 at 10:00",
        )
        self.assertEqual(response.json()["status"], "collecting_slots")
        self.assertIn("consultation, check-up, or haircut", response.json()["reply"])

    def test_blank_message_is_rejected(self) -> None:
        response = self.chat("blank-input", "   ")
        self.assertEqual(response.status_code, 422)

    def test_api_rejects_invalid_conversation_id(self) -> None:
        response = self.client.post(
            "/chat",
            json={
                "conversation_id": "bad id with spaces",
                "message": "I need a consultation",
            },
        )
        self.assertEqual(response.status_code, 422)

    def test_api_rejects_overlong_message(self) -> None:
        response = self.chat("long-message", "x" * 1001)
        self.assertEqual(response.status_code, 422)

    def test_store_round_trips_pending_booking_state(self) -> None:
        store = self.app.state.store
        store.save_conversation(
            "store-round-trip",
            "consultation",
            "2027-01-05",
            "10:00",
            True,
        )

        reopened_store = BookingStore(self.database)
        state = reopened_store.get_conversation("store-round-trip")
        self.assertIsNotNone(state)
        self.assertEqual(state["service"], "consultation")
        self.assertEqual(state["appointment_date"], "2027-01-05")
        self.assertEqual(state["appointment_time"], "10:00")
        self.assertEqual(state["pending_confirmation"], 1)

    def test_store_rejects_duplicate_date_time(self) -> None:
        store = self.app.state.store
        store.create_booking(
            "first-customer",
            "consultation",
            "2027-01-05",
            "10:00",
        )

        with self.assertRaises(sqlite3.IntegrityError):
            store.create_booking(
                "second-customer",
                "haircut",
                "2027-01-05",
                "10:00",
            )

    def test_availability_enforces_opening_hour_boundaries(self) -> None:
        store = self.app.state.store
        opening_slot = check_availability(
            store, "consultation", "2027-01-05", "09:00"
        )
        closing_slot = check_availability(
            store, "consultation", "2027-01-05", "17:00"
        )
        fractional_slot = check_availability(
            store, "consultation", "2027-01-05", "09:00:00.5"
        )

        self.assertTrue(opening_slot.available)
        self.assertFalse(closing_slot.available)
        self.assertIn("outside opening hours", closing_slot.reason)
        self.assertFalse(fractional_slot.available)

    def test_availability_alternatives_are_ordered_and_limited(self) -> None:
        result = check_availability(
            self.app.state.store, "check-up", "2027-01-10", "10:00"
        )

        self.assertFalse(result.available)
        self.assertEqual(
            result.suggested_slots,
            (
                ("2027-01-11", "09:00"),
                ("2027-01-11", "09:30"),
                ("2027-01-11", "10:00"),
            ),
        )

    def test_availability_alternatives_skip_booked_slots(self) -> None:
        store = self.app.state.store
        store.create_booking(
            "occupied",
            "consultation",
            "2027-01-11",
            "09:00",
        )
        result = check_availability(
            store, "check-up", "2027-01-10", "10:00"
        )

        self.assertFalse(result.available)
        self.assertNotIn(("2027-01-11", "09:00"), result.suggested_slots)
        self.assertIn(("2027-01-11", "09:30"), result.suggested_slots)

    def test_start_over_clears_pending_booking(self) -> None:
        offered = self.chat(
            "reset-flow",
            "Book a haircut on 2027-01-15 at 10:00",
        )
        self.assertEqual(offered.json()["status"], "awaiting_confirmation")

        reset = self.chat("reset-flow", "start over")
        self.assertEqual(reset.json()["status"], "reset")
        self.assertIn("clear_conversation_state", reset.json()["actions"])
        state = self.client.get("/conversations/reset-flow").json()
        self.assertIsNone(state["service"])
        self.assertIsNone(state["appointment_date"])
        self.assertIsNone(state["appointment_time"])
        self.assertEqual(state["pending_confirmation"], 0)
        self.assertIsNone(self.app.state.store.get_latest_booking("reset-flow"))


if __name__ == "__main__":
    unittest.main()
