# Deploy Ashmith Creations on Railway

Windows PowerShell guide · React and Django edition · 18 December 2026

Use `Ashmith_Creations_React_Django.zip` for this guide. It contains the portfolio, admin panel, Dockerfile and a Railway-specific web startup file. You can upload the folder directly from your computer. GitHub, Docker Desktop and a local PostgreSQL install are optional.

## Before you choose a plan

**The supplied app uses SMTP to send the admin’s password-reset email. Railway permits outbound SMTP on Pro and higher plans.** For a deployment with the mail worker on Railway, the current app therefore needs Pro or higher and an SMTP sender. An HTTPS email integration would be needed to run the mail worker on Free, Trial or Hobby. Review the price before subscribing. [Outbound email](https://docs.railway.com/networking/outbound-networking) · [Billing](https://docs.railway.com/pricing/understanding-your-bill)

Railway asks people under 16 to avoid registering or using the service. If you’re under 16, an eligible adult can operate the deployment while you work on the site locally. If you’re 16 or 17 and below the legal contracting age, Railway requires a parent or guardian to give permission and agree to its terms on your behalf. [Railway terms](https://railway.com/legal/terms)

## What you will create

| Railway item | Job | Public access |
| --- | --- | --- |
| `web` | Serves the homepage, four sections, admin panel and uploaded images | One HTTPS domain |
| `worker` | Reads the recovery-email queue and sends messages | Private, always running |
| `Postgres` | Stores the sole admin account, sessions, drafts, published records and the email queue | Private |
| A volume attached to `web` | Keeps uploaded photos and thumbnails across redeploys | Private, mounted at `/var/lib/portfolio` |

**Have ready** an eligible Railway account, a private owner email inbox, a verified SMTP sender with credentials, and a business WhatsApp number if you want to enable enquiries. You can use a Railway-generated domain for the website.

**Guide order** Prepare the folder → create the services → enter variables → deploy → connect the public domain → create the admin → publish and verify → back up and update.

<!-- page -->

## 1. Prepare the folder and your recovery email

1. Download `Ashmith_Creations_React_Django.zip` and choose **Extract All**. Open the inner **Ashmith-Creations** folder. Check for `Dockerfile`, `frontend`, `portfolio`, `app` and `ops`. The Dockerfile compiles React and installs the Django server.
2. Open `app/privacy.txt` in a text editor. Review the notice and update it to describe the real site, contact, providers and retention arrangements. Save it as plain UTF-8 text. The Dockerfile includes this file in the deployed app. You will mark it approved only after that review.
3. Install a current Node.js LTS release on your PC. In the folder containing `Dockerfile`, click the File Explorer address bar, type `powershell` and press Enter. Run the commands below. Railway login opens your browser. [Railway CLI installation](https://docs.railway.com/cli)
```powershell
Get-Item Dockerfile
node --version
npm.cmd install -g @railway/cli
railway --version
railway login
```
4. In your transactional email provider, verify the sender and obtain its SMTP host, username, password and sender address. This app uses **STARTTLS on port 587**. Your admin inbox receives the message. `MAIL_FROM` is the address authorized to send it.
5. For example, with Resend, add a sending domain you control, publish its requested DNS records, wait for verification and create a sending API key. Use `smtp.resend.com` for the host, `resend` for the username, the sending API key for the SMTP password, and an address on the verified domain for `MAIL_FROM`. A Railway website domain can still be used for the portfolio. [Resend SMTP](https://resend.com/docs/send-with-smtp) · [Verify a sending domain](https://resend.com/docs/dashboard/domains/introduction)
6. On your PC, run this command **twice**. Store the first result as `APP_SECRET` and the second as `BACKUP_KEY` in a password manager. Each command produces a different 32-byte key. Keep a recoverable copy of the backup key independent of Railway. Leave both keys out of source files and screenshots.
```powershell
node -e "console.log(require('crypto').randomBytes(32).toString('base64url')+'=')"
```

## 2. Create the project and storage

1. Open the [Railway dashboard](https://railway.com/dashboard). Choose **New Project → Empty Project**. Name it **Ashmith Creations** and select the **production** environment.
2. On the project canvas, choose **+ New → Database → PostgreSQL**. Use the service name **Postgres** for the variable template on the next page. Let the database become active. Keep it on the private network. [PostgreSQL on Railway](https://docs.railway.com/databases/postgresql)
3. Choose **+ New → Empty Service** twice. Name the services exactly `web` and `worker`. Put them in the same project, environment and region as Postgres.
4. Right-click the canvas or use the command palette, choose **Add Volume**, attach it to `web` and enter `/var/lib/portfolio` as the mount path. Postgres uses its own storage. Leave the worker without a volume. Apply the staged changes. [Volumes](https://docs.railway.com/volumes)

<!-- page -->

## 3. Enter your Railway variables

Open **Project Settings → Shared Variables** and select **production**. Create the six values below. The template further down connects each service to those values. Substitute your own values in the dashboard. [Shared variables and references](https://docs.railway.com/variables)

| Shared variable | Value |
| --- | --- |
| `APP_ORIGIN` | The exact public HTTPS origin. If you do not have the domain yet, enter `https://bootstrap.invalid` temporarily. Replace it in step 6 before opening the site or requesting email. |
| `APP_SECRET` | The first key you generated. Both services must resolve to exactly the same value. |
| `SMTP_HOST` | Your provider’s SMTP hostname. |
| `SMTP_USER` | Your sender’s SMTP username. |
| `SMTP_PASSWORD` | Your sender’s SMTP password or sending API key. |
| `MAIL_FROM` | The sender address verified by the provider. |

Open **Variables → Raw Editor** on **both `web` and `worker`** and add the following entries. A copy is included at `docs/railway-common.env.txt`. Preserve existing settings if applicable. Enter `PRIVACY_APPROVED=true` only after reviewing `app/privacy.txt`.

```dotenv
APP_ENV=production
APP_ORIGIN=${{shared.APP_ORIGIN}}
APP_SECRET=${{shared.APP_SECRET}}
DATABASE_URL=${{Postgres.DATABASE_URL}}
DATA_DIR=/var/lib/portfolio
ASSET_STORE=files
MAIL_BACKEND=smtp
SMTP_HOST=${{shared.SMTP_HOST}}
SMTP_PORT=587
SMTP_USER=${{shared.SMTP_USER}}
SMTP_PASSWORD=${{shared.SMTP_PASSWORD}}
MAIL_FROM=${{shared.MAIL_FROM}}
PRIVACY_FILE=/srv/portfolio/app/privacy.txt
PRIVACY_APPROVED=true
ENABLE_AGGREGATES=false
```

**Only on `web`**, add these three variables individually. The project uses PostgreSQL for records and the web volume for images. A blank `DATABASE_URL` would select local SQLite, which cannot share the mail queue between services.

| Web-only variable | Value |
| --- | --- |
| `PORT` | `8000` |
| `RAILWAY_RUN_UID` | `0`. The supplied web launcher uses initial privileges to set the dedicated volume’s permissions, then runs the HTTP server as the unprivileged `portfolio` user. Use it with the web start command in step 4. |
| `BACKUP_KEY` | The second, independent key from step 1. |

If your database has a different name, use Railway’s variable picker to reference that service’s **private** `DATABASE_URL` in both services. Review and apply the pending variable changes. [PostgreSQL connection variables](https://docs.railway.com/databases/postgresql)

<!-- page -->

## 4. Set the start commands

Open each service’s **Settings → Deploy** and apply these values. Both services use the `Dockerfile` in the top-level folder. Leave the custom build command empty. For this package, startup automatically applies the versioned database migrations. Leave the pre-deploy command empty. [Dockerfile detection](https://docs.railway.com/builds/dockerfiles) · [Start commands](https://docs.railway.com/deployments/start-command)

| Setting | `web` | `worker` |
| --- | --- | --- |
| Custom Start Command | `python -m ops.railway_web` | `python -m app.manage worker` |
| Healthcheck Path | `/health/ready` | Leave empty |
| Public domain | Generate one in step 6, target port `8000` | Leave empty |
| Instances | One, with its image volume | One, continuously running |
| Serverless / App Sleeping | Off for this guide | Off so it can deliver reset messages |

Save the changes. The Railway web launcher accepts the platform probe on the readiness route and preserves the normal hostname checks on the rest of the site. The readiness route queries the database. The worker does not serve HTTP. [Railway health checks](https://docs.railway.com/deployments/healthchecks)

## 5. Upload the app from your PC

In the PowerShell window you opened in step 1, run the first two commands. In the selection menus, choose your workspace, **Ashmith Creations**, and **production**. If asked to select a service, choose **web**. Read the project and environment printed by `railway status` before deploying.

```powershell
railway link
railway status
```

Run these commands one at a time from the folder containing `Dockerfile`. Each service needs its own upload, even though both use the same files. [Deploy a local folder](https://docs.railway.com/cli/deploying)

```powershell
railway up --service web --environment production
railway up --service worker --environment production
```

**Check the result:** Open each service’s **Deployments → latest deployment → Logs**. The web build should detect the Dockerfile and the deployment should become active. The worker should stay running. Quiet logs are normal when its queue is empty. If one service fails, correct its settings and redeploy it before continuing.

## 6. Connect the public website address

1. Open **web → Settings → Networking → Public Networking → Generate Domain**. Select target port **8000**. Copy the complete HTTPS address Railway assigns. [Generate a domain](https://docs.railway.com/networking/domains/working-with-domains)
2. Set the shared `APP_ORIGIN` to that exact address, such as `https://YOUR-SERVICE.up.railway.app`. Use your actual hostname with no path. Apply the change to **both web and worker** and deploy the pending changes. Redeploy both if necessary.
3. Open the domain followed by `/health/ready`. Check for `status` equal to `ready` and `release` equal to `1.0` for the base portfolio. Open the domain by itself to see the four portfolio cards. The first boot contains draft records and no published film or projects.

<!-- page -->

## 7. Create the only admin account

In PowerShell on your PC, connect to the running web service. If Railway prompts on first SSH use, follow its key-registration flow. Windows needs its OpenSSH Client for this step. [Railway SSH](https://docs.railway.com/cli/ssh)

```powershell
railway ssh --service web --environment production
```

The next commands run **inside the Railway shell**. Replace the example with the private inbox that the owner controls.

```sh
cd /srv/portfolio
python -m app.manage check
python -m app.manage provision --email owner@example.com
exit
```

The worker sends a single-use setup link to the registered inbox. Open it on the real website domain, set a passphrase of **15–256 characters**, then sign in at `/admin`. The default link expires after 30 minutes. If an admin already exists, use `/admin/forgot`. Run provisioning once per new database.

## 8. Publish your first work and test it

1. Open **Admin → Site settings**. Add your public business WhatsApp number with `+` and its country code. For an Indian business number, use `+91` followed by its ten digits. Add About text or branding if desired. Choose **Save draft → Preview → Publish this revision** and confirm.
2. Open **Stark**. Add the film’s synopsis, a trailer link and a named character with a photograph and alternative text. Preview and publish. Stark’s permanent public route is `/stark`.
3. Open **Edits → Add project**. Add a title, shared description, image and YouTube or eligible Instagram video link. Save, preview and publish. Create one YouTube card and one Instagram card. Select the destination for each Instagram card.
4. In a private browser window, visit `/stark`, `/youtube`, `/instagram` and `/edits`. Play a cleared trailer, open its original link and open a project enquiry. Verify the WhatsApp recipient and draft, then cancel the message.
5. Unpublish a test project. Its public detail link should become unavailable. Restore it and confirm it returns. Redeploy **web** once and check that the photograph and project still appear. A brief interruption can occur while Railway remounts the volume. [Volume deployment behaviour](https://docs.railway.com/volumes/reference)
6. Sign out and use **Forgot password** once with the real owner inbox. Confirm the email arrives, the link opens the correct domain, the new password works and signed-out visitors cannot see drafts. This checks the complete recovery path.

**Optional custom domain:** In **web → Settings → Networking**, add the hostname and use port `8000`. Enter the CNAME and verification TXT records Railway displays at your DNS provider. After HTTPS is active, change shared `APP_ORIGIN` to the custom HTTPS origin and redeploy both services. Use that canonical host for visitors and fresh recovery links. [Custom domain setup](https://docs.railway.com/networking/domains/working-with-domains)

<!-- page -->

## 9. Back up the portfolio

In Railway, open the **Backups** tab on **Postgres** and on **web**. Enable or confirm a daily schedule for each respective volume and check the first successful backups. Postgres holds records. The web volume holds photographs. The two platform snapshots can be taken at different times. [Railway backups](https://docs.railway.com/volumes/backups)

For an encrypted export that includes both records and images, connect to `web` over SSH as in step 7. Run this in the **Railway shell**. It assigns fresh filenames and prints a timestamp you will use for the download.

```sh
cd /srv/portfolio
umask 077
tag=$(date -u +%Y%m%dT%H%M%SZ)
python -m app.manage backup "/tmp/$tag.acb"
python -m app.manage markers "/tmp/$tag.json"
echo "$tag"
exit
```

On your **PC**, enter the timestamp when prompted. Use a private directory outside the source folder. Choose separately protected backup and ledger destinations for long-term retention. The ledger records later withdrawals, erasures and access revocations.

```powershell
$tag = Read-Host "Paste the timestamp"
$b = Join-Path $HOME "Ashmith-private-backups"
$l = Join-Path $HOME "Ashmith-private-ledgers"
New-Item -ItemType Directory -Force -Path $b,$l | Out-Null
railway service files download "/tmp/$tag.acb" "$b/$tag.acb" --service web
railway service files download "/tmp/$tag.json" "$l/$tag.json" --service web
```

Run the downloads in the linked **production** project. Verify both downloaded files are nonempty. Copy the ledger to independent protected storage and keep the key separately. Export a **fresh ledger immediately after withdrawal, restoration, erasure or owner revocation**, even if the last full backup is still recent. Temporary container files disappear on redeploy. [Railway file downloads](https://docs.railway.com/cli/service)

**Restore drill:** Use a fresh isolated environment with no live traffic, the original backup key, the encrypted snapshot and the most recent protected ledger. Run the following with private local paths. Review the recovered data, reset the owner credential in the isolated copy, record release approval, and promote only into an empty destination. The included `docs/OPERATIONS.md` gives the environment settings and the exact `recover`, `release-reviewed-restore` and `import-reviewed` commands. Keep the running site intact until the candidate passes the tests in step 8.

```sh
python -m app.manage restore snapshot.acb --into recovered --markers latest-ledger.json
```

## 10. Update and monitor the site

Use the **admin panel** for content changes. For a **software update**, back up first and rerun both `railway up` commands from the updated source folder. Check readiness, login and a published image. For a code rollback, use each service’s **Deployments** menu to restore the same known-good application release on web and worker. Treat database or media recovery as a separate operation. [Deployment actions](https://docs.railway.com/deployments/deployment-actions)

Monitor the canonical `/health/ready` URL externally and review backup success, disk usage, worker errors and billing. Railway’s built-in deployment probe runs at deployment time. The bundle includes `ops/probe.py` for recurring checks and `docs/OPERATIONS.md` for cleanup and recovery procedures.

<!-- page -->

## Troubleshooting

| What you see | What to check |
| --- | --- |
| PowerShell says scripts are disabled | Run `railway.cmd` in place of `railway`. The npm install command already uses `npm.cmd`. Reopen the terminal if a new Node installation is missing from PATH. |
| Railway builds the wrong thing or cannot find the launcher | Open the extracted folder that contains `Dockerfile`. Confirm `ops/railway_web.py` is present. Upload that folder to both services. |
| Web is active but the browser shows **Unknown site host** | Set shared `APP_ORIGIN` to the exact public HTTPS origin, apply to web and worker and redeploy. Open that hostname. The temporary bootstrap hostname is only for initial setup. |
| 502 or readiness check fails | Set web `PORT=8000`, public target port `8000`, command `python -m ops.railway_web` and check path `/health/ready`. Check database readiness and both services’ private database reference. |
| Privacy, key or volume error at startup | Review the nonempty policy at `app/privacy.txt` and the matching container path. Check that each generated key has 32 decoded bytes. Confirm the web volume mount and `DATA_DIR` match exactly. Use the supplied launcher when setting the web startup UID. |
| Admin setup email never arrives | Confirm Pro or higher on the account hosting the worker, a running worker, the same `APP_SECRET` and database on both services, verified `MAIL_FROM`, STARTTLS port 587, provider logs and spam folder. Redeploy the worker after a plan upgrade and request a fresh link at `/admin/forgot`. |
| SSH says no deployment or no key | Wait for a successful web deployment. Check `railway status` and use the linked production environment. Register the SSH key offered by `railway ssh`. |
| Saved project is invisible or photos vanish after redeploy | Preview and explicitly publish the saved revision. Verify Postgres stayed linked, `ASSET_STORE=files` and the original image volume is still attached to web at `/var/lib/portfolio`. |
| WhatsApp is unavailable, or a video opens only on its provider | Publish a valid international business number in Site settings. Check the saved video URL, public visibility and provider embedding permissions. |

## Verification scope

See `docs/TEST_REPORT.md` for the local Django, React, PostgreSQL and launcher checks. The instructions above prepare a live deployment. Complete the domain, persistent volume, mailbox delivery and backup checks in the selected environment before launch.
