# Historical QA report — supplied evidence, not independently reproduced in latest revision

The results below are preserved as historical claims from the supplied project. PostgreSQL, frontend build and screenshot claims were not reproduced in the latest environment; consult FINAL_QA_REPORT.md for current verified results.

# QA Report

## Summary

- Backend baseline: 18 tests passed.
- Updated backend suite on SQLite: 25 passed.
- Updated backend suite on an isolated PostgreSQL test database: 25 passed.
- Frontend production build: passed.
- PostgreSQL two-connection booking race: 1 success, final seats 0.
- PostgreSQL simultaneous cancellation race: 1 success, final status cancelled.
- Genuine Chromium screenshots captured for desktop and 390 px mobile layouts.
- Browser interaction coverage is limited by not adding Playwright as a project dependency; login, CRUD and booking flows were not automated.

## Confirmed Defect Retest Results

| Defect ID | Original issue | Fix implemented | Files modified | Retest scenario | Actual result | Evidence |
|---|---|---|---|---|---|---|
| CD-1 | Past dates accepted | UTC normalization and future-date validation in create/update schemas; frontend datetime minimum | `backend/app/schemas.py`, `frontend/src/App.jsx` | Past event API payload | PASS | 25-test PostgreSQL suite passed; dedicated past-date test passed |
| CD-2 | Whitespace event codes accepted | Trim/uppercase and reject blank or short codes | `backend/app/schemas.py` | Whitespace-only event code | PASS | Dedicated test passed |
| CD-3 | Arbitrary categories accepted | Shared supported-category validation and database check | `backend/app/schemas.py`, `backend/app/models/event.py`, `backend/app/database.py` | Unsupported category payload | PASS | Dedicated test passed |
| CD-4 | Whitespace customer names accepted | Trim name and reject blank/short names | `backend/app/schemas.py` | Whitespace-only registration name | PASS | Dedicated test passed |
| CD-5 | Invalid updates use duplicate-code handling | Separate null validation and duplicate integrity handling; availability excluded from ordinary updates | `backend/app/schemas.py`, `backend/app/routers/events.py` | Null update and availability-preservation update | PASS | Dedicated tests passed |

## Source-Level and Operational Improvements

- Booking uses conditional atomic seat deduction and PostgreSQL/SQLite decimal storage.
- Cancellation atomically changes status once and restores availability once.
- Event ordinary updates no longer accept availability edits.
- JWT 401 handling clears client session state and redirects to login.
- Frontend has loading states and latest-request debounced event loading.
- Mobile navigation menu is available.
- Password fields are cleared after successful registration/login and logout.
- Booking dialog retains and displays API errors and prevents duplicate submission.
- `.env` files are ignored and `.env.example` files contain placeholders only.
- Docker Compose uses environment placeholders rather than embedded real credentials.
- PostgreSQL constraints are added after preflight checks for existing bad rows.

## Automated Test Results

- SQLite: 25 executed, 25 passed, 0 failed, 0 skipped.
- PostgreSQL test database: 25 executed, 25 passed, 0 failed, 0 skipped.
- Frontend build: passed.
- Environment: Windows, Python 3.13 in project virtual environment, PostgreSQL isolated test database.

## Browser Verification

- Desktop genuine screenshot: `screenshots/evently-desktop.png`
- Mobile genuine screenshot: `screenshots/evently-mobile.png`
- Browser: Chromium via Playwright.
- Public page rendered successfully at desktop and 390 px mobile widths.
- Login, registration, CRUD, booking and logout interaction tests remain unverified by browser automation.

## Remaining Limitations

- No Docker runtime or `psql` executable was available for a container-based test setup, but direct PostgreSQL connectivity and isolation were verified.
- Browser automation was limited to screenshots; Playwright was not added to the frontend project.
- Production/deployed-site testing was not performed.
- Simultaneous customer and cancellation checks used direct PostgreSQL SQL with separate connections, not HTTP concurrency; HTTP-level race testing remains a future addition.

## AI-Assisted Testing Disclosure

This work used GitHub Copilot SDK in VS Code to inspect source, implement fixes, run tests and capture screenshots. It did not add real customer data or credentials. The user should personally verify live authentication, browser CRUD/booking flows and deployment-specific behavior before submission.
