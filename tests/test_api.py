import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

from api import create_rental
from db import get_connection, initialize_database


class RentalApiTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        initialize_database(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def get_rental_count(self):
        connection = get_connection(self.db_path)
        try:
            row = connection.execute(
                "SELECT COUNT(*) AS total FROM rentals"
            ).fetchone()
            return row["total"]
        finally:
            connection.close()

    def test_successful_rental_is_saved(self):
        result, status_code = create_rental(
            customer_id=1,
            bicycle_id=1,
            db_path=self.db_path,
        )

        self.assertEqual(status_code, 201)
        self.assertEqual(result["status"], "Active")
        self.assertEqual(self.get_rental_count(), 1)

    def test_unavailable_bicycle_is_rejected(self):
        create_rental(
            customer_id=1,
            bicycle_id=1,
            db_path=self.db_path,
        )

        result, status_code = create_rental(
            customer_id=2,
            bicycle_id=1,
            db_path=self.db_path,
        )

        self.assertEqual(status_code, 409)
        self.assertIn("error", result)
        self.assertEqual(self.get_rental_count(), 1)

    def test_declined_payment_does_not_create_rental(self):
        result, status_code = create_rental(
            customer_id=1,
            bicycle_id=2,
            payment_result="declined",
            db_path=self.db_path,
        )

        self.assertEqual(status_code, 402)
        self.assertEqual(result["status"], "Cancelled")
        self.assertEqual(self.get_rental_count(), 0)

    def test_payment_timeout_does_not_create_rental(self):
        result, status_code = create_rental(
            customer_id=1,
            bicycle_id=2,
            payment_result="timeout",
            db_path=self.db_path,
        )

        self.assertEqual(status_code, 408)
        self.assertEqual(result["status"], "Cancelled")
        self.assertEqual(self.get_rental_count(), 0)

    def test_unknown_customer_is_rejected(self):
        result, status_code = create_rental(
            customer_id=999,
            bicycle_id=1,
            db_path=self.db_path,
        )

        self.assertEqual(status_code, 404)
        self.assertEqual(self.get_rental_count(), 0)


if __name__ == "__main__":
    unittest.main()