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
    Bicycle "1" --> "0..*" Rental : is used in
    Operator "0..1" --> "0..*" Rental : manages
    Rental "1" --> "1" Payment : has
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
        timestamp start_date
        timestamp end_date
        text status
    }

    PAYMENTS {
        integer payment_id PK
        integer rental_id FK, UK
        real amount
        timestamp paid_at
        boolean confirmed
    }

    CUSTOMERS ||--o{ RENTALS : makes
    BICYCLES ||--o{ RENTALS : is_used_in
    OPERATORS o|--o{ RENTALS : manages
    RENTALS ||--|| PAYMENTS : has
```

## 3. Mapping Table

| Class diagram | ERD | Rule used |
|---|---|---|
| Customer | customers, customer_id PK | Class-to-table: each domain class becomes a table with a primary key. |
| Operator | operators, operator_id PK | Class-to-table: each domain class becomes a table with a primary key. |
| Bicycle | bicycles, bicycle_id PK | Class-to-table: each domain class becomes a table; simple attributes become columns. |
| Rental | rentals, rental_id PK | Class-to-table: each domain class becomes a table with a primary key. |
| Payment | payments, payment_id PK | Class-to-table: each domain class becomes a table with a primary key. |
| Customer "1" --> "0..*" Rental | rentals.customer_id FK | One-to-many: the foreign key is placed on the many side. |
| Bicycle "1" --> "0..*" Rental | rentals.bicycle_id FK | One-to-many: the foreign key is placed on the many side. |
| Operator "0..1" --> "0..*" Rental | rentals.operator_id FK (nullable) | One-to-many: the foreign key is placed on the many side; it is nullable because the operator is optional for a rental. |
| Rental "1" --> "1" Payment | payments.rental_id FK, UNIQUE | One-to-one: a foreign key with a UNIQUE constraint represents the relationship. |
| Bicycle.hourlyRate | bicycles.hourly_rate REAL | A simple attribute becomes a typed column; camelCase is converted to snake_case. |
| Rental.startDate, Rental.endDate | rentals.start_date, rentals.end_date TIMESTAMP | Simple attributes become typed columns. |
| Payment.amount, Payment.paidAt, Payment.confirmed | payments.amount REAL, paid_at TIMESTAMP, confirmed BOOLEAN | Simple attributes become typed columns. |
| Rental.status: RentalStatus | rentals.status TEXT | An enumeration becomes a column with a fixed list of allowed values. |

## 4. Rule That Keys Cannot Enforce

**Business rule:** A customer can rent only an available bicycle.

This rule cannot be enforced by primary keys or foreign keys alone because bicycle availability depends on the current state of other rental records.

**Where it is enforced:** The application checks that the selected bicycle has no active rental before creating a new rental. The availability check and rental creation are performed atomically in a transaction with appropriate locking or transaction isolation to prevent two customers from renting the same bicycle at the same time.
