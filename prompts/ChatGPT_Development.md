# ChatGPT — Application planning and development

## Purpose
Understand the assessment, plan the application and obtain beginner-friendly implementation guidance.

## Project context
Event Ticket Booking System — Python FastAPI, React, Tailwind CSS, PostgreSQL and SQLAlchemy.

**Reconstructed prompt examples based on project activities**

These are reconstructed prompt examples based on project activities, not verbatim messages, dated records, or complete platform exports. They describe plausible questions consistent with the supplied project and stated tool roles; no particular historical response or patch is asserted.

## Stage 1 — Understanding the assignment

### 1. Requirements

**Illustrative prompt:**

> Explain the Incubyte ticket booking assignment in simple English. Separate backend, frontend, database, authentication, testing and submission tasks. Identify mandatory features versus optional enhancements.

**Task and intended improvement:** Translate requirements into a practical checklist.

**Learning and verification:** Trace each requirement to a feature and a test.

### 2. Roles and rules

**Illustrative prompt:**

> Explain what an admin and customer can do. Walk through creating an event, booking two tickets and cancelling before the event starts. What should happen if seats run out?

**Task and intended improvement:** Clarify ownership and inventory rules.

**Learning and verification:** Distinguish authentication from authorization.

### 3. Stack selection

**Illustrative prompt:**

> Compare FastAPI, Django and Node.js for a beginner building a REST API. Explain why FastAPI with React, Tailwind CSS and PostgreSQL is suitable without adding unnecessary frameworks.

**Task and intended improvement:** Understand the selected stack.

**Learning and verification:** Compare validation, persistence and frontend separation.

## Stage 2 — Architecture

### 1. Folders

**Illustrative prompt:**

> Suggest a simple backend app/models, routers, schemas, database and security structure and React src structure. Explain what each file does and how a request moves through them.

**Task and intended improvement:** Separate responsibilities.

**Learning and verification:** Follow a request from React to FastAPI to SQLAlchemy.

### 2. Database

**Illustrative prompt:**

> Design users, events and bookings with primary keys, unique email and event code, event owner and booking customer foreign keys. Why is persistent PostgreSQL storage necessary instead of an in-memory list?

**Task and intended improvement:** Model relationships and persistence.

**Learning and verification:** Check that records survive restart and refer to the correct owner.

### 3. Configuration

**Illustrative prompt:**

> Explain how to configure SQLAlchemy sessions, DATABASE_URL, JWT secret and CORS origins using environment variables. Show placeholders rather than real credentials.

**Task and intended improvement:** Separate configuration from source.

**Learning and verification:** Verify startup with local configuration and keep secrets out of Git.

### 4. API contract

**Illustrative prompt:**

> Plan REST endpoints for registration, login, event listing, search, event management, booking and cancellation. Explain request bodies, response status codes and role checks.

**Task and intended improvement:** Align frontend and backend contracts.

**Learning and verification:** Use OpenAPI documentation to inspect schemas.

## Project Development Approach

The application was developed incrementally, beginning with the backend foundation and database configuration, followed by authentication, event management, booking functionality
and frontend integration.

Each major feature was reviewed before moving to the next stage. The final development work focused on validation, business rules, regression testing and submission preparation.

## Stage 3 — Backend development

### 1. Initialization

**Illustrative prompt:**

> Help me initialize FastAPI and a health endpoint, configure PostgreSQL through SQLAlchemy, and organize models and routers without making a complicated architecture.

**Task and intended improvement:** Create a maintainable API foundation.

**Learning and verification:** Start the server and verify health and database connectivity separately.

### 2. Registration

**Illustrative prompt:**

> Guide me through customer registration with name, email and password. Reject duplicate email and blank names; never allow public registration to choose admin. Hash passwords and omit hashes from responses.

**Task and intended improvement:** Implement safe account creation.

**Learning and verification:** Test valid registration, duplicate email and invalid input.

### 3. Login

**Illustrative prompt:**

> Explain JWT login using email and password, password verification and expiry. How should an authentication dependency identify the current user and enforce admin or customer roles?

**Task and intended improvement:** Protect authenticated routes.

**Learning and verification:** Test valid login, incorrect password and missing or expired token.

### 4. Event creation

**Illustrative prompt:**

> Implement admin-only event creation with unique event code, name, venue, category, future date, price and positive integer seats. Return a clear validation error for invalid fields.

**Task and intended improvement:** Create valid owned events.

**Learning and verification:** Test duplicates, invalid categories, blank fields and past dates.

### 5. Event management

**Illustrative prompt:**

> Explain how to update and delete only events belonging to the current admin. Preserve booking history and avoid overwriting seat availability when editing descriptions.

**Task and intended improvement:** Maintain ownership and history.

**Learning and verification:** Test owner and non-owner requests and deletion with booking history.

### 6. Listing and search

**Illustrative prompt:**

> Implement public upcoming event listing across admins and filters for name, venue, category, dates and price. Explain UTC conversion for equivalent timezone ranges.

**Task and intended improvement:** Make discovery consistent.

**Learning and verification:** Compare equivalent UTC and offset date filters.

### 7. Seat addition

**Illustrative prompt:**

> Explain how an admin can add a positive whole number of seats without losing updates when a customer books at the same time. Keep the operation within a database transaction.

**Task and intended improvement:** Protect inventory.

**Learning and verification:** Verify final seat count after concurrent operations.

### 8. Booking

**Illustrative prompt:**

> Guide me through booking one or multiple tickets for an upcoming event. Validate quantity, reject insufficient seats, calculate total using Decimal and save booking and inventory changes together. Explain duplicate request protection.

