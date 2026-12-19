# Architecture and initial implementation plan

The source specification is in PRD.md. The owner's follow-up on 18 December 2026 selects React, Django and a red-and-black cinematic horror theme. This replaces the palette in §10. The four destinations, mobile stacking, circular AC monogram and publishing rules follow the PRD. The source is ready for local use. Production contact details, recovery mailbox, approved media and hosting configuration are supplied by the owner.

## Stack and release boundaries

The base build implements FR-001 through FR-016. Apply the separate film patch to implement FR-017 when needed. The original Stark address works in both builds.

**React 19** renders the public portfolio, authentication screens, private studio and preview detail. The local build uses esbuild, local fonts, and no external script host. Django provides an escaped first paint for public content. A page-specific JSON payload lets React render the same authorized records, and subsequent writes use the JSON API. External players load on a click. The browser opens WhatsApp with an editable message.

**Django 5.2** handles URL matching, request middleware, the page template, JSON endpoints and the management entry point. The publishing panel uses the project's sole-owner identity model. The ASGI wrapper bounds request bodies and attaches per-site services. Pydantic validates typed submissions and the revision repository enforces visibility. The database adapter supports SQLite WAL locally and PostgreSQL for deployment. The Django migration reuses versioned SQL to keep existing site records, private files, owner accounts and URLs compatible.

## Components
```mermaid
flowchart TD
    B["React browser UI"] --> H["Django pages and JSON API"]
    H --> AU["Session, CSRF and authorization"]
    H --> C["Content and media services"]
    AU --> DB["Transactional database"]
    C --> DB
    C --> ST["Private files or S3"]
    DB --> W["Mail and maintenance worker"]
    W --> SMTP["Configured mail transport"]
    B -->|Visitor activates link| EXT["YouTube, Instagram or WhatsApp"]
```

**Frontend.** Navigation, galleries and detail views use the same public projection. Preview uses an authenticated, record-bound private projection. The editor handles known field types, order, asset upload, save, preview and release transitions. The browser never chooses whether an asset is public.

**Backend and API.** Thin request adapters authenticate, validate and dispatch to domain services. Private operations require an active administrator. A same-origin CSRF token for mutations complements host and origin checks. Errors return a safe message and correlation ID. Browser and REST routes call the same service logic.

**Identity.** A command provisions a verified admin email. Passwords use salted Argon2id. Sessions and reset secrets are opaque and stored as digests. A reset consumes all outstanding tokens and sessions in one transaction. Protected, retryable delivery envelopes are handled by a dedicated worker. Production uses SMTP, local development can opt into a private file spool.

**Persistence.** Stable content rows point at immutable working, live and last-published revisions. Typed JSON snapshots carry editorial fields and ordered nested rows. A relational asset-reference table enforces ownership and public-read checks. SQLite or PostgreSQL constraints protect keys, source types, references and operation uniqueness. See DATABASE.md and the migrations for physical fields.

**Operations.** An HTTPS reverse proxy routes to the application. A worker uses the same database and private blob storage. Production mail, backup keys, monitoring and storage credentials are configured by the operator. No public site registration or production deployment is part of this handover.

## Where to change the site

- For navigation, layouts, playback and WhatsApp use `frontend/src/public.jsx`. For the editor use `studio.jsx`, `editor.jsx` and `fields.jsx` in the same folder.
- The shared stylesheet is `app/static/site.css`. Decorative art is in `app/static/art/`. Rebuild JavaScript with `npm run build`.
- For route and response behaviour see `portfolio/urls.py`, `portfolio/pages.py` and `portfolio/api.py`. The middleware and runtime modules enforce server-side access controls.
- For business rules see `app/schemas.py`, `app/content.py`, `app/assets.py`, `app/identity.py` and `app/migrations/`. The offline operations use the same services.
- Use `python manage.py migrate` on a fresh installation. The ASGI application and worker also check the idempotent domain migrations on startup.

## Technical references

- [React components](https://react.dev/learn) and [Django ASGI deployment](https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/).
- [PostgreSQL support policy](https://www.postgresql.org/support/versioning/) and [Psycopg parameter binding](https://www.psycopg.org/psycopg3/docs/basic/params.html).
- [Argon2id in cryptography](https://cryptography.io/en/latest/hazmat/primitives/key-derivation-functions/) and the OWASP references in PRD §15.
- [YouTube embeds](https://support.google.com/youtube/answer/171780?hl=en), [Instagram embed eligibility](https://developers.facebook.com/documentation/instagram-platform/oembed) and [WhatsApp click-to-chat](https://faq.whatsapp.com/5913398998672934/?locale=en_US).
- [Private S3 delivery](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html).
