# Lab 5 — Build and Check

## 1. What Was Built

A working vertical slice of the main use case UC2 — Rent Bike was implemented.

The application provides a `POST /rentals` endpoint that accepts a customer ID and a bicycle ID, checks bicycle availability, simulates payment processing and stores a successful rental in an SQLite database.

The implementation consists of:

| File | Responsibility | Model it follows |
|---|---|---|
| `src/api.py` | HTTP API and rental processing | UC2 use case (Lab 1), sequence diagram (Lab 3), API container (Lab 4) |
| `src/db.py` | SQLite database creation, tables and demo data | ERD and mapping table (Lab 2), Database container (Lab 4) |
| `src/state_machine.py` | Rental state transitions | RentalStatus (Lab 2), State Machine and State-Event Table (Lab 3) |
| `tests/test_api.py` | Automated tests for rental operations | UC2 main scenario and extensions (Lab 1) |
| `tests/test_state_machine.py` | Automated tests for allowed and rejected transitions | State Machine and State-Event Table (Lab 3) |

The database contains five tables: `customers`, `operators`, `bicycles`, `rentals` and `payments`.

The Payment Provider is simulated locally. No real payment transactions are performed.

## 2. How to Run It

### Requirements

- Python 3.10 or newer
- SQLite (included with Python)
- No additional Python packages are required.

### Start the API

From the repository root, run:

```powershell
python src/api.py
```

The application initializes the SQLite database, inserts demo data if needed and starts the API at:

`http://127.0.0.1:8000`

The main endpoint is:

`POST /rentals`

### Successful rental request

Open a second terminal and run:

```powershell
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/rentals" -ContentType "application/json" -Body '{"customer_id":1,"bicycle_id":1}'
```

A successful request returns `201 Created` and the rental information, including its ID, customer ID, bicycle ID, amount and status `Active`.

### Unavailable bicycle

```powershell
try {
    Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/rentals" -ContentType "application/json" -Body '{"customer_id":2,"bicycle_id":1}'
}
catch {
    $_.ErrorDetails.Message
}
```

The system returns `409 Conflict` because the bicycle already has an active rental.

### Declined payment

```powershell
try {
    Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/rentals" -ContentType "application/json" -Body '{"customer_id":2,"bicycle_id":2,"payment_result":"declined"}'
}
catch {
    $_.ErrorDetails.Message
}
```

The system cancels the pending request and does not create a rental record.

### Payment timeout

```powershell
try {
    Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/rentals" -ContentType "application/json" -Body '{"customer_id":2,"bicycle_id":3,"payment_result":"timeout"}'
}
catch {
    $_.ErrorDetails.Message
}
```

The system returns `408 Request Timeout` and cancels the pending request.

### Run automated tests

From the repository root, run:

```powershell
python -m unittest discover -s tests -v
```

The tests cover rental creation, bicycle availability, declined payments, payment timeouts and state machine transitions.

**Test result:** 12 tests passed.

Press `Ctrl + C` in the API terminal to stop the server.

The local database file `bike_rental.db` is created automatically and is excluded from Git using `.gitignore`.

## 3. The State Machine in the Code

The rental lifecycle is implemented in one place: `src/state_machine.py`, in the `transition()` function.

The implemented transitions are:

| Current state | Event | Condition | Next state |
|---|---|---|---|
| Requested | paymentConfirmed | Bicycle available | Active |
| Requested | paymentConfirmed | Bicycle unavailable | Cancelled |
| Requested | paymentDeclined | — | Cancelled |
| Requested | timeout | — | Cancelled |
| Active | bicycleReturned | — | Completed |
| Active | paymentConfirmed | Duplicate confirmation | Active |

```python
if current_state == "Requested":
    if event == "paymentConfirmed":
        if bicycle_available is None:
            raise ValueError(
                "Bicycle availability must be provided."
            )
        if bicycle_available:
            return "Active"
        return "Cancelled"
    if event == "paymentDeclined":
        return "Cancelled"
    if event == "timeout":
        return "Cancelled"
```

The function rejects events that are not allowed in the current state by raising `InvalidTransition`.

The state machine tests check the allowed transitions and verify that undefined transitions are rejected.

## 4. Code Against the Models

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | Lab 1: UC2 main success scenario — payment is confirmed and a rental is created. | `POST /rentals` processes the request, confirms the simulated payment and stores the rental in SQLite. | Convergence | — |
| 2 | Lab 1: Extension 4a — the selected bicycle is no longer available. | The API checks for an active rental and returns `409 Conflict` without creating another rental. | Convergence | — |
| 3 | Lab 1: Extension 7a — declined payment must not create a rental. | A declined payment changes the request to `Cancelled`; no rental record is inserted. | Convergence | — |
| 4 | Lab 1: The customer is registered and signed in before renting. | The API checks that the customer exists, but does not implement user authentication or sign-in. | Absence | Accepted: authentication is outside the implemented rental operation. |
| 5 | Lab 2: The ERD defines customers, operators, bicycles, rentals and payments. | SQLite contains all five corresponding tables, primary keys and foreign keys. The payment-to-rental relationship uses a UNIQUE foreign key. | Convergence | — |
| 6 | Lab 2: RentalStatus contains Requested, Active, Completed and Cancelled. | These states are checked in the database and handled by `src/state_machine.py`. | Convergence | — |
| 7 | Lab 3: The State Machine defines rental state transitions and rejected events. | The `transition()` function contains the transition logic, and automated tests check allowed and rejected transitions. | Convergence | — |
| 8 | Lab 3: A request expires after 15 minutes without payment. | The API accepts a simulated `timeout` result and returns `408`. It does not run a real 15-minute timer. | Divergence | Accepted: the timeout outcome is simulated for this demonstration. |
| 9 | Lab 3: An active rental can become Completed when the bicycle is returned. | The state machine supports the `bicycleReturned` transition, but a separate HTTP return endpoint is not implemented. | Absence | Accepted: this implementation focuses on the main rental creation operation. |
| 10 | Lab 4: The Container View includes Web App, API and Database. | The API and SQLite database are implemented. Requests are sent directly to the API during testing; a separate Web App is not implemented. | Absence | Accepted: the selected vertical slice does not require a graphical interface. |
| 11 | Lab 4: Payment Provider is an external system. | Payment and refund operations are represented by local simulation functions. No real external payment service is connected. | Divergence | Accepted: the external service is simulated for the laboratory. |

## 5. What the Comparison Showed

The implementation follows the main rental scenario from Lab 1, uses the database structure and rental states from Lab 2, and keeps the state transition logic in one place as required by Lab 3. The API and database correspond to the containers defined in Lab 4.

Some model elements, such as the Web App, authentication and the real Payment Provider integration, are not implemented because this laboratory focuses on one working vertical slice. The 15-minute timeout is also simulated rather than measured by a real timer. These differences are documented and accepted for the scope of this implementation.