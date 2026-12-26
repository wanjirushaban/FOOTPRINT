# Footprint

Forensic Open-source OSINT Tool for Public Record Investigation Network Tracing

A web-based tool that takes a single digital identifier (email, username, domain, or IP
address) and searches multiple public sources at once — breach databases, social media
platforms, WHOIS/domain records, IP geolocation services, and GitHub — combining the
results into one correlated report with a risk score, timeline, and audit trail.

Built to match the project's Proposal, SRS, and SDS documents (KCA University, BISF
Final Year Project — Footprint).

## Stack

- **Backend**: Python, FastAPI, SQLAlchemy (async), PostgreSQL, JWT auth
- **Frontend**: React (Vite), React Router, Axios
- **Modules**: HaveIBeenPwned (breach), Sherlock-style profile probing (social media),
  WHOIS-JSON (domain), ip-api.com (IP geolocation), GitHub public API

## Project layout

```
footprint/
├── backend/
│   ├── app/
│   │   ├── main.py                 FastAPI app entrypoint
│   │   ├── core/                   config, database session, security, auth deps
│   │   ├── models/                 SQLAlchemy models (7 tables, matches SDS ERD)
│   │   ├── schemas/                 Pydantic request/response schemas
│   │   ├── modules/                 the 5 independent source connectors + registry
│   │   ├── services/                 correlation engine, risk scoring, audit log, PDF export
│   │   └── routers/                 auth, investigations, reports, audit endpoints
│   ├── db_init.sql                  raw SQL schema (alternative to auto-create)
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── views/                   Login, Search, Timeline, Risk, AuditLog, AppShell
│   │   ├── api/client.js            axios client + endpoint wrappers
│   │   └── AuthContext.jsx          auth state + JWT storage
│   └── package.json
└── docker-compose.yml
```

## Quick start (Docker)

```bash
cd footprint
docker compose up --build
```

This starts PostgreSQL and the backend. Then run the frontend separately:

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`. The backend API docs are at `http://localhost:8000/docs`.

## Quick start (manual)

**1. Database**

Create a PostgreSQL database and user matching `.env`, or run `db_init.sql` directly:

```bash
createdb footprint_db
psql footprint_db < backend/db_init.sql
```

(Tables are also auto-created on backend startup via SQLAlchemy, so this step is optional
for development.)

**2. Backend**

```bash
cd backend
cp .env.example .env      # edit DATABASE_URL, SECRET_KEY, and API keys as needed
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**3. Frontend**

```bash
cd frontend
npm install
npm run dev
```

## First use

1. Register an account: `POST /api/auth/register` with `{"username": "...", "password": "...", "role": "investigator"}`
   (or `"role": "supervisor"` for audit-log access).
2. Log in through the web UI at `/login`.
3. Go to **Search**, enter an identifier, select modules, and run the investigation.
4. View correlated results, risk score, and export as PDF.
5. Supervisors can review the full audit trail under **Audit Log**.

## Notes on external APIs

- **HaveIBeenPwned** requires a paid API key (`HIBP_API_KEY` in `.env`) for breach lookups.
  Without a key, the module returns a clear "API key missing" error rather than failing silently.
- **GitHub API** works unauthenticated but with a low rate limit; add a `GITHUB_TOKEN` for
  higher limits.
- **ip-api.com** and the WHOIS endpoint used are free-tier services suitable for a prototype;
  swap for licensed providers in a production deployment.
- Per FR-11, if any one module fails or times out, the others still return — the system never
  fails the whole search because of one source.

## Security & scope notes

- All identifiers searched are matched only against public data — no private account access,
  no interception, consistent with the project's stated legal boundary (Kenya's Data Protection
  Act, 2019).
- Every search is logged to `AUDIT_LOG` with the investigator, identifier, modules, and
  timestamp. Investigator accounts cannot edit or delete audit entries (FR-22) — enforced
  structurally, since no update/delete route exists for that table.
- Passwords are hashed with bcrypt; sessions use JWT bearer tokens.
