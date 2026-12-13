# Event Ticket Booking System

A full-stack event ticket booking application built with **FastAPI, PostgreSQL, SQLAlchemy, React, Vite and Tailwind CSS**.

## Features

- Customer registration and login with JWT authentication.
- Role-based authorization (`customer` and `admin`).
- Admin event creation, editing, deletion and seat addition.
- Upcoming event listing and search filters (name, venue, category, date and price).
- Ticket booking with validation and atomic seat deduction.
- Booking history and cancellation with seat restoration.
- Pytest API tests.
- GitHub Actions CI workflow.
- Docker support for local backend development.
- Deployment configuration examples for Render (API + PostgreSQL) and Vercel (frontend).

## Architecture

```text
React + Tailwind (frontend)
        |
        | HTTP + Bearer JWT
        v
FastAPI REST API (backend)
        |
        v
SQLAlchemy ORM
        |
        v
PostgreSQL (primary) / SQLite (isolated tests)
```

## Requirements

- Python 3.11+
- Node.js 20+
- PostgreSQL 14+ (primary database; SQLite is available for tests)
- Git

## 1. Run the backend on Windows

Open PowerShell in the project root:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit the copied `.env` before starting. Generate a secret with `python -c "import secrets; print(secrets.token_urlsafe(48))"` and set `SECRET_KEY`. Set a private admin password of at least 12 characters. Configure PostgreSQL, for example:

```env
DATABASE_URL=postgresql+psycopg://YOUR_USER:YOUR_PASSWORD@localhost:5432/event_booking
```

Create the `event_booking` database in PostgreSQL before starting the API, using pgAdmin or `createdb -U YOUR_USER event_booking`. Use a database role with access to that database.

Start the API:

```powershell
uvicorn app.main:app --reload
```

Open:
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## 2. Create the first admin

In another PowerShell window, activate the backend virtual environment and run:

```powershell
python -m app.seed_admin
```

The script reads `ADMIN_EMAIL` and `ADMIN_PASSWORD` from `.env`. Change these values before running it. Admin registration is deliberately not available through the public registration endpoint.

## 3. Run the frontend

Open another PowerShell window:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

