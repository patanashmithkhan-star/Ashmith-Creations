# HTTP API

Open `/openapi.json` on the running service or import the bundled `openapi.json` into an OpenAPI-compatible client. HTML routes and JSON endpoints share validation, permissions and visibility logic. All URLs below are relative to the configured site origin.

| PRD operation | Method and path | Inputs and successful result | Access |
|---|---|---|---|
| API-01 | GET `/api/home` | Four section keys and current public settings. Missing optional keys invoke the public defaults. | Public |
| API-02 | GET `/api/sections/{kind}` | Kind and opaque cursor. Returns items and next cursor. Project uses `project`. Film collection belongs to Phase 2. | Public |
| API-03 | GET `/api/content/{id}` | Live content and typed public payload. Stark’s reserved ID is `stark`. | Public |
| API-04 | GET `/media/{id}/{variant}` | Valid thumb or display variant returns image/webp. Query `preview=1` checks the admin session. | Public live reference or active admin |
| API-05 | POST `/api/login` | Email, password, optional local return_to. Returns redirect and opaque session cookie. | Public entry plus CSRF |
| API-06 | POST `/api/logout` | Revoke the presented session, rotate CSRF and return sign-in location. | Presented session plus CSRF, safe repeated sign-out |
| API-07 | POST `/api/forgot` | Email. Uniform receipt. A recognized, enabled owner queues one email. Supports an operation key. | Public entry plus CSRF, request limits |
| API-08 | POST `/api/reset` | Token, password and confirmation. Returns success and sign-in path. Consumes valid token and invalidates all sessions. | Single-use reset secret plus CSRF |
| API-09 | GET `/api/admin/records` or `/api/admin/records/{id}` | Filter by kind, status or cursor. Single record includes current work and version. | Admin |
| API-10 | POST `/api/admin/records` | Kind and typed payload. Returns draft ID, work revision and version, status 201. | Admin, keyed |
| API-11 | PUT `/api/admin/records/{id}` | Kind, full draft payload and expected version. Returns updated pointers. | Admin, keyed |
| API-12 | GET `/api/admin/preview/{id}/{rev}` | Record-bound version and preview payload. The HTML preview has its own protected route. | Admin |
| API-13 | POST `/api/admin/records/{id}/publish` | Expected version and exact latest work revision. Complete validation, one atomic release. | Admin, keyed |
| API-14 | POST `/api/admin/records/{id}/unpublish` | Expected version. Clears public pointer and retains last release. | Admin, keyed |
| API-15 | POST `/api/admin/records/{id}/restore` | Expected version. Revalidates and activates last release, preserving the newer draft. | Admin, keyed |
| API-16 | POST `/api/uploads` | Raw JPG, PNG or WebP bytes. Supply MIME type and `X-File-Extension`. Returns ready metadata, status 201. | Admin, keyed, byte and request limits |
| API-17 | GET `/api/uploads/{id}` | Ready asset metadata. Synchronous uploads return a stable ID only after verification. | Admin |

**Authentication.** Get `/api/session` and retain its signed cookie. Send its JSON `csrf` value in `X-CSRF-Token` for mutations. After login or logout, refresh the CSRF value. A browser sends its same-origin session cookie automatically. The server also checks Origin and cross-site fetch metadata. Neither a CSRF token nor a reset token grants editorial access.

**Safe retries.** Send a unique `X-Operation-Key` of 12–96 letters, digits, underscores or hyphens for each editorial mutation. Retain it for an ambiguous network response and repeat the same request. The service returns the recorded result during the 24-hour exact-replay period. Changed input or a stale edit returns 409. After the replay window, reload private inventory and reconcile before initiating a distinct operation. Reuse of a create key cannot silently create another record.

**Examples.** Create a project draft by posting the following body to `/api/admin/records` with the protected headers. The incomplete media list is allowed in a working copy.

```json
{"kind":"project","payload":{"title":"My personal edit","description":"A single description for this project.","media":[]}}
```

For publication, supply at least one complete image entry with asset ID and alt text or one video entry with a provider, URL and label. Then POST `{"version":2,"revision":"CURRENT_WORK_REVISION"}` using the actual values returned by Save. Server responses supply stable record and revision IDs. Clients treat them as opaque.

**Failures.** 400 covers malformed cursors or invalid reset links, 401 covers failed or expired authentication, 403 covers denied origin or capability, 404 covers unavailable public resources and 409 covers conflicts. 413 rejects excess bytes, 422 identifies a field or unsupported media and 429 returns controlled retry guidance. Temporary failures return 503. API errors carry `error` and usually `correlation` plus `field` when applicable. HTML can redirect to sign-in. Health endpoints expose status and release only.

**Optional aggregate events.** `POST /api/events` returns 404 by default. When approved and enabled, it requires an exact public origin and `X-Portfolio-Event: 1`, rejects admin sessions and accepts only a known event name plus its allowed dimension. Successful ingestion returns 204. The operator reports daily totals through `python -m app.manage metrics`.
