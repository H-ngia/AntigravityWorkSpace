---
name: tester-api-backend
description: "Execute REST, GraphQL, contract, authentication, integration, and SQL/NoSQL database integrity tests."
---

# tester-api-backend

- **name:** `tester-api-backend`
- **description:** Execute REST, GraphQL, contract, authentication, integration, and SQL/NoSQL database integrity tests.
- **purpose:** Verify backend services, endpoints, schemas, and data consistency.
- **activation_conditions:** When testing APIs, microservices, or SQLite/PostgreSQL databases.
- **prerequisites:** Target endpoint URL or DB connection string (read/test scope).
- **inputs:** endpoint_spec, db_path, payloads.
- **workflow:** 1. Validate status codes and JSON schemas. 2. Test auth boundaries. 3. Verify database state integrity.
- **tools:** adapters/api_pytest.py
- **outputs:** api_test_results.json
- **validation_rules:** Never leak credentials in logs or reports.
- **failure_handling:** Record HTTP status, payload, and traceback on failure.
- **limitations:** Requires running backend service or accessible DB file.
- **related_skills:** tester-design-case, tester-report-bug-analysis

## Example Usage
- **Input:** `Run tester-api-backend on target project PROPCON-2.5`
- **Output:** Verified artifact `api_test_results.json` linked to an Execution ID and Evidence ID.
