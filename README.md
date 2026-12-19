# Ashmith Creations

**React 19 frontend · Django 5.2 backend · Red and black edition**

The download includes the editable source and the compiled React application. Django serves both the website and its JSON API from the same address. All four sections can be browsed freely. A single administrator manages publishing at `/admin`.

## Start on Windows

1. Install **Python 3.12** with the Python Launcher for Windows. Extract the entire ZIP. Open the **Ashmith-Creations** folder.
2. Double-click **Start-Windows.cmd**. The first run needs Internet access to install the Python packages into a local virtual environment.
3. Enter your admin email and choose a passphrase of 15–256 characters. Password input stays hidden while you type. Confirm it. To browse first, press Enter at the email prompt and run the launcher again when you want to set up the admin.
4. Keep the terminal open. Visit [the homepage](http://127.0.0.1:8000/) and [the admin panel](http://127.0.0.1:8000/admin).
5. Stop the server with **Ctrl+C**. Use the same launcher to reopen the project. Saved content lives in the private `.data` folder.

Local password-reset messages are written to `.data/mailbox/` as email files. Open the newest one privately to use its link. The local worker runs alongside Django. The Windows launcher uses the included React build, so Node.js is optional for local browsing.

## Publish your first content

The site opens with the four illustrated posters. Stark and Site settings begin as private drafts. Galleries populate when you publish records.

| In the admin panel | What to enter |
| --- | --- |
| **Site settings** | Add your business WhatsApp number with + and the country code, write your About text, and optionally replace the logo or any card image. Publishing exposes the contact number in public links. |
| **Stark** | Open the existing film. Enter the synopsis, optionally upload a poster and add the trailers. Add each character's name, photograph and image description. |
| **YouTube** | Add a title, thumbnail, alternative text and YouTube video or Shorts link. |
| **Instagram** | Choose the destination for each card, Instagram or YouTube. Add its title, thumbnail, alternative text and matching link. |
| **Edits** | Create a personal or client project. Give it one title and description. Add images and video links in any order. Use Move up and Move down to change the sequence. |

Choose **Save draft → Preview → Publish this revision**. Confirm the publication, then open **View site**. Private previews require the signed-in owner. **Unpublish** hides a record. **Restore** brings back the last published version, keeping a newer draft private.

The image uploader accepts JPEG, PNG and WebP files. Default limits are 8 MiB and 24 million pixels. Insert video links from YouTube or Instagram for trailers and edits. For an Instagram post, verify that it actually contains video. Visitors activate players on demand and always have an original link. Real playback depends on provider settings and embed eligibility.

A published phone number enables the general WhatsApp button and the edit-specific handoff. The visitor chooses whether to send the draft in WhatsApp.

## Manual local setup

From the folder containing `manage.py`, use Python 3.12. For Windows PowerShell, run the following in order.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m app.local
```

On macOS or Linux, use the following commands.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m app.local
```

For direct Django development, activate your virtual environment, then use the following commands. Replace the example mailbox with your own. Run provision only once on an empty installation.

```sh
python manage.py migrate
python -m app.manage provision --email owner@example.com --prompt-password
python manage.py runserver 127.0.0.1:8000
```

Run `python -m app.manage worker` in another activated terminal to process password-reset messages during direct development. Use `python -m app.manage check` to check provisioning. The project uses its own publishing panel and the single-owner account provisioned by this command.

## Change the frontend

Install Node.js 24, then run these commands from the project root.

```sh
npm ci
npm run build
npm test
```

The editable React components live in `frontend/src/`. The build writes the bundle and fonts to `app/static/build/`. Change colours and spacing in `app/static/site.css`. Rebuild after editing JSX and restart the server so it picks up the new asset version. `npm run dev` starts the Django ASGI preview using the local Python environment.

## Deployment and upgrades

- **Railway** — follow [the step-by-step guide](docs/RAILWAY_DEPLOYMENT.md). The Docker build compiles React and packages Django. The guide uses a web service, a private reset-mail worker, PostgreSQL and a persistent media volume.
- **Existing installation** — back up the database and private images, retain the same application secret and origin, and test a copy first. Keep the database and storage configuration together. Run `python manage.py migrate`, then verify the admin, an existing public URL, a draft, a withdrawn record and an image. See [operations](docs/OPERATIONS.md).
- **Additional films** — the PRD reserves this for a later release. Apply `git apply releases/phase-2.patch` to a clean copy of the source and restart the service. The Films editor can then create more films and the Stark page links to the additional published films. Use `git apply -R releases/phase-2.patch` on that copy to return to the base release. Keep a backup before changing production builds.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Windows cannot find the Python launcher | Install Python 3.12 with the launcher enabled or use the manual commands with the full path to Python. |
| The address is already in use | Close the previous local server with Ctrl+C before relaunching. |
| The admin email already exists | Sign in to the existing account or use Forgot password. Check the newest local email in `.data/mailbox/`. |
| A gallery looks empty | Save the required fields and confirm Publish. Check the visibility shown on the record. |
| A video will not play | Check that the source is public and embeddable. Use the original link or Retry. |
| A form reports a newer version | Check the newer saved record in a second tab before reloading the editor. |

## Project files

| File or directory | Purpose |
| --- | --- |
| [PRD](docs/PRD.md) and [delivery notes](docs/DELIVERY.md) | Original functional requirements and the later red-and-black design and stack choices |
| [Architecture](docs/ARCHITECTURE.md), [database](docs/DATABASE.md), [API](docs/API.md) | Service boundary, logical records and API contracts |
| [Verification report](docs/TEST_REPORT.md) and [traceability matrix](docs/IMPLEMENTATION_MATRIX.md) | Tested journeys, limits and acceptance criteria |
| [Security](docs/SECURITY.md) and [operations](docs/OPERATIONS.md) | Access rules, configuration, emergency recovery, backups and restoration |
| `portfolio/`, `manage.py` | Django settings, middleware, migrations, template, views and endpoints |
| `app/` | Publishing rules, authorization, validation, storage, mail worker and operational commands |
| `frontend/`, `app/static/` | React source, local artwork, fonts, CSS and compiled files |
| `tests/`, `.github/workflows/verify.yml` | Automated tests and CI |
