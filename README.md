# Reverse Browse — Safaricom Showcase Simulation

**Reverse Browse** is a working simulation of a Safaricom-style *reverse-charged data*
service — like Reverse Call, but for internet data. A customer with no bundle can
request, accept, or redeem a small sponsored data session paid for by another person,
a sponsor, or an institution. Before browsing starts they see **who pays, what is
covered, how much data remains, and when it expires** — and can stop at any time.

Built to demonstrate at a Safaricom Customer Care shop and to support a pilot proposal.

> **Simulation only.** No real Safaricom billing, M-PESA, USSD gateway, or live network
> policy control is connected. No browsing history is stored or sold.

---

## What works (all functional, end to end)

**Customer journey (`/sponsored`)**
- Active sponsor offers with payer, covered activity, MB cap, expiry, eligibility
- Accept / decline (declined offers stay hidden), optional eligibility code
  (demo: `STUDENT2026` on the student pack), per-offer scope picker
- **Browse gate:** enter a website on an active session → the server checks it against
  the approved scope, charges only the estimated MB if allowed, returns a launch URL.
  Out-of-scope destinations are blocked (403) and never charged. The destination is
  **never persisted** — only MB + a coarse category are recorded.
- Data meter per session (used / remaining / limit, expiry, status), stop anytime,
  scope changes restricted to sponsor-approved sites/apps
- Gift voucher codes (`RB-…`) redeemable for a fixed bundle (one-time, expiring)
- “Please Browse Me” requests to a sponsor by code (`SAFARICOM`, `LIBRARY`, `HEALTH`),
  with purpose only — sponsors approve/deny from `/sponsor`
- Person-to-person data transfers and emergency-access bundles
- Support/dispute tickets; privacy page; low-data page `/lite/` (zero JavaScript)

**One shared signature document (`/documents`)** ⭐
- A **single** Safaricom Customer Care representation document
  (ref `RB-SAF-REP-2026-01`). **Many people sign the same document**: digitally
  (name, county, role, optional drawn signature, consent) or on the printed paper
  sheet (blank rows in the same PDF).
- Phone numbers are stored only as SHA-256 hashes (duplicate prevention) and never
  displayed. Duplicate signers are rejected (409).
- *Download PDF* regenerates the one document with **every signature so far**;
  *Print sheet* gives a shop-ready page. See `docs/REPRESENTATION_PACK.md`.

**Sponsor & ISP dashboards (`/sponsor`, `/isp`)** — aggregate-only totals
(budget, spent, remaining, cost, sessions, availability, fair-use alerts, daily bars).
No individual browsing activity, hashes, emails, or billing details are ever exposed.

**Privacy by design** — users are identified only by a SHA-256 hash of an opaque
client token; usage records hold MB + coarse category only (no URLs/hostnames);
fair-use signals use amounts/timing/counts only.

**Responsive & accessible** — mobile-first layouts, sticky nav with mobile menu,
keyboard/screen-reader labels, skip link, large-text & high-contrast toggles,
language selector (EN/SW/FR/AR/ES, RTL for Arabic), reduced-motion support.

## Pages

| Path | Page |
|---|---|
| `/` | Home — product overview + simulation demo entry |
| `/sponsored` | Offers, meter, browse gate, vouchers, sponsor requests |
| `/documents` | **One shared document — sign it** (print/PDF included) |
| `/proposal` | Proposal + all printable PDFs |
| `/sponsor` | Sponsor dashboard, campaign & voucher creation, request approvals |
| `/isp` | ISP/network aggregate dashboard |
| `/transfers`, `/emergency` | Share sponsored data · emergency bundles |
| `/support`, `/privacy` | Tickets · privacy notice & controls |
| `/lite/` | Zero-JS low-data page (served by Django) |
| `/documents/<slug>/print/` | Print view of the single document + paper rows |
| `/datasources`, `/search`, `/history` | Legacy technical demo pages (under “More”) |

## Quick start (local)

Prerequisites: Python 3.11+, Node.js 20+.

```powershell
cd C:\Softwares\Reverse-b\backend
.\venv\Scripts\python.exe -m pip install -r requirements.txt   # first run only
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py seed_sponsorship
.\venv\Scripts\python.exe manage.py ensure_documents

cd ..\frontend
npm install      # first run only
npm run build

cd ..\backend
.\venv\Scripts\python.exe manage.py runserver
```

Open **http://localhost:8000/** (Django serves API + app + docs + `/lite/` on one port).
For hot-reload frontend dev, run `npm run dev` in `frontend/` → http://localhost:5173.

Demo admin (local only): `admin` / `admin` at `/admin/` — disabled whenever
`DEBUG=false` / `ALLOW_DEMO_ADMIN=false`. See `docs/DEPLOYMENT_GUIDE.md`.

