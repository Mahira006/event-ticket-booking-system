# GitHub Copilot — Debugging and improvements

GitHub Copilot was used as an in-editor coding assistant for debugging and improving existing implementation. Its suggestions were reviewed in the context of the application. Only changes actually verified in the project should be described as implemented. 

## Purpose
Coding assistance within the development environment; investigate existing implementation rather than replace it.

## Project context
Event Ticket Booking System — Python FastAPI, React, Tailwind CSS, PostgreSQL and SQLAlchemy.

**Reconstructed prompt examples based on project activities**

These are reconstructed prompt examples based on project activities, not verbatim messages, dated records, or complete platform exports. They describe plausible questions consistent with the supplied project and stated tool roles; no particular historical response or patch is asserted.

## Stage 1 — Backend debugging

### 1. Route errors

**Illustrative prompt:**

> Inspect the failing FastAPI route and traceback. Check the request schema, dependency and return type. Suggest the smallest correction and explain the expected HTTP status.

**Task and intended improvement:** Investigate route and response mismatches.

**Learning and verification:** Repeat the failing request and run route tests.

### 2. Validation

**Illustrative prompt:**

> Check why blank event names or Boolean seat counts could pass validation. Normalize strings before checking length and use strict integer validation.

**Task and intended improvement:** Investigate input coercion.

**Learning and verification:** Test whitespace, Boolean and fractional inputs.

### 3. Authentication

**Illustrative prompt:**

> Review the login and authentication dependency. Distinguish incorrect credentials from expired sessions without exposing sensitive details.

**Task and intended improvement:** Improve error semantics.

**Learning and verification:** Test invalid login and expired authentication independently.

### 4. SQLAlchemy

**Illustrative prompt:**

> Inspect the event update query and exception handling. Check ownership and distinguish duplicate event code from other integrity errors.

**Task and intended improvement:** Avoid misleading errors and preserve transaction rollback.

**Learning and verification:** Test invalid updates and duplicate codes.

## Stage 2 — Frontend debugging

### 1. React state

**Illustrative prompt:**

> Inspect the component state and API response shape when the event list does not render correctly. Keep the existing layout and avoid unrelated changes.

**Task and intended improvement:** Investigate rendering and state updates.

**Learning and verification:** Check successful, empty and failed responses.

### 2. Authentication forms

**Illustrative prompt:**

> Review login and registration request payloads, token handling and logout. Make sure an incorrect password does not trigger a session-expired message.

**Task and intended improvement:** Correct authentication feedback.

**Learning and verification:** Test login failure and authenticated 401 separately.

### 3. Booking form

**Illustrative prompt:**

> Check quantity validation, total calculation and the confirmation button. Keep the button disabled while a request is pending and show errors inside the dialog.

**Task and intended improvement:** Improve booking interaction.

**Learning and verification:** Test repeated clicks and rejected requests in a browser.

### 4. Navigation and loading

**Illustrative prompt:**

> Inspect Tailwind breakpoints and loading flags. Ensure mobile users can reach role-specific pages and that empty messages do not appear while fetching.

**Task and intended improvement:** Improve responsive navigation and feedback.

**Learning and verification:** Test desktop and mobile layouts and slow requests.

## Stage 3 — Code improvements

### 1. Readability

**Illustrative prompt:**

> Review repeated validation in event create and update schemas. Suggest a shared validator only if it makes the code easier to understand. Preserve current behaviour.

**Task and intended improvement:** Reduce duplication.

**Learning and verification:** Run both creation and update regression tests.

### 2. API integration

**Illustrative prompt:**

> Review repeated fetch error handling and search requests. Suggest a small shared helper and ensure old search responses cannot replace newer results.

**Task and intended improvement:** Improve consistency without redesign.

**Learning and verification:** Test errors and rapid filter changes.

### 3. Component structure

**Illustrative prompt:**

> Identify confusing component responsibilities and propose small readability changes without changing the visual design or introducing a new framework.

**Task and intended improvement:** Keep implementation beginner-friendly.

**Learning and verification:** Build and exercise affected components.

## Stage 4 — Business logic improvements

### 1. Event and quantity rules

**Illustrative prompt:**

> Check price precision, trimmed fields, event dates and strict positive ticket quantities. Match schema limits to database column capacity.

**Task and intended improvement:** Prevent invalid persisted data.

**Learning and verification:** Test boundary values and database constraints.

### 2. Inventory

**Illustrative prompt:**

> Review seat addition, booking and cancellation updates for lost-update risks. Explain how atomic updates and transaction boundaries preserve inventory.

**Task and intended improvement:** Maintain consistent seats.

**Learning and verification:** Run concurrent tests against a dedicated database.

### 3. Role restrictions

**Illustrative prompt:**

> Review admin ownership and customer booking ownership checks. Keep permission decisions on the server and preserve existing rejection behaviour.

**Task and intended improvement:** Maintain access control.

**Learning and verification:** Run role and ownership tests.

## Stage 5 — Debugging approach

### 1. Minimal fixes

**Illustrative prompt:**

> Given a reproducible failing test, explain the cause, suggest a minimal patch, and identify regression tests to run. Do not remove assertions to make tests pass.

**Task and intended improvement:** Use evidence-driven debugging.

**Learning and verification:** Record failure before change and success after change when actually executed.

## Reflection (draft for personal review)

My debugging goals are to read tracebacks, isolate the failing layer and understand a suggested change before accepting it. A plausible patch is not evidence of correctness; tests should confirm both the original failure and unaffected workflows. No particular Copilot patch is established by the available records.

## Transparency statement

These are reconstructed prompt examples based on project activities, not verbatim messages, dated records, or complete platform exports. They describe plausible questions consistent with the supplied project and stated tool roles; no particular historical response or patch is asserted.
 
