# WASESA: Wase Students Association platform

A public website and a demonstration admin portal for WASESA, the umbrella association of Wase (Plateau State) students in higher institutions across Nigeria, including graduates and alumni.

**Status: demonstration build.** All names, figures, candidates, results, finances and dates are sample data, clearly badged as such. Nothing here is official until the association confirms it. This is *not* a school portal, grading system, fee-payment system or online voting system.

**Stack:** Python, Django, Django templates, Bootstrap 5, HTMX, SQLite (PostgreSQL-ready), Bootstrap Icons, Leaflet with OpenStreetMap. Fonts (Inter, Source Serif 4), Bootstrap, HTMX and Leaflet are bundled in `static/`, so pages make no third-party requests except OpenStreetMap map tiles when the office map is enabled.

---

## Quick start (Windows PowerShell)

```powershell
cd C:\wasesa
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py create_demo_admin
python manage.py runserver
```

- Public site: http://127.0.0.1:8000/
- Officer portal: http://127.0.0.1:8000/portal/login/ (use the username and one-time password printed by `create_demo_admin`; run it again to reset)
- Django admin: http://127.0.0.1:8000/django-admin/ (same login)
- If PowerShell blocks activation: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

macOS/Linux: `python3 -m venv .venv && source .venv/bin/activate`, then the same `pip`/`manage.py` commands.

Run the tests (56) with `python manage.py test`.

---

## What is in it

**Public site (8 sections):** Home, About, Leadership, ELCOM (committee, guidelines, timetable, candidates, results), News & Announcements, Events & Programmes, Membership (with registration), Contact & Location (form and map), plus a Privacy Notice.

**Officer portal (`/portal/`):** one dashboard with workspaces for President, Vice President, General Secretary, Assistant Secretary, Treasurer, Financial Secretary, PRO, Welfare Director, Social Director, ELCOM and other appointed officers. Management screens: membership records (approve/decline), announcements, events, contact messages, ledger, dues and levies (bookkeeping only), task trackers and ELCOM candidates/results.

**Layout**

```
config/            settings (base / dev / prod), root URLs
apps/core          home, about, privacy, shared context, seed_demo command
apps/leadership    officers
apps/announcements news and notices
apps/events        meetings, conventions, seminars, past activities
apps/members       membership registration and records
apps/elections     ELCOM: committee, guidelines, timetable, candidates, results
apps/contact       contact form and messages
apps/dashboard     officer portal, ledger, levies, trackers, activity log
templates/         base layouts, partials, one folder per app
static/            theme.css, dashboard.css, fonts, vendored libraries
fixtures/          demonstration data (all flagged as sample)
```

---

## Sample data and placeholders

- `python manage.py seed_demo` loads every file in `fixtures/` (safe to re-run).
- Every demo record has `is_demo = True` and shows a **Sample** badge. When a record becomes real, untick *is demo* in the portal or Django admin and the badge disappears.
- Officer names show "Name to be confirmed". About text, the constitution, electoral guidelines and the welcome message are marked placeholders. No leadership names, contact details, office coordinates or constitutional provisions are invented.

### Before using it with real members

1. **Official details:** replace placeholder text (About, welcome message, constitution, guidelines) and add real officers, photographs and biographies.
2. **Brand:** confirm the official colours and change the variables at the top of `static/css/theme.css`.
3. **Contact and map:** in PowerShell, run `Copy-Item .env.example .env` (or `cp .env.example .env` in a Unix-like shell), then fill in `CONTACT_PHONE`, `CONTACT_EMAIL`, `CONTACT_ADDRESS`, the social links, and `OFFICE_LATITUDE` / `OFFICE_LONGITUDE`. The map and pin appear only once coordinates are set.
4. **Privacy notice:** the notice at `/privacy/` is a draft. Have the association's officers review it (including contact, retention and legal details marked "to be confirmed", ideally with someone who knows Nigerian data protection requirements) before collecting real personal data.
5. **Remove demo data:** delete the sample records (Django admin), or start from a fresh database without running `seed_demo`.
6. **Accounts and access:** create real staff accounts with strong passwords; delete the `demo` user. Role workspaces are currently *simulated*: any signed-in staff user can open any workspace. Real per-role permissions are future work.
7. **Finance records** are bookkeeping only. The platform processes no payments and holds no voting.

---

## Configuration

Settings read environment variables (via `python-decouple`, from the environment or a `.env` file). See `.env.example`.

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Required in production |
| `DJANGO_DEBUG` | `True` for local development only |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames (required in production) |
| `DB_ENGINE` | `sqlite` (default) or `postgres` |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL connection |
| `CONTACT_*`, `SOCIAL_*`, `OFFICE_LATITUDE`, `OFFICE_LONGITUDE` | Public contact details (blank means "To be confirmed") |

`manage.py` uses `config.settings.dev`; `wsgi.py`/`asgi.py` use `config.settings.prod`.

### Moving to PostgreSQL

```powershell
pip install "psycopg[binary]"
$env:DB_ENGINE="postgres"; $env:DB_NAME="wasesa"; $env:DB_USER="wasesa"; $env:DB_PASSWORD="..."; $env:DB_HOST="localhost"
python manage.py migrate
```

No SQLite-specific features are used, so this is a configuration change.

### Production checklist

- Set `DJANGO_SECRET_KEY` and `DJANGO_ALLOWED_HOSTS`. `prod.py` refuses to start without them.
- Serve over HTTPS (`prod.py` enables secure cookies, SSL redirect and HSTS; set `DJANGO_BEHIND_PROXY=True` behind a reverse proxy and `DJANGO_CSRF_TRUSTED_ORIGINS` if needed).
- `python manage.py collectstatic`, then serve `staticfiles/` and `media/` from your web server.
- Run with a production server (for example gunicorn on Linux, waitress on Windows), not `runserver`.
- Check with `python manage.py check --deploy` using the production settings.
- Back up the database and `media/` regularly (they hold member data).
- Contact messages and membership registrations are stored only in the database. No email sending is configured.

---

## Design notes

- Fonts: Source Serif 4 (headings) and Inter (body), served locally (SIL Open Font License, see `static/fonts/`).
- Theme: navy, white and gold via CSS variables. Respects reduced-motion preferences; includes skip link, keyboard focus styles and labelled controls.
- HTMX powers filtering, tabs and in-place actions; every one also works as a normal link or form without JavaScript.
- `apps/core/tests.py` audits every public and portal page for headings, landmarks, duplicate IDs, image alt text and form labels.

## Known limitations (by design for this MVP)

- No real per-role permissions, email sending, file-based document library, or online voting.
- Welfare and task trackers must not hold personal details; the forms say so.
