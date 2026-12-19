# Deployment, backup and maintenance

## Environments

Local development uses SQLite WAL, a private directory and file-based recovery mail. The source bundle starts with zero public portfolio entries. Tests run with temporary identities, fresh databases, disposable images and independent email delivery. Staging should use the planned production database, private storage, authenticated sender, HTTPS and an isolated test mailbox. Only the configured site origin can receive reset links.

The example Compose file supplies PostgreSQL, the web service and the mail worker. It binds the web port to loopback. Docker and a public domain are optional for local work. Production deployment, DNS, paid services, external source hosting and real recipient setup require the owner's decisions.

## Configuration

`.env.example` is a template. Compose reads `.env`. For a direct Python process, export variables into the shell or process manager before launch. Local commands run from the same project directory unless you set an absolute DATA_DIR.

| Variable(s) | Expected setting |
|---|---|
| `APP_ENV`, `APP_ORIGIN` | Set production and the exact HTTPS origin on a real deployment. Local default is http://127.0.0.1:8000. |
| `APP_SECRET`, `BACKUP_KEY` | Two independent 32-byte random keys, each URL-safe base64 encoded. Generate each privately with `python -c "import secrets; print(secrets.token_urlsafe(32)+'=')"`. Keep keys in the owner’s secret manager. Retain each backup key for the lifetime of the corresponding snapshots. |
| `DATA_DIR`, `DATABASE_URL` | A writable private directory. Blank URL uses `DATA_DIR/portfolio.sqlite3`. For PostgreSQL supply a URL with a scoped role. Set `sslmode=verify-full` and trust roots as supported by the chosen managed database. |
| `ASSET_STORE`, `S3_BUCKET`, `S3_ENDPOINT`, `AWS_DEFAULT_REGION` | Select files or s3. For S3, provide a private protected bucket and a scoped deployment identity through the SDK credential chain. Use an HTTPS service endpoint with optional S3-compatible providers. Permit Put/Get/Delete/List only for the required namespace. Keep anonymous bucket access disabled. |
| `MAIL_BACKEND`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `MAIL_FROM` | Private file spool locally. Production requires SMTP, a verified sender, STARTTLS and a valid server certificate. Default port 587. Use two separate environments for staging and real recipients. |
| `SESSION_IDLE_SECONDS`, `SESSION_MAX_SECONDS`, `RESET_SECONDS` | 1800, 43200 and 1800 by default. |
| `IMAGE_MAX_BYTES`, `IMAGE_MAX_PIXELS`, `UPLOAD_BYTES_PER_HOUR` | 8388608, 24000000 and 104857600 by default. Upload count is capped at 50 per hour per source. |
| `READ_LIMIT_PER_MINUTE` | 1200 aggregate anonymous GETs per worker/source by default. The reverse proxy should set deployment-specific limits. Forwarded IPs are ignored by the supplied container command. Configure trusted proxy handling if required and test shared-source behaviour. |
| `PRIVACY_FILE`, `PRIVACY_APPROVED` | Path to owner-reviewed nonempty plain-text copy and affirmative approval. Production refuses to boot without both. Mount approved copy read-only. |
| `ENABLE_AGGREGATES` | False. Enable only after approval of notice, audience and retention. Operational counters are separate. |
| `POSTGRES_PASSWORD` | Compose database bootstrap only. Use a fresh secret and match the URL-encoded password in DATABASE_URL. |

## Prepare an installation

1. Choose storage, region, identity, DNS, backup destination and named operators. Confirm the public-facing number, cleared content and privacy notice. Fix DNS and TLS only after authorization to launch.
2. Copy `.env.example` to `.env` outside version control. For the Compose example, the database hostname is `db` and the database/user is `portfolio`. Provide `DATABASE_URL=postgresql://portfolio:PASSWORD_ENCODED@db:5432/portfolio` using your actual secret. Place reviewed notice in `private-config/privacy.txt`, set `PRIVACY_FILE=/run/portfolio/privacy.txt`. Supply public origin, mail settings, key and approved environment level.
3. Run `docker compose build`, `docker compose up -d db`, then `docker compose run --rm web python -m app.manage migrate`. Dashboard and worker run from one version. Use `docker compose run --rm web python -m app.manage provision --email YOUR_EMAIL` to bootstrap via one-time email. Start the local stack using `docker compose up -d web worker`.
4. `ops/Caddyfile` is an optional HTTPS proxy template for an approved domain. Point traffic at the loopback backend, preserve the trusted host, protect secrets and keep raw query strings out of logs. No hosted deployment has been created.
5. Confirm readiness, a real cleared media pair, both provider links, private draft denial, reset delivery to the approved mailbox and the WhatsApp recipient. Record the results with the responsible owner.

