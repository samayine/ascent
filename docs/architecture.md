# Ascent architecture

The React client uses React Router for navigation and keeps search filters in the URL. FastAPI routes validate requests and resolve the current account. Services implement hiring decisions, session renewal and file access. PostgreSQL enforces uniqueness and coordinates concurrent writes.

## Access and data ownership

| Resource | Behavior |
| --- | --- |
| Accounts | Public registration supports candidates and employers. OAuth checks the initiating browser’s state and requires a verified email. Existing accounts keep their assigned role. |
| Job listings | Public searches return open roles. PostgreSQL sorts before pagination. Draft access is restricted to the posting owner and administrators. |
| Applications | Submission checks the deadline while holding a shared lock on the posting. A unique constraint on the candidate and job makes concurrent duplicate submissions return one creation and one conflict. |
| Documents | Company logos are public. Résumé downloads require the candidate’s account or access to a matching application. The API checks file ownership when attaching a PDF to a profile or application. |

[Authentication tests](../backend/tests/test_auth.py) · [Hiring tests](../backend/tests/test_hiring.py) · [Search tests](../frontend/tests/jobs.spec.ts)

## Employer workspace

The overview, posting list and candidate pipeline use separate queries. Changing pages in the posting list leaves the overview totals unchanged.

- `GET /api/me/hiring-summary` counts every posting owned by the authenticated employer. Each application still visible to the employer belongs to one stage. Withdrawals are excluded from all counts, including recent submissions. A candidate who applies to two jobs counts twice. The seven-day measure uses the submission timestamp, independent of later decisions.
- `GET /api/jobs?posted_by_me=true` supports `posting_state`, search and pagination. An active posting with a past deadline appears as expired. Editing that deadline can reopen applications. A manually closed job requires explicit publication.
- `GET /api/jobs/{job_id}/pipeline` checks posting access before searching. Stage counts reflect the name or email search across all pages. The selected stage controls the result list and its total. The existing full-list endpoint remains available to older clients.
- The stage selector sends `expected_status` with each change. The API checks the current stage while holding the application row lock. A stale change returns HTTP 409 and the workspace reloads the latest results. Counts describe current stages, so they cannot measure historical conversion rates.

## Candidate workspace

- `GET /api/me/applications` returns the signed-in candidate’s applications, most recently updated first. The timeline starts with `applied_at`. Subsequent entries come from `application_changes` in insertion order. Changing a status back to an earlier stage adds an entry. Saving the same stage twice adds none. For pre-migration applications, only the submission time and current status are known.
- `POST /api/applications/{id}/withdraw` requires the candidate’s current `expected_status`. The API checks ownership and locks the same row used for employer decisions. It writes the transition and the new status in one transaction. A stale update returns HTTP 409. The [concurrency test](../backend/tests/test_hiring.py) submits a decision and a withdrawal together and verifies that only one succeeds.
- Candidates can withdraw from applied, reviewed or shortlisted. The unique candidate and job pair stays in place. Withdrawal removes that application from employer lists, counts and résumé authorization. Another submission sharing that PDF can still grant access. Previously downloaded copies remain outside the portal’s control.
- Candidate tabs, filters and the expanded job survive a reload. Applications, bookmarks and profile data load independently. Profile completion measures four optional fields and has no effect on eligibility. The tracker filters the full personal history in the browser.

## Session management

The web app holds its access token in memory and restores a session through an HTTP-only cookie. Requests in one tab share a renewal. Where supported, [Web Locks](https://developer.mozilla.org/en-US/docs/Web/API/Web_Locks_API) serialize cookie changes across tabs on the same origin. Sign-in and sign-out signal other open tabs to clear their account state without broadcasting any credentials. Before retrying an authenticated request, the client checks the refreshed account against the original user. A failed sign-out remains visible and can be retried.

The API stores refresh token digests. Rotation and logout lock the same user row and revoke only the affected sign-in family. The [session tests](../backend/tests/test_sessions.py) check concurrent renewal, replay and logout against PostgreSQL. See [RFC 9700 §4.14.2](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.14.2) for the rotation model.

The [browser session tests](../frontend/tests/auth.spec.ts) use HTTP fixtures to simulate failures and races. The [live hiring workflow](../frontend/README.md#live-hiring-workflow) checks session restoration, file access and sign-out against FastAPI and PostgreSQL in separate candidate and employer browser contexts.

## Deployment considerations

- Review administrator accounts, remove sample accounts and rotate any shared signing key. Verify each enabled OAuth provider against its registered callback URL.
- Upload checks cover size and file signatures. Malware scanning and automatic cleanup are pending. Use synthetic files during testing and plan for shared private storage before running multiple API hosts.
- Redact candidate search terms from request logs. Measure query plans with representative data before changing the search infrastructure.
- Confirm retention, privacy and support procedures with the service operator. Candidates see status changes when they refresh their dashboard.

[Release confidence](https://github.com/samayine/ascent/milestone/1) · [Private document lifecycle](https://github.com/samayine/ascent/milestone/2) · [Accessibility and release readiness](https://github.com/samayine/ascent/milestone/3)

## Design references

The [OWASP OAuth guidance](https://cheatsheetseries.owasp.org/cheatsheets/OAuth2_Cheat_Sheet.html) informed the browser-bound state check. The [OWASP file upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) informed the separation of storage, validation and authorized retrieval.
