# Inkwell V3 — account and database upgrade

## Fresh Windows setup (no VS Code, no Node required)

1. Keep V1/V2 folders unchanged. Stop their server with Ctrl+C.
2. Extract inkwell-v3.zip into a NEW folder, and open its project folder.
3. Do NOT copy any old .env, database or schema.sql into V3.
4. Open CMD in the project folder and run:
   py -m pip install -r backend/requirements.txt
   py run.py
5. Open http://localhost:8000. A new backend/inkwell_v3.db and a fresh private .env are created automatically.

## Accounts

- Author: http://localhost:8000/register
- Editorial: http://localhost:8000/editorial-register
- Logins: /login and /admin-login
- Each email can register only once. Authors cannot log into the editorial portal, and editors cannot log into the author portal.
- Use different email addresses for different people/accounts. Author passwords: at least 8 characters. Editorial passwords: at least 12.
- Editorial registration requires a private, email-bound, single-use invitation. In a second CMD in the project folder:
    py run.py invite
  Enter the editorial email. Paste the resulting private code into the editorial registration screen within 30 minutes.
  Alternatively, the local owner may create an admin directly with py run.py admin.
- To run both portals simultaneously, use a regular browser window and an incognito window.

## Password recovery

The login screens include Forgot password and reset-password pages. For this local demo:

1. Go to Forgot password, choose the right portal.
2. In a second CMD in the project folder, the owner runs:
   py run.py reset
3. Enter the account type (author or editorial) and email.
4. Copy the private one-time code, then choose I have a recovery code on the web page.
5. Enter code and new password, and log in again.

Codes are stored as hashes, scoped to a specific email/role, expire after 30 minutes, and are single-use. Changing/resetting a password invalidates old sessions. Users can also change passwords while signed in.

Optional real email delivery: configure SMTP_HOST, SMTP_PORT, SMTP_FROM, SMTP_USER, SMTP_PASSWORD, SMTP_SSL in backend/.env (see .env.example). Restart the server. Without SMTP, email will not be sent. A real SMTP service has not been tested. Never share code, .env or database files.

## Database

Open backend/inkwell_v3.db in DB Browser for SQLite. The application uses SQLAlchemy to create tables and formatting data automatically. database/schema.sql is a reference SQLite schema for this version. No manual SQL setup required.
Old databases are not migrated automatically. Keep the previous installation for earlier private data.

## V2 features retained

Writing editor, author profile, version history, local rule-based writing review, admin submissions, publisher directory, external submission journal, follow-up dates and checklist coverage. Optional Anthropic cloud mentor needs an API key/model and consent.

## Developer notes

To rebuild React: cd frontend; npm ci; npm run build
To test: cd backend; python -m pip install pytest; python -m pytest
This is a local prototype; do not expose real manuscripts publicly before cloud security hardening.
Before public hosting: migrate to PostgreSQL; strengthen login/reset rate limits, session cookie storage, authorization and auditing; verify mail delivery, add privacy policy, HTTPS and backups. No public deployment yet.