## Routine operations

| Schedule or trigger | Operation |
|---|---|
| Continuously | One or more `python -m app.manage worker` processes claim reset messages atomically. A safe connection failure is retried with bounded delays. An uncertain delivery requires a fresh request. No automatic email is sent during public browsing. |
| Every five minutes | Run `python -m ops.probe --origin HTTPS_ORIGIN --state PRIVATE_PATH/probe.json --backup-heartbeat BACKUP_DIR/last-success`. Route its structured alert and recovery output to the assigned operator. The third consecutive failure opens an incident. `--watch` runs the same interval internally. |
| Daily | Run `python -m ops.maintenance --snapshots BACKUP_DIR --ledgers INDEPENDENT_LEDGER_DIR` with BACKUP_KEY set. Protect and replicate the resulting encrypted backup, the ledger and the key independently. This command also cleans stale records and unreachable older assets. Only this tool's prior snapshots/ledgers in the specified dedicated directories are rotated. |
| After a withdrawal, restore, verified erasure or access revocation | Export a fresh protected ledger immediately. A periodic `--ledger-only` run on independent storage provides a second check. An independently durable current ledger is required for safe restoration. |
| During an incident | Use `python -m app.manage metrics` and structured logs. Use response `X-Request-ID` or the delivery job reference. Check database capacity, private storage, SMTP status, daily backup age and 4xx versus 5xx outcomes. |
| Quarterly or before a substantial migration | Rehearse a restore in isolation, compare media and visibility, measure recovery, test sign-in/reset and record who approved it. Confirm older-history retention and dependency patches. |

## Restore or roll back

1. Keep the source installation intact. Obtain the encrypted snapshot, its independently stored key and the most recent verified removal ledger. Never use a stale ledger as a substitute after a withdrawal or erasure.
2. Run `python -m app.manage restore SNAPSHOT --into FRESH_DIRECTORY --markers CURRENT_LEDGER`. A restore writes a portable SQLite database and decoded private derivatives into an isolated directory. Authentication state is disabled, sessions and reset material are removed, and a quarantine file prevents the web process from serving it. Broken authentication tags or an older/incompatible marker inventory fail closed.
3. In a separate development-mode shell, point `DATA_DIR` to that restored directory and clear `DATABASE_URL` so the commands target the restored SQLite file. Verify record IDs, current and withdrawn items, asset references, snapshot freshness, expected mailbox and the business contact with the verified owner. Run `python -m app.manage recover --email VERIFIED_EMAIL --prompt-password` to issue a new credential offline. Record review with `python -m app.manage release-reviewed-restore`.
4. For portable SQLite, test the reviewed directory privately. For a production database, first configure a **fresh empty** database and separate empty storage namespace in the destination environment, then run `python -m app.manage import-reviewed --from-directory REVIEWED_DIRECTORY`. The importer refuses an occupied target. Confirm the target mailbox, HTTPS origin, credential recovery and live/withdrawn photos before changing traffic. Rotate secrets as appropriate.
5. Roll back compatible app code using the previously verified release archive. Reverting to the MVP hides later films and their sole public images while retaining records for a later re-upgrade. For incompatible changes, restore to a new candidate and reconcile current removals before cutover. Preserve the existing target until acceptance.

**Verified erasure.** Unpublish applicable records, confirm scope/rights with the owner, use `where-used` for each affected image, then run `python -m app.manage erase RECORD_ID --confirmed-record RECORD_ID` only after offline authorization. The command removes that record’s data and private-only derivatives and preserves legitimate shared references. Export and protect new markers. Periodic encrypted backups expire under the approved retention policy. Permanent erasure is unavailable through the website.

**Account incidents.** `python -m app.manage disable` immediately revokes the sole admin’s access. Verify the owner independently, recover the account using the verified mailbox or private passphrase, and refresh the independent ledger. Routine visitors continue to see approved work. Rotating APP_SECRET invalidates signed form tokens and unread encrypted mail envelopes. Clear/reissue pending resets and revoke sessions during an incident. Review credentials at the SMTP and storage providers as applicable.
