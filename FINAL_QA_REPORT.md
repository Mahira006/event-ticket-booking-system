# Final QA report — Incubyte revision

Readiness: NOT READY for final submission until mandatory AI exports, Git provenance and local verification are completed.

## Actual execution

- Baseline: 25 passed in 2.90s (SQLite).
- Red: 7 new regression cases failed in 0.75s before implementation.
- Green: 32 passed in 3.55s after fixes.
- Final: 33 passed in 3.72s after configuration changes and concurrency test.
- Command: `python -m pytest -q` from backend. In this environment the missing pwdlib package was copied from the supplied Windows virtual environment into an external temporary dependency directory; other dependencies were already installed. Clean dependency installation was not verified.
- Frontend: `npm ci --offline --no-audit --no-fund` failed with ENOTCACHED (yallist). Build and browser testing BLOCKED. No new screenshots were generated.

| Finding | Status | Evidence |
|---|---|---|
| Blank name / venue | PASS | test_invalid_event |
| Oversized price | PASS | test_invalid_event |
| Boolean / zero initial seats | PASS | test_invalid_event |
| Strict booking and addition quantities | PASS | test_strict_quantities |
| Equivalent timezone filters | PASS | test_equivalent_timezone |
| Concurrent last seat, duplicate cancellation, add vs booking | PASS | test_concurrent_inventory, SQLite independent sessions |
| Login error distinction, modal cleanup, frontend validation | SOURCE-VERIFIED | App.jsx changes; browser blocked |
| Required secret configuration and JWT claims | SOURCE-VERIFIED | config.py, security.py |
| PostgreSQL and existing-data migrations | BLOCKED | No local PostgreSQL server available |
| Rate limiting, token revocation, explicit historical unit-price column | NOT TESTED / not implemented | Existing total preserves historical amount; unit price derivable |
| Git provenance and AI coauthor history | BLOCKED | No .git metadata supplied |
| Complete AI exports | BLOCKED | prompts contains only placeholder |

## Changed files

Backend schemas, event and booking routers, configuration, security, admin seed, test fixture, two new test modules; frontend App.jsx; environment example; Docker compose; README; this report. Existing QA_REPORT.md and supplied screenshots retained as historical artifacts; their claims were not independently verified here. Original ZIP unchanged.

## Local completion

Follow README for dedicated PostgreSQL test database, backend startup and frontend npm ci/build. Verify concurrent PostgreSQL transactions, migrations on a backup, browser workflows and responsive layouts. Capture current screenshots. Export complete AI sessions, review secrets, rotate any previously exposed credentials, and preserve genuine Git history. Do not fabricate commits or coauthor identities. Review the Google Form against the original assessment before submitting.

## Latest submission review

- Existing suite rerun: 33 passed in 3.63 seconds.
- Added `backend/tests/test_submission_workflows.py`: admin login and wrong password; cancellation after event start preserves inventory and confirmed status. Both passed without production code changes.
- Final suite: 35 passed in 4.03 seconds using SQLite. Command: `python -m pytest -q` with the external bundled pwdlib dependency available on PYTHONPATH.
- `npm ci --offline --no-audit --no-fund`: failed with ENOTCACHED for yallist. `npm run build`: exit 127, vite not found. Frontend build BLOCKED, not a confirmed application failure.
- PostgreSQL: BLOCKED (no available local server); browser: NOT TESTED in this revision. Historical QA claims are not current evidence.
- Git history: absent; no commits or trailers manufactured. AI exports: missing, three explicit placeholders supplied. Historical screenshots retained; no new captures.
- Source changes in this revision: two additional tests only; README, QA reports and evidence-folder instructions updated. Previous application fixes retained.
- Security: actual environment files excluded; test-only synthetic credentials remain in fixtures. Existing credentials must be rotated by their owner.
- Readiness: NOT READY. Complete local PostgreSQL, frontend and browser verification, original exports, current screenshots and genuine Git provenance before submission.
