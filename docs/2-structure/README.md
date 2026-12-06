# Lab 2 — Structure and Data

## 1. Class Diagram

```mermaid
classDiagram
    direction LR

    class Customer {
        name
        email
    }

    class Operator {
        name
        email
    }

    class Bicycle {
        brand
        model
        hourlyRate
    }

    class Rental {
        startDate
        endDate
        price
        status: RentalStatus
    }

    class Payment {
        amount
        paidAt
        confirmed
    }

    class RentalStatus {
        <<enumeration>>
        Requested
        Active
        Completed
        Cancelled
    }

    Customer "1" --> "0..*" Rental : makes
    Bicycle "1" --> "0..*" Rental : is rented in
    Operator "0..1" --> "0..*" Rental : manages
    Rental "1" --> "0..1" Payment : has
    Rental --> RentalStatus : has status
```

## 2. Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    CUSTOMERS {
        integer customer_id PK
        text name
        text email
    }

    OPERATORS {
        integer operator_id PK
        text name
        text email
    }

    BICYCLES {
        integer bicycle_id PK
        text brand
        text model
        real hourly_rate
    }

    RENTALS {
        integer rental_id PK
        integer customer_id FK
        integer bicycle_id FK
        integer operator_id FK
        date start_date
        date end_date
        real price
        text status
    }

    PAYMENTS {
        integer payment_id PK
        integer rental_id FK, UK
        real amount
        date paid_at
        boolean confirmed
    }

    CUSTOMERS ||--o{ RENTALS : makes
    BICYCLES ||--o{ RENTALS : included_in
    OPERATORS o|--o{ RENTALS : manages
    RENTALS ||--o| PAYMENTS : has
```

## 3. Mapping Table

| Class diagram | ERD | Rule used |
|---|---|---|
| Customer | customers | A class becomes a table; a primary key is added. |
| Operator | operators | A class becomes a table; a primary key is added. |
| Bicycle | bicycles | A class becomes a table; simple attributes become columns. |
| Rental | rentals | A one-to-many relationship is represented by a foreign key on the many side. |
| Payment | payments | A one-to-zero-or-one relationship is represented by a foreign key with a UNIQUE constraint. |
| RentalStatus | rentals.status | An enumeration becomes a column with a fixed list of allowed values. |

## 4. Rule That Keys Cannot Enforce

**Business rule:** A customer can rent only an available bicycle.

This rule cannot be enforced by primary keys or foreign keys alone because bicycle availability depends on the current state of other rental records.

**Where it is enforced:** The application checks bicycle availability before creating a rental. The availability check and rental creation must be performed in one transaction to prevent two customers from renting the same bicycle at the same time.
