# Dhun Sehgal: portfolio

A single-page pixel-art portfolio with a private dashboard at `/admin`.

## Run it on your computer

You need Python 3.11 or newer. The website is already built, so Node.js is only needed if you change the design.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py owner           # choose the email and password for your dashboard
python manage.py run
```

- Portfolio: http://localhost:5000
- Dashboard: http://localhost:5000/admin

Forgot your password? Run `python manage.py owner` again.

## Edit your content

1. Log in at `/admin` and pick a section.
2. Edit, then **Save and preview**. Nothing is public yet.
3. **Publish**. Visitors see the change on their next page load.

To change your resume: **Home > Resume (PDF) > Replace PDF**, then publish.

Every publish keeps a copy; **Overview > Earlier versions** can bring one back.

## Change the design

```bash
cd frontend
npm install
npm run dev      # http://localhost:5173, with the backend running too
npm run build    # updates the version the backend serves
```

| Where | What |
|---|---|
| `frontend/src/site/sections` | One file per section of the page |
| `frontend/src/site/components` | Alien, menu, project window, shared pieces |
| `frontend/src/admin` | Dashboard |
| `frontend/src/styles.css` | Colours, pixel frames, buttons |
| `tools/make_art.py` | Draws every picture; edit and rerun to change the art (needs `pip install numpy`) |
| `backend/app/schema.py` | Every editable field, its label and its limits |
| `backend/app/models.py` | Database tables |
| `backend/app/routes` | `public.py` for visitors, `auth.py` for login, `admin.py` for the owner |
| `backend/app/security.py` | Sessions, request checks, rate limits, headers |

Run the tests with `cd backend && python -m pytest`.

## When you want it online

One Python web service runs everything. Settings are explained in `backend/.env.example`.

1. Create a PostgreSQL database (Supabase works) and copy its connection string.
2. On your host, set `APP_ENV=production`, a random `SECRET_KEY`, `DATABASE_URL`, and `TRUSTED_PROXIES=1` if the host puts a proxy in front (most do).
3. Install with `pip install -r backend/requirements.txt`; start with `cd backend && gunicorn wsgi:app`.
4. Create your login by running `python manage.py owner` in the host's terminal. No terminal? Set `OWNER_EMAIL` and `OWNER_PASSWORD` for the first start, then delete them.

Uploaded images live in the database, so they survive redeploys. On PostgreSQL the app turns on row level security for its tables and removes Supabase's public roles, so the data can only be reached through this server.

## Security summary

- One owner account. The password is stored only as a scrypt hash.
- Every `/api/admin` route passes the same server-side login check; a test calls each one as a visitor and expects a refusal.
- Changes need a per-session token and must come from the same site.
- Five wrong passwords from one address pause logins for 15 minutes.
- Visitors receive the last published copy. Drafts, hidden items and unused uploads are never sent.
- Uploads are decoded and re-saved as plain images; SVG and disguised files are refused.
