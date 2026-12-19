# Verification report

**Ashmith Creations · React and Django edition · 19 December 2026**

## Executed locally

| Check | Result and evidence |
| --- | --- |
| React build | Node 24.24.0, React 19.3.1 and esbuild 0.28.2 produced the bundled application. Fonts are served locally. |
| Django | Django 5.2.20 on Python 3.12.16. System checks passed. The initial migration ran successfully on SQLite and PostgreSQL. Migration detection reported no pending model changes. |
| Python suite | 37 tests passed. Covers the Django ASGI handler and routes, public and private page data, session and recovery handling, request validation, publication, image lifecycle, repeat writes, monitoring, storage and the Railway health host. |
| JavaScript suite | Four tests passed for YouTube and Instagram player URLs, rejected sources and Unicode text limits. |
| Browser workflow | Chrome 156 completed 16 checks in the isolated test harness. The 320, 390 and 600 px layouts stacked the posters. The 768 px layout used two columns. At 1024, 1280 and 1440 px the four posters shared a row. See [browser results](browser-local.json). |
| Editorial acceptance | The browser signed in, uploaded an image, reordered mixed media, saved and previewed privately, published, kept an unsaved edit after choosing Stay, withdrew and restored the released version. It exercised the Stark editor, all three permitted social destinations, settings and sign-out. |
| Integration boundaries | Verified the original provider link, construction of the YouTube embed, a simulated blocked frame followed by Retry, and both WhatsApp links including a Unicode project title. The tests inspect the handoff without sending a message. A private loopback SMTP test negotiated STARTTLS. S3 behaviour used a test double. |
| PostgreSQL | On a fresh, isolated PostgreSQL 16.2 database, tested migrations, authentication, image upload, publication, concurrent creation, unpublishing, restoration and cleanup. Django then adopted the same domain schema. |
| Upgrade and recovery | Created a published project, photograph and newer private revision with the preceding application, then migrated that database into Django. The public URL, media, published revision and draft were preserved. Repeated the migration on a populated database. Verified the separate multiple-film update and rollback in three processes against one test site, including stable routes and private drafts. The CLI rehearsal covered provision, mail queue, disable, recover, encrypted backup, isolated restore and transfer to a clean destination. |
| Local entry point | The Python launcher started the website and worker. HTTP requests for the homepage, admin, React bundle, artwork, privacy page and API description succeeded. The Windows wrapper requires Windows for direct testing. |

## Measurements and scope

The loopback load run used SQLite WAL, 250 synthetic published records and 20 concurrent readers. In 300.33 seconds, 18,304 requests completed with zero non-200 responses or transport failures. The measured p95 was 19.24 ms and p99 was 49.66 ms. The test verified complete, unique pagination. These are local measurements. [Raw data](performance.json)

Five top-level Chrome loads at a reported 1363 px viewport yielded a 604 ms median largest contentful paint in the test harness. The model imposed a 150 ms request delay and a shared 1.6 Mbps response link, with no CPU emulation. The 390 px child frame provided layout verification but did not report a usable paint timing. The proposed phone performance target still needs a mobile-device or emulated mobile run. [Desktop measurements](desktop-local.json)

## Remaining environment checks

The Docker image build, real Railway deployment, external SMTP delivery, external media playback and WhatsApp app handoff require the corresponding runtime or owner services. Real devices, Firefox, Safari/WebKit and assistive technology remain release checks. The CI definition includes separate browser jobs. Test fixtures and account data are created in temporary directories and excluded from the source archive.

## Reproduce

Use Python 3.12, an activated virtual environment, and Node 24 in a clean source directory. Run the following commands.

```sh
python -m pip install -r requirements-test.lock -r requirements-production.lock
python -m pip check
npm ci
npm run build
npm test
python manage.py check
python manage.py migrate --noinput
python -m unittest discover -v
python -m tests.cli_rehearsal
python -m tests.performance --seconds 300
```

For a standalone browser runner, use `python -m tests.browser_lab`, open `http://127.0.0.1:8101/_qa` locally and inspect the results. This temporary test-only service has a synthetic owner and allows same-origin test framing. The deployed website denies framing. The optional Playwright CI driver runs with `python -m tests.browser_ci --engine chromium --mobile` after installing the matching Playwright browser.

Run `python -m tests.postgres_ci` only with `PORTFOLIO_TEST_POSTGRES` set to an empty disposable PostgreSQL database. Run `python -m tests.release_rehearsal --later PATH_TO_PATCHED_COPY` from the base directory after applying the separate patch to a second source copy.
