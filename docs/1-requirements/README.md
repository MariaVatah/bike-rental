# Lab 1 — Requirements

## Use Case Diagram

![Use Case Diagram](use-case-diagram.svg)

## Actors

| Actor | Kind | What they want from the system |
|---|---|---|
| Customer | Primary, a person | Browse available bicycles, rent a bicycle and return it |
| Operator | Primary, a person | Manage rentals and bicycle availability |
| Payment Provider | Supporting, an external system | Process rental payments |

## Use Case Specification: UC2 — Rent Bike

### Primary actor
Customer

### Level
User goal

### Preconditions
The customer is registered and signed in. At least one bicycle is available.

### Success guarantee
A rental is created and stored in the system. The bicycle is marked as unavailable. The payment is confirmed.

### Main success scenario

1. The customer opens the list of available bicycles.
2. The system displays available bicycles.
3. The customer selects a bicycle.
4. The system displays the bicycle details and rental price.
5. The customer confirms the rental.
6. The system sends a payment request to the Payment Provider.
7. The Payment Provider confirms the payment.
8. The system creates the rental and marks the bicycle as unavailable.
9. The system displays the rental confirmation to the customer.

### Extensions

- **4a.** The selected bicycle is no longer available. The system informs the customer and asks them to choose another bicycle. The use case continues at step 1.
- **7a.** The payment is declined. The system informs the customer and does not create the rental. The use case ends.