**Task and intended improvement:** Keep booking and inventory consistent.

**Learning and verification:** Test totals, last seat, repeated requests and rollback.

### 9. Cancellation

**Illustrative prompt:**

> Implement cancellation only for the booking owner before event start. Preserve cancelled history and restore seats exactly once. What should happen on a repeated cancellation?

**Task and intended improvement:** Maintain reliable booking lifecycle.

**Learning and verification:** Test status transition, repeated cancellation and unchanged inventory after rejection.

## Stage 4 — Frontend development

### 1. React setup

**Illustrative prompt:**

> Help me set up React with Vite and Tailwind CSS. Explain how to configure the API base URL and create a shared request helper.

**Task and intended improvement:** Connect UI to backend.

**Learning and verification:** Verify requests and production build.

### 2. Authentication screens

**Illustrative prompt:**

> Create simple registration and login forms with validation, loading and clear errors. Explain JWT handling, logout and role-specific navigation.

**Task and intended improvement:** Support account workflows.

**Learning and verification:** Check wrong-password messaging and session expiry separately.

### 3. Admin interface

**Illustrative prompt:**

> Guide me through event management forms for creating, editing, deleting and adding seats. Show only owned events and display customer booking details.

**Task and intended improvement:** Support admin workflows.

**Learning and verification:** Test forms, confirmation and error states.

### 4. Explorer

**Illustrative prompt:**

> Display upcoming events with search by name or venue and category, date and price filters. Avoid stale results when users change filters quickly.

**Task and intended improvement:** Make browsing usable.

**Learning and verification:** Test empty results, loading and date boundaries.

### 5. Booking UI

**Illustrative prompt:**

> Create a quantity form and confirmation dialog showing event name, ticket price and total. Disable repeated submissions and refresh availability after success.

**Task and intended improvement:** Prevent accidental or duplicate booking.

**Learning and verification:** Verify quantity changes, cancellation of dialog and failure messages.

### 6. History and responsiveness

**Illustrative prompt:**

> Show confirmed and cancelled bookings separately, allow eligible cancellations and refresh history. Keep navigation accessible on desktop and mobile with Tailwind.

**Task and intended improvement:** Complete customer journey.

**Learning and verification:** Test mobile navigation, empty states and cancellation feedback.

## Stage 5 — Business rules and edge cases

### 1. Input validation

**Illustrative prompt:**

> Review event code uniqueness, trimmed names and venues, Decimal price precision and strict integer seats and tickets. Reject Boolean, fractional, zero and negative quantities where positive counts are required.

**Task and intended improvement:** Align API and database validation.

**Learning and verification:** Test each invalid input independently.

### 2. Time and inventory

**Illustrative prompt:**

> Explain why started events cannot be booked or cancelled and why seat availability must never become negative. Record booking timestamp, status and total.

**Task and intended improvement:** Protect time-sensitive business rules.

**Learning and verification:** Verify rejected operations leave records unchanged.

### 3. Permissions

**Illustrative prompt:**

> Explain how to ensure customers can cancel only their own bookings and admins can manage only their own events, regardless of what the frontend displays.

**Task and intended improvement:** Enforce server-side permissions.

**Learning and verification:** Use role and ownership regression tests.

## Stage 6 — Troubleshooting and learning

### 1. Python and validation

**Illustrative prompt:**

> Explain how to read a Python traceback and FastAPI 422 response. Help me identify the field causing validation failure rather than removing validation.

**Task and intended improvement:** Diagnose errors systematically.

**Learning and verification:** Reproduce with a minimal request and rerun the test.

### 2. PostgreSQL

**Illustrative prompt:**

> Explain how to diagnose database connection failures, driver installation, database name and environment configuration without sharing passwords.

**Task and intended improvement:** Understand database setup.

**Learning and verification:** Use a separate test database and verify connectivity.

### 3. Frontend integration

**Illustrative prompt:**

> Explain CORS, API base URL, HTTP 401 and 403 and how to inspect failed requests in browser developer tools.

**Task and intended improvement:** Distinguish network, authentication and permission failures.

**Learning and verification:** Verify actual browser requests when available.

### 4. Code comprehension

**Illustrative prompt:**

> Explain the existing booking router line by line in beginner-friendly language, including session commit and rollback. Do not rewrite working code just to explain it.

**Task and intended improvement:** Build interview understanding.

**Learning and verification:** Trace success and failure paths.

## Stage 7 — Documentation and interview

### 1. README and QA

**Illustrative prompt:**

> Help me write setup instructions and a QA report that distinguishes actual test results from source review and blocked checks. Do not invent screenshots or test results.

**Task and intended improvement:** Make evidence reproducible.

**Learning and verification:** Check commands against actual files.

### 2. Interview

**Illustrative prompt:**

> Explain regression testing, Red-Green-Refactor, JWT, role checks, SQLAlchemy transactions and atomic inventory updates using examples from this project.

**Task and intended improvement:** Prepare to explain design decisions.

**Learning and verification:** Practice explaining why a failed booking must not deduct seats.

## Reflection (draft for personal review)

My learning goals are to understand how requests flow through the UI, API and database, why validation belongs on the server, and why inventory changes need transactions. AI guidance can make unfamiliar code approachable, but I should be able to explain each change and reproduce its tests myself.

## Transparency statement

These are reconstructed prompt examples based on project activities, not verbatim messages, dated records, or complete platform exports. They describe plausible questions consistent with the supplied project and stated tool roles; no particular historical response or patch is asserted.
 