## Deploy on Render

Blueprint included (`render.yaml`: PostgreSQL + web service, health check
`/api/health/`). Full step-by-step — including manual settings, env-var table,
free-tier caveats (spin-down, 30-day DB), domain and rollback — is in
**`docs/DEPLOYMENT_GUIDE.md`**. Short version: Render → New → Blueprint → connect
this repo → set superuser vars → deploy → verify `/api/health/`, `/sponsored`,
`/documents`.

## Safaricom shop pack

Print-ready PDFs in `docs/` (also at `/docs/...` in the app):

| PDF | Use |
|---|---|
| `Safaricom-Reverse-Browse-Proposal.pdf` | Full proposal |
| `Representation-Pack.pdf` | **Take to the shop:** checklist, pitch script, stamp log, follow-up letter |
| `Single-Shared-Representation-Document.pdf` | Blank paper sheet — many people sign this one document |
| `Safaricom-Customer-Care-Handout.pdf` | Leave-behind handout |
| `Willing-User-Participation-Signup-Form.pdf` | Individual fallback interest slip |
| `Deployment-Guide.pdf` | Local + Render deployment |

Regenerate all PDFs after editing sources:
`backend\venv\Scripts\python.exe scripts\generate_docs_pdfs.py`

Markdown sources: `docs/SAFARICOM_PROPOSAL.md`, `docs/REPRESENTATION_PACK.md`,
`docs/CUSTOMER_CARE_HANDOUT.md`, `docs/WILLING_USER_SIGNUP_FORM.md`,
`docs/DEPLOYMENT_GUIDE.md`.

## API (base: `/api/sponsorship/` unless noted)

| Method & path | Purpose |
|---|---|
| `GET /health/` (also `/api/health/`) | Liveness + DB check (Render health-check target) |
| `GET /privacy/` | Privacy notice JSON |
| `GET /offers/` · `POST /offers/<id>/accept/` · `…/decline/` | Offers & consent |
| `GET /my-access/` | Your sessions + total remaining MB |
| `POST /sessions/<id>/stop/` · `PATCH …/scope/` · `POST …/usage/` | Stop, re-scope, record coarse usage |
| `POST /sessions/<id>/browse/` | **Browse gate:** `{destination, category, app, estimated_mb}` → allowed/blocked + launch URL (destination never stored) |
| `GET /sponsors/` | Public picker data (`id, name, code, allow_requests` only) |
| `GET/POST /campaigns/` · `GET /sponsor/dashboard/` · `GET /isp/dashboard/` | Campaigns & aggregate dashboards |
| `GET/POST /vouchers/` · `POST /vouchers/redeem/` | Gift codes |
| `GET/POST /requests/` (`?all=1` = sponsor queue) · `POST /requests/<id>/decide/` | “Please Browse Me” flow |
| `GET/POST /support/tickets/` · `POST /availability/` | Support · ISP availability samples |
| `GET/POST /transfers/` · `GET/POST /emergency/` | Data sharing · emergency bundles |
| `GET /export/csv/` | Aggregate-only CSV export |
| `GET /api/documents/` · `GET /api/documents/<slug>/` | Shared document(s) + public signatures |
| `POST /api/documents/<slug>/sign/` | Append one signature to the single document |
| `GET /api/documents/<slug>/pdf/` | Living PDF with all signatures + paper rows |

Every sponsorship request carries the anonymous token via `X-User-Token` header
(set automatically by the frontend). Tokens are stored only as SHA-256 hashes.

## Tests

```powershell
cd C:\Softwares\Reverse-b\backend
.\venv\Scripts\python.exe manage.py test sponsorship   # 20 tests: API, browse gate, eligibility, multi-sign document
.\venv\Scripts\python.exe manage.py check
cd ..\frontend; npm run build
```

## Tech stack

Django 6 + DRF · PostgreSQL (Render) / SQLite (local) · React 19 + Vite + Tailwind 4 ·
WhiteNoise + Gunicorn · fpdf2 (printable PDFs).

## Repo layout

```
backend/   Django project (databrowser legacy demo + sponsorship = Reverse Browse)
frontend/  React SPA (built to frontend/dist, served by Django)
docs/      Markdown sources + generated PDFs (proposal, shop pack, deployment)
scripts/   generate_docs_pdfs.py (+ legacy test helpers)
render.yaml / Procfile   Render Blueprint / Procfile deployment
```

## Notes

- For a real pilot, integrate inside Safaricom-approved systems: USSD/MySafaricom,
  identity & consent, bundle charging/settlement, network policy, fraud/risk,
  observability. Never deploy the demo credentials or `DEMO_MODE=true` publicly
  beyond a showcase.
- The 2-minute demo script and the receiving-stamp log for the shop visit are in
  `docs/REPRESENTATION_PACK.md`.