Open the Vite URL shown in the terminal (normally http://localhost:5173).

The frontend expects the backend at `http://127.0.0.1:8000` by default.

## 4. Run backend tests

From the `backend` directory, with the virtual environment activated:

```powershell
python -m pytest -q
```

Tests use an isolated SQLite database and do not use your development database.

## API overview

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Register customer |
| POST | `/api/auth/login` | Public | Login and receive JWT |
| GET | `/api/events` | Public | List upcoming events |
| GET | `/api/events/categories` | Public | List supported event categories |
| GET | `/api/events/search` | Public | Search/filter events |
| GET | `/api/events/mine` | Admin | List events owned by the authenticated admin |
| POST | `/api/events` | Admin | Create an event owned by the authenticated admin |
| PUT | `/api/events/{id}` | Owning admin | Update an owned event |
| DELETE | `/api/events/{id}` | Owning admin | Delete an owned event without booking history |
| POST | `/api/events/{id}/book` | Customer | Book tickets |
| POST | `/api/events/{id}/add-seats` | Owning admin | Add seats to an owned event |
| GET | `/api/bookings/me` | Customer | View own bookings |
| GET | `/api/bookings/admin` | Admin | View customer bookings for owned events |
| POST | `/api/bookings/{id}/cancel` | Booking owner (customer) | Cancel booking |

### Example event payload

```json
{
  "event_code": "MUSIC-2027-001",
  "name": "Summer Music Festival",
  "venue": "City Convention Centre",
  "category": "concert",
  "event_datetime": "2027-06-20T18:30:00+05:30",
  "ticket_price": 799.0,
  "available_seats": 250
}
```

### Example booking payload

```json
{ "tickets": 2 }
```

## Business rules and implementation notes

- Event codes are unique; duplicate codes are rejected.
- Ticket quantities must be positive whole numbers.
- Booking is rejected if an event has started or has insufficient seats.
- Seat deduction uses a conditional database update, so competing requests cannot both consume the same remaining seats.
- Booking creation and seat deduction run in one database transaction.
- Booking requests can include an `Idempotency-Key` header to make retries safe from duplicate bookings.
- The booking stores the total paid at booking time. Later event price changes do not alter historical booking totals.
- Only the booking owner can cancel, and cancellation is allowed only before the event starts.
- Cancellation changes the status and restores seats in one transaction.
- Public registration always creates a customer. Admin accounts are created using the seed script.
- Public event discovery is shared across admins; management and booking details are scoped to the authenticated admin's owned events.
- The API uses UTC timestamps. Send ISO-8601 datetimes; use timezone-aware values in production.

## CI/CD

The GitHub Actions workflow at `.github/workflows/ci.yml` runs on pushes and pull requests. It:
1. Sets up Python.
2. Installs backend dependencies.
3. Runs Pytest.
4. Builds the React frontend.

This is **Continuous Integration (CI)**: it automatically checks that tests pass and the frontend builds. It is not automatic production deployment by itself.

## Deployment guide

### Backend + PostgreSQL on Render

1. Push this repository to GitHub.
2. Create a PostgreSQL database in Render.
3. Create a Render Web Service from the repository.
4. Set the root directory to `backend`.
5. Set build command to `pip install -r requirements.txt`.
6. Set start command to `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
7. Add environment variables:
   - `DATABASE_URL`: Render's **internal** PostgreSQL connection string, converted to `postgresql+psycopg://...` if needed.
   - `SECRET_KEY`: a long random secret.
   - `CORS_ORIGINS`: your deployed frontend URL.
   - `ADMIN_EMAIL` and `ADMIN_PASSWORD`: secure initial admin credentials.
8. After deployment, create the admin account using the Render Shell:
   `python -m app.seed_admin`

For a production project, use a migration tool such as Alembic rather than relying on automatic table creation. This kata uses `create_all()` to keep first-time setup straightforward.

### Frontend on Vercel

1. Import the same GitHub repository into Vercel.
2. Set the root directory to `frontend`.
3. Set the build command to `npm run build`.
4. Set the output directory to `dist`.
5. Add `VITE_API_URL` with your deployed backend URL, for example `https://your-api.onrender.com`.
6. Deploy and add the final Vercel URL to the backend's `CORS_ORIGINS` environment variable.

After changing CORS settings, redeploy/restart the backend. Test login, event listing and booking on the live site. Do not claim deployment until you have completed and verified these steps.

## Docker

From the project root:

```bash
docker compose up --build
```

Set `POSTGRES_PASSWORD`, `SECRET_KEY` and `ADMIN_PASSWORD` in your shell before running this command. Use a URL-safe database password for this Compose example. This starts PostgreSQL and the FastAPI backend; Docker execution has not been verified in this revision. The frontend can still be started locally with `npm run dev` from `frontend`.

## My AI Usage

I used ChatGPT for application planning and development, GitHub Copilot for coding assistance and debugging in the development environment, and Claude for testing and quality review.

- **ChatGPT:** assessment interpretation, folder structure, FastAPI and React implementation guidance, database relationships, business rules and documentation. See [development examples](prompts/ChatGPT_Development.md).
- **GitHub Copilot:** identifying coding issues, debugging errors and improving existing implementation. See [debugging examples](prompts/GitHub_Copilot_Debugging.md).
- **Claude:** potential defect review, edge-case analysis, test coverage and verification gaps. See [QA examples](prompts/Claude_Testing_QA.md).

AI assistance helped me understand how frontend requests, backend validation and database transactions fit together. I aim to review suggestions rather than accept them blindly and to verify behaviour with actual tests. I need to understand and explain the implementation myself. The detailed examples are reconstructed illustrations, not historical transcripts; draft reflections should be reviewed for personal accuracy. The latest reported SQLite result is 35 passed in 4.03 seconds; this documentation-only revision did not rerun tests.


## AI conversation history

Place the complete, unedited exports of every AI session used for this assessment in `prompts/`. Do not submit this README or a summary as a substitute for the original conversation exports. Redact credentials, personal information and local file paths where necessary.

## TDD and Git history

This starter project includes tests, but extracting a ZIP does **not** create a genuine Red-Green-Refactor history. To demonstrate TDD honestly, review the requirements, add/adjust one test first, observe it fail, implement the smallest change, observe it pass, refactor, and commit each step with descriptive messages. Do not fabricate historical commits or dates.

For AI-assisted commits, add the required `Co-authored-by` trailer using the actual AI tool identity and follow the assessment's exact formatting requirement.

## Before submission

- [ ] Set secure secrets and database credentials.
- [ ] Run all tests and retain the real output.
- [ ] Verify all key flows manually in browser/API docs.
- [ ] Capture screenshots of the actual running application.
- [ ] Add complete AI conversation exports to `prompts/`.
- [ ] Complete the `My AI Usage` section truthfully.
- [ ] Push the new repository to GitHub.
- [ ] Verify CI is green.
- [ ] If deploying, test the live application before sharing its URL.

## Data model and project structure

Users own bookings; administrators own events; bookings reference events and customers. The booking total preserves the historical price multiplied by quantity (unit price can be derived from total / quantity). Event and booking money columns use NUMERIC(12,2). The maximum supported price and booking total are 9,999,999,999.99, determined by that column precision. Seat counts use PostgreSQL signed integers; new events require at least one seat, while sold-out events may have zero. Naive API timestamps are interpreted as UTC for backward compatibility; send explicit offsets. Browser date filters use local calendar boundaries.

- `backend/app/`: models, schemas, authentication, API routers and database configuration.
- `backend/tests/`: original and added regression tests.
- `frontend/src/`: React UI, API client and styles.
- `prompts/`: conversation exports to be supplied by the author.
- `screenshots/`: historical supplied images; not verified for this revision.
- `FINAL_QA_REPORT.md`: actual current execution evidence and limitations.

## PostgreSQL test instructions

Create a **new empty disposable** database named `event_booking_test` (never point tests at application data). In PowerShell, from `backend`:

```powershell
$env:TEST_DATABASE_URL = 'postgresql+psycopg://YOUR_USER:YOUR_PASSWORD@localhost:5432/event_booking_test'
python -m pytest -q
Remove-Item Env:TEST_DATABASE_URL
```

The fixture drops application tables in the test database. The concurrency test currently uses an independent SQLite file even when the other tests target PostgreSQL. Run PostgreSQL concurrency verification separately before production use.

## Current verification and limitations

35 backend tests passed in the latest revision using SQLite (4.03 seconds). PostgreSQL, frontend build, browser workflows, migration behavior and fresh dependency installation remain unverified here. The existing screenshots and QA report are historical supplied artifacts, not current execution evidence. Git metadata and complete AI conversation exports were absent from the uploaded archive. See FINAL_QA_REPORT.md.

## Screenshots and manual verification

The two supplied images in `screenshots/` are historical evidence only. See `screenshots/README.md` for the required current captures. Run `npm ci` and `npm run build` from `frontend` before browser verification. For admin usage, sign in with the seeded account and use Manage Events and Bookings. For customer usage, register, sign in, browse events, confirm a ticket purchase and use My Bookings to cancel an eligible booking.

Submission status: **NOT READY** until original AI exports, Git provenance and current local verification are complete.
