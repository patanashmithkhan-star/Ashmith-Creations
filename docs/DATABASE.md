# Database design

| PRD entities | Physical storage and relationships |
|---|---|
| E-01–E-03 | admins, sessions and tokens. Admin email and token/session digests are unique. Credentials, enabled state and expiry are authoritative at every protected read or write. |
| E-04–E-05 | records and revisions. Content kind is fixed. Composite foreign keys bind each working/live/last pointer to its own record. Immutable snapshots have a unique record/version pair. |
| E-06–E-11 | Discriminated, schema-validated snapshots in revisions.payload. A film owns ordered trailer/character lists, a project owns one shared description and an ordered media list, a social card owns one destination and thumbnail, and site settings own four optional artwork references. JSON arrays encode position. |
| E-12 | assets and revision_assets. New verified images have generated keys. A public derivative lookup joins revision_assets to the current live pointer. Multiple live uses keep an image visible after one withdrawal. |
| E-13–E-16 | audit, receipts, markers and mail_jobs. Release decisions and retry results commit with the change. Mail envelopes are encrypted and cleared after delivery or expiry. A protected marker export reconciles later withdrawals, restorations and erasures during recovery. |

```mermaid
erDiagram
    ADMINS ||--o{ SESSIONS : opens
    ADMINS ||--o{ TOKENS : requests
    TOKENS ||--o| MAIL_JOBS : queues
    RECORDS ||--o{ REVISIONS : versions
    REVISIONS ||--o{ REVISION_ASSETS : references
    ASSETS ||--o{ REVISION_ASSETS : used_by
    RECORDS ||--o{ MARKERS : reconciles
```

See app/migrations for actual columns, types, required/optional fields, defaults, keys and indexes. The service inserts the first empty snapshot and sets its working pointer within the same provisioning transaction. Immutable snapshots are visible only through live selection or authenticated preview. Published content ordering uses first publication time descending followed by stable ID ascending. The idempotency scope includes actor and operation. No inquiry or visitor profile table exists. The maintenance runbook describes retention, verified erasure and backup restoration.
