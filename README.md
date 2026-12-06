# Bike Rental System

## System description

Bike Rental is a simple system for renting bicycles.

Customers can browse available bicycles, rent a bicycle and return it. Operators can manage rentals and bicycle availability.

## Facts

- The system has two human roles: Customer and Operator.
- Customers can browse available bicycles.
- Customers can rent available bicycles.
- Customers can return rented bicycles.
- Operators manage rentals and bicycle availability.
- The system uses an external Payment Provider.

## Business rules

- BR-1: A customer can rent only an available bicycle.
- BR-2: A bicycle can have only one active rental at a time.
- BR-3: A rental must be paid for.
- BR-4: An operator can manage rentals and bicycle availability.
- BR-5: A customer must return a rented bicycle to complete the rental.
