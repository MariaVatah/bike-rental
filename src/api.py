import json
import sqlite3
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

from db import DB_PATH, get_connection, initialize_database
from state_machine import transition


def simulate_payment(payment_result):
    """Simulate a response from the external Payment Provider."""
    print(f"Payment Provider response: {payment_result}")

    if payment_result == "confirmed":
        return True

    if payment_result in ("declined", "timeout"):
        return False

    raise ValueError("Invalid payment result.")


def simulate_refund():
    """Simulate a refund request to the Payment Provider."""
    print("Payment Provider: refund requested.")


def create_rental(
    customer_id,
    bicycle_id,
    payment_result="confirmed",
    operator_id=None,
    db_path=DB_PATH,
):
    """Process a rental request and save a successful rental."""

    if (
        isinstance(customer_id, bool)
        or not isinstance(customer_id, int)
        or isinstance(bicycle_id, bool)
        or not isinstance(bicycle_id, int)
    ):
        return {"error": "Customer ID and bicycle ID must be integers."}, 400

    if payment_result not in ("confirmed", "declined", "timeout"):
        return {"error": "Invalid payment result."}, 400

    connection = get_connection(db_path)

    try:
        customer = connection.execute(
            "SELECT customer_id FROM customers WHERE customer_id = ?",
            (customer_id,),
        ).fetchone()

        if customer is None:
            return {"error": "Customer not found."}, 404

        bicycle = connection.execute(
            """
            SELECT bicycle_id, hourly_rate
            FROM bicycles
            WHERE bicycle_id = ?
            """,
            (bicycle_id,),
        ).fetchone()

        if bicycle is None:
            return {"error": "Bicycle not found."}, 404

        if operator_id is not None:
            operator = connection.execute(
                "SELECT operator_id FROM operators WHERE operator_id = ?",
                (operator_id,),
            ).fetchone()

            if operator is None:
                return {"error": "Operator not found."}, 404

        active_rental = connection.execute(
            """
            SELECT rental_id
            FROM rentals
            WHERE bicycle_id = ? AND status = 'Active'
            """,
            (bicycle_id,),
        ).fetchone()

        if active_rental is not None:
            return {"error": "Bicycle is not available."}, 409

        current_state = "Requested"

        if payment_result == "timeout":
            next_state = transition(current_state, "timeout")
            print(f"Rental request expired: {next_state}")

            return {
                "error": "Payment timeout. Rental request cancelled.",
                "status": next_state,
            }, 408

        payment_confirmed = simulate_payment(payment_result)

        if not payment_confirmed:
            next_state = transition(current_state, "paymentDeclined")

            return {
                "error": "Payment declined. Rental request cancelled.",
                "status": next_state,
            }, 402

        connection.execute("BEGIN IMMEDIATE")

        active_rental = connection.execute(
            """
            SELECT rental_id
            FROM rentals
            WHERE bicycle_id = ? AND status = 'Active'
            """,
            (bicycle_id,),
        ).fetchone()

        if active_rental is not None:
            connection.rollback()
            transition(
                current_state,
                "paymentConfirmed",
                bicycle_available=False,
            )
            simulate_refund()

            return {
                "error": "Bicycle is no longer available. Payment refunded.",
                "refund": "requested",
                "status": "Cancelled",
            }, 409

        next_state = transition(
            current_state,
            "paymentConfirmed",
            bicycle_available=True,
        )

        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        amount = float(bicycle["hourly_rate"])

        cursor = connection.execute(
            """
            INSERT INTO rentals (
                customer_id,
                bicycle_id,
                operator_id,
                start_date,
                end_date,
                status
            )
            VALUES (?, ?, ?, ?, NULL, ?)
            """,
            (
                customer_id,
                bicycle_id,
                operator_id,
                now,
                next_state,
            ),
        )

        rental_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO payments (
                rental_id,
                amount,
                paid_at,
                confirmed
            )
            VALUES (?, ?, ?, ?)
            """,
            (rental_id, amount, now, True),
        )

        connection.commit()

        return {
            "message": "Rental created successfully.",
            "rental_id": rental_id,
            "customer_id": customer_id,
            "bicycle_id": bicycle_id,
            "amount": amount,
            "status": next_state,
        }, 201

    except sqlite3.IntegrityError:
        connection.rollback()
        simulate_refund()

        return {
            "error": "Rental could not be created because the bicycle is unavailable.",
            "refund": "requested",
            "status": "Cancelled",
        }, 409

    finally:
        connection.close()


class RentalHandler(BaseHTTPRequestHandler):

    def send_json(self, status_code, data):
        response = json.dumps(data).encode("utf-8")

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def do_POST(self):
        if self.path != "/rentals":
            self.send_json(404, {"error": "Endpoint not found."})
            return

        try:
            content_length = int(self.headers.get("Content-Length", 0))

            if content_length <= 0 or content_length > 10000:
                self.send_json(400, {"error": "Invalid request size."})
                return

            request_data = json.loads(
                self.rfile.read(content_length).decode("utf-8")
            )

            if not isinstance(request_data, dict):
                self.send_json(400, {"error": "JSON object expected."})
                return

            result, status_code = create_rental(
                customer_id=request_data.get("customer_id"),
                bicycle_id=request_data.get("bicycle_id"),
                payment_result=request_data.get(
                    "payment_result", "confirmed"
                ),
                operator_id=request_data.get("operator_id"),
            )

            self.send_json(status_code, result)

        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            self.send_json(400, {"error": "Invalid JSON request."})

    def log_message(self, format, *args):
        print(format % args)


def run_server():
    initialize_database()

    server = HTTPServer(("127.0.0.1", 8000), RentalHandler)

    print("Bike Rental API is running at http://127.0.0.1:8000")
    print("Endpoint: POST /rentals")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()