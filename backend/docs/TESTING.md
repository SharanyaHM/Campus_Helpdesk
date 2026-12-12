# Test Plan

Automated coverage includes registration, authentication, role separation, complaint submission, ownership isolation, admin status updates and student-visible audit history. Tests use an isolated in-memory SQLite database and Flask test client.

Run `pytest -q`. For coverage, run `pytest --cov=app --cov-report=term-missing`. The MySQL production dialect should also be validated in a staging environment before release.
