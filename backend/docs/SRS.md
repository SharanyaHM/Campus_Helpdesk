# Software Requirements Specification (SRS)

## 1. Abstract
Campus Helpdesk is a centralized web application for recording, managing and tracking campus facility complaints. Students submit a structured report with its category, location, priority and optional image. Administrators review reports, update progress and record remarks. A relational database preserves the complaint and its administrative history so students can follow the resolution lifecycle.

## 2. Problem statement
Campus maintenance and facility issues may be communicated through informal channels, making it difficult for students to know whether a report was received, who is handling it or whether it has been resolved. A centralized issue tracking workflow is needed to organize reports and provide transparent status updates.

## 3. Objectives
- Provide a single digital channel for campus issue reporting.
- Give students private access to their own complaint records.
- Give authorized administrators a consolidated complaint queue.
- Track status changes and administrative remarks with timestamps and ownership.
- Provide a maintainable, testable and deployable web application.

## 4. Scope
The baseline covers student and administrator accounts, complaint submission, status tracking, admin search/filter/update, image attachments, audit history, relational persistence, automated tests and deployment configuration. Notifications, SSO, department assignment and SLA escalation are future enhancements.

## 5. Functional requirements
- FR-01: Student can register with name, email, student ID and password.
- FR-02: Student and admin can authenticate and log out through separate login routes.
- FR-03: Admin cannot self-register through the public interface.
- FR-04: Student can submit a complaint with title, category, description, location, priority and optional image.
- FR-05: System generates a unique complaint reference and initial Pending status.
- FR-06: Student can list and view only their own complaints.
- FR-07: Admin can view all complaints and search/filter records.
- FR-08: Admin can change complaint status and must enter remarks.
- FR-09: System stores previous/new status, admin identity, remarks and timestamp.
- FR-10: Student tracking page displays the current status and update history.

## 6. Non-functional requirements
Security: password hashing, CSRF protection, role authorization, server-side validation and parameterized ORM queries. Reliability: relational persistence and migrations. Usability: responsive layouts, clear feedback and empty states. Maintainability: app factory, blueprints, service layer and tests. Portability: Docker and Kubernetes configuration. Performance: indexes on common lookup/filter columns; production sizing must be load-tested.

## 7. Software requirements
Python 3.12+, Flask 3.x, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Flask-Migrate, SQLAlchemy, MySQL 8, Bootstrap 5, Jinja2, Git, Pytest, Docker, Jenkins and Kubernetes tooling.

## 8. Hardware requirements
Development machine: dual-core processor, 4 GB RAM minimum (8 GB recommended), internet access for dependency installation and 2 GB free disk. Server sizing depends on concurrent users, database size and image storage volume.

## 9. Modules
- Authentication: registration, role-specific login and logout.
- Student workspace: summary cards, complaint form, history and tracking.
- Admin workspace: overview, search, filters, detail review and status updates.
- Complaint service: unique references and transactional audit updates.
- Persistence: SQLAlchemy entities and Alembic migrations.
- Operations: test suite, container build, Jenkins pipeline and Kubernetes resources.

## 10. Constraints and assumptions
A campus operator provisions administrator accounts. The campus provides database hosting, secrets and a supported deployment environment. Image attachments are restricted to selected image extensions and 5 MB; production should add malware scanning and object storage. Email notifications are not part of this baseline.
