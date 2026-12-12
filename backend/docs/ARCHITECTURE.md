# System Design Specification

## Architecture

```mermaid
flowchart LR
  Student[Student browser] --> UI[Bootstrap + Jinja templates]
  Admin[Admin browser] --> UI
  UI --> Flask[Flask application / Blueprints]
  Flask --> Auth[Flask-Login + CSRF]
  Flask --> Services[Complaint service layer]
  Services --> ORM[SQLAlchemy ORM]
  ORM --> DB[(MySQL 8)]
  Flask --> Uploads[Image attachment storage]
```

## Use cases

```mermaid
flowchart TD
  S[Student] --> R[Register / sign in]
  S --> C[Submit complaint]
  S --> T[Track own complaint]
  A[Admin] --> L[Admin sign in]
  A --> V[View and filter all complaints]
  A --> U[Update status and remarks]
  U --> H[Append audit history]
```

## Activity flow

```mermaid
flowchart TD
  A([Start]) --> B[Student signs in]
  B --> C[Fill complaint form]
  C --> D{Valid?}
  D -- No --> C
  D -- Yes --> E[Persist complaint as Pending]
  E --> F[Admin reviews report]
  F --> G[Update status and add note]
  G --> H[Persist audit record]
  H --> I[Student views latest status]
  I --> J([End])
```

## ER model

```mermaid
erDiagram
  USERS ||--o{ COMPLAINTS : submits
  USERS ||--o{ COMPLAINT_UPDATES : administers
  COMPLAINTS ||--o{ COMPLAINT_UPDATES : records
  USERS { int id PK string name string email UK string student_id UK string password_hash string role }
  COMPLAINTS { int id PK string complaint_id UK int user_id FK string title string category text description string location string priority string status }
  COMPLAINT_UPDATES { int id PK int complaint_id FK int admin_id FK string previous_status string new_status text remarks }
```

## Database notes

- `users.email`, `users.student_id`, `complaints.complaint_id` are unique; `student_id` is nullable for admin accounts.
- Indexes cover email, student ID, role, complaint ID, user ID, category, priority, status and update foreign keys.
- SQLAlchemy relationships enforce complaint ownership and audit history associations.
- Use Flask-Migrate/Alembic for schema evolution. Create an initial revision and commit it before deploying.
- Complaint updates are append-only audit entries created in the same transaction as a status update.

## Functional requirements

1. Students register, authenticate and submit complaints with category, location, priority and optional image.
2. Students see only their own complaints and their latest status/history.
3. Admin accounts are provisioned privately and cannot be self-registered.
4. Admins search/filter all reports, update status and add mandatory notes.
5. The system records who changed the status, old/new status, remarks and timestamp.

## Non-functional requirements

- Role-based access control, password hashing, CSRF protection and ORM parameterization.
- Responsive Bootstrap UI, clear feedback and empty states.
- Modular Flask factory/Blueprint structure and automated tests.
- MySQL persistence, containerized deployment and repeatable migrations.

## SRS summary

**Purpose:** Centralize campus issue reporting and resolution tracking.
**Users:** Students and authorized administrators.
**Assumptions:** Campus supplies MySQL, secure secrets, a deployment runtime and a process for creating admin accounts.
**Constraints:** Uploads are limited to 5 MB and PNG/JPG/JPEG/WEBP. Email notifications and SSO are outside this baseline.

## Software requirements

Python 3.12+, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Flask-Migrate, MySQL 8, Git, Docker, Jenkins, kubectl/Minikube and a modern browser.

## Hardware requirements

Development: 4 GB RAM minimum (8 GB recommended), dual-core CPU and 2 GB free disk. Production sizing depends on concurrency, upload volume and retention policy.

## Future enhancements

Email/SMS notifications, campus SSO, SLA timers/escalation, department assignment, analytics, object storage, malware scanning and accessibility audit.
