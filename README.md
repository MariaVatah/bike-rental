# Bike Rental System

**Student:** Maria Vatah  
**Group:** IPZ-31

## System description

Bike Rental is a simple system for renting bicycles. Customers can browse available bicycles, rent a bicycle and return it. Operators can manage rentals and bicycle availability. The system uses an external Payment Provider to process payments.

Without this system, customers would have to find available bicycles and arrange rentals manually, which takes more time and makes rental management difficult.

## Facts

| Fact | Description |
|---|---|
| Human roles | Customer, Operator |
| External system | Payment Provider |
| Main entity | Rental |
| Lifecycle | Requested, Active, Completed, Cancelled |
| Main purpose | Bicycle rental |

## Business rules

- BR-1: A customer can rent only an available bicycle.
- BR-2: A bicycle can have only one active rental at a time.
- BR-3: A rental must be paid for.
- BR-4: An operator can manage rentals and bicycle availability.
- BR-5: A customer must return a rented bicycle to complete the rental.
