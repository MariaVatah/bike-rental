# Lab 4 — Architecture

## 1. System Context View

![System Context View](context.svg)

The Bike Rental System allows customers to browse available bicycles, rent bicycles and return them. Operators manage rentals and bicycle availability. The system uses an external Payment Provider to process payments.

## 2. Container View

![Container View](containers.svg)

The Bike Rental System consists of three containers:

| Container | Technology | Responsibility |
|---|---|---|
| Web App | HTML, CSS, JavaScript | Provides the user interface for customers and operators. |
| API | Python | Handles rental requests, checks bicycle availability and coordinates payments. |
| Database | SQLite | Stores customer, operator, bicycle, rental and payment data. |

The Web App sends requests to the API. The API reads and writes data in the Database and communicates with the external Payment Provider.

## 3. Architecture Decision Record

### ADR-001 — Use a Single Backend API

**Status:** Accepted

**Context:**

The Bike Rental System needs to provide a web interface, handle rental operations, check bicycle availability, store data and communicate with the external Payment Provider. The system is small and does not require independently deployed backend services.

**Decision:**

Use one Python API container to handle business logic, rental operations, bicycle availability checks and communication with the Database and Payment Provider. The Web App communicates with the API, while the API accesses the SQLite Database.

**Consequences:**

- The architecture is simpler to develop, deploy and maintain.
- Rental operations and business rules are handled in one place.
- The API can coordinate database transactions and payment processing.
- The backend is less independently scalable because all backend operations run in one container.
- If the API becomes unavailable, the main application functions are unavailable.

**Alternatives rejected:**

- **Multiple microservices:** Rejected because the system is small and separate services would add unnecessary deployment and communication complexity.
- **Direct database access from the Web App:** Rejected because business rules and database operations should be handled by the backend API.
