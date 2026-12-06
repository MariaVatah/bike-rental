# Lab 3 — Behavior

## 1. Sequence Diagram

```mermaid
sequenceDiagram
    actor Customer
    participant WebApp as Web App
    participant API
    participant DB as Database
    participant PaymentProvider as Payment Provider

    loop Until an available bicycle is selected
        Customer->>WebApp: Open available bicycles
        WebApp->>API: Request available bicycles
        API->>DB: Find available bicycles
        DB-->>API: Return available bicycles
        API-->>WebApp: Return bicycle list
        WebApp-->>Customer: Display available bicycles

        Customer->>WebApp: Select a bicycle
        WebApp->>API: Request bicycle details
        API->>DB: Check availability and get details

        alt Bicycle is no longer available
            DB-->>API: Bicycle unavailable
            API-->>WebApp: Return unavailable result
            WebApp-->>Customer: Ask customer to choose another bicycle
        else Bicycle is available
            DB-->>API: Return bicycle details and price
            API-->>WebApp: Return bicycle details and price
            WebApp-->>Customer: Display bicycle details and rental price
        end
    end

    Customer->>WebApp: Confirm rental
    WebApp->>API: Submit rental request
    API->>API: Create temporary request with status Requested
    API-->>WebApp: Request accepted and payment pending
    WebApp-->>Customer: Display payment pending message
    Note over API,DB: Temporary request exists in memory. No Rental database record is created yet.

    API-)PaymentProvider: Request payment

    alt Payment response received
        alt Payment is confirmed
            PaymentProvider-->>API: Payment confirmed
            API->>DB: Atomically check bicycle availability

            alt Bicycle is still available
                DB-->>API: Bicycle available
                API->>DB: Create Rental as Active and reserve bicycle
                DB-->>API: Rental created and bicycle reserved
                API-->>WebApp: Return rental confirmation
                WebApp-->>Customer: Display rental confirmation
            else Bicycle is no longer available
                DB-->>API: Bicycle unavailable
                API->>PaymentProvider: Request refund
                PaymentProvider-->>API: Refund accepted
                API->>API: Cancel temporary rental request
                API-->>WebApp: Return unavailable result and refund information
                WebApp-->>Customer: Inform customer about cancellation and refund
            end

        else Payment is declined
            PaymentProvider-->>API: Payment declined
            API->>API: Cancel temporary rental request
            API-->>WebApp: Return payment failure
            WebApp-->>Customer: Display payment declined message
        end

    else No payment response within 15 minutes
        API->>PaymentProvider: Cancel payment request
        PaymentProvider-->>API: Cancellation acknowledged
        API->>API: Expire temporary rental request
        API-->>WebApp: Return request expiration
        WebApp-->>Customer: Display request expired message
    end
```

### Use Case Step Mapping

| UC2 step | Corresponding messages in the sequence diagram |
|---|---|
| 1–2 | Customer opens the list of available bicycles; Web App requests and displays the available bicycles. |
| 3 | Customer selects a bicycle. |
| 4 | System checks availability and displays bicycle details and rental price. |
| 4a | Bicycle is unavailable; the system asks the customer to choose another bicycle. |
| 5 | Customer confirms the rental and submits a rental request. |
| 6 | API sends a payment request to Payment Provider. |
| 7 | Payment Provider confirms the payment. |
| 7a | Payment Provider declines the payment; the temporary request is cancelled and no Rental database record is created. |
| 8 | After payment confirmation and successful availability check, the system creates and stores the Rental and marks the bicycle as unavailable. |
| 9 | System displays the rental confirmation. |
| Additional timeout rule | If payment is not received within 15 minutes, the payment request and temporary rental request are cancelled. |

The availability check before creating the Rental is performed atomically to prevent two customers from renting the same bicycle at the same time.

## 2. State Machine

The State Machine describes the rental request workflow using the four RentalStatus values defined in Lab 2.

The Requested state represents a temporary rental request while payment is being processed. This request exists in the application's memory and is not yet stored as a Rental database record. The Rental record is created only after payment is confirmed and bicycle availability is successfully checked.

```mermaid
stateDiagram-v2
    direction LR

    [*] --> Requested : rentalRequested / createTemporaryRequest

    Requested --> Active : paymentConfirmed [bicycleAvailable] / createRentalAndReserveBicycle
    Requested --> Cancelled : paymentConfirmed [not bicycleAvailable] / refundPaymentAndCancelRequest
    Requested --> Cancelled : paymentDeclined / cancelRequest
    Requested --> Cancelled : after(15 minutes) / expireRequestAndCancelPayment

    Active --> Active : paymentConfirmed [duplicate] / ignoreDuplicatePayment
    Active --> Completed : bicycleReturned / markBicycleAvailable

    Completed --> [*]
    Cancelled --> [*]
```

**Time rule:** Payment must be completed within 15 minutes after a rental request. Otherwise, the temporary request expires and its status changes to Cancelled. The 15-minute interval is a design assumption for this system. The timeout cancellation is completed after the Payment Provider confirms cancellation of the payment request.

## 3. State-Event Table

The `rentalRequested` event is not included because it creates the temporary rental request. Before this event, the request has no state.

| State | paymentConfirmed | paymentDeclined | after(15 minutes) | bicycleReturned |
|---|---|---|---|---|
| Requested | → Active [bicycleAvailable] / createRentalAndReserveBicycle; → Cancelled [not bicycleAvailable] / refundPaymentAndCancelRequest | → Cancelled / cancelRequest | → Cancelled / expireRequestAndCancelPayment | reject |
| Active | → Active [duplicate] / ignoreDuplicatePayment | n/a | n/a | → Completed / markBicycleAvailable |
| Completed | n/a | n/a | n/a | reject |
| Cancelled | n/a | n/a | n/a | reject |

**Cell meanings:**
- `→ State` — transition to another state.
- `reject` — the event is not allowed and the user receives an error.
- `ignore` — the event can arrive, but nothing changes.
- `n/a` — the event is not expected in this state in the modeled workflow.

## 4. Findings

### F1 — Duplicate payment confirmation

**Cell:** Active × paymentConfirmed.

**What the table showed:** A payment confirmation may be received more than once. Processing the same confirmation repeatedly could cause duplicate operations or create more than one rental.

**Decision:** The system ignores duplicate payment confirmations after the first successful processing. The rental remains Active, and no additional rental or payment operation is created.

The State Machine represents this with a self-transition:

`Active --> Active : paymentConfirmed [duplicate] / ignoreDuplicatePayment`
