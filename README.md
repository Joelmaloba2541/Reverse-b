# Reverse Browse (Safaricom Simulation)

**Reverse Browse** is a Safaricom-style "reverse browsing" product simulation: it lets a customer browse on the charge of another person or a sponsor, similar to **Reverse Call** but for mobile data.

This repository contains:
- a working **Django + React** simulation,
- a **low-data/USSD-ready** access page,
- **privacy-by-design** controls (no browsing history stored),
- **sponsor/ISP aggregate dashboards**, and
- **print-ready PDF documents** for presenting the proposal at a Safaricom Customer Care shop and collecting willing pilot participants.

> **Simulation only.** No real Safaricom billing, M-PESA, USSD gateway, or live network policy control is connected.

## What the app demonstrates

- **Reverse Browse flow (like Reverse Call):** request/accept sponsored browsing when a customer has no data.
- **Clear sponsor/data meter:** who is paying, covered activity, remaining MB, total MB, expiry, status.
- **User consent & control:** sponsorship is optional; user can accept, decline, stop, and choose allowed apps/sites.
- **Sponsor rules & spending limits:** budgets, per-user caps, time windows, eligibility, approved domains/apps, impression/use limits.
- **Flexible sponsorship options:** service-specific, fixed bundle, group/eligibility, ad-sponsored, gift voucher code, "Please Browse Me" request.
- **Fair-use/fraud protection (privacy-safe):** coarse aggregate signals (unusual volume, rapid repeats, capped/expired reuse) - no URLs or personal content inspected.
- **Privacy protections:** no browsing history/URLs/hostnames/device IDs/precise location stored; user identified only by a SHA-256 hash of an opaque random token; sponsors/ISP see aggregates only; no sale of identifiable browsing data.
- **Low-data access:** zero-JavaScript `/lite/` page and simulated USSD/text endpoint `/lite/ussd/`.
- **Support & disputes:** missing data, failed session, unexpected charge, inappropriate sponsor content.
- **Dashboards:** sponsor and ISP aggregate usage/cost/performance/availability (no individual browsing activity).
- **Accessibility/language:** keyboard/screen-reader labels, high-contrast/large-text options, language selector, mobile-friendly UI.

## Documents (PDF) - for Safaricom Customer Care shop

Printable PDFs are in `docs/` (also copied to `frontend/public/docs/`):

- `docs/Safaricom-Reverse-Browse-Proposal.pdf` - full Safaricom proposal (problem, solution, flows, privacy, rollout, KPIs, risks).
- `docs/Safaricom-Customer-Care-Handout.pdf` - short handout to leave at a Safaricom Customer Care shop.
- `docs/Willing-User-Participation-Signup-Form.pdf` - printable sign-up form for willing pilot participants (when Safaricom approves).
- `docs/Deployment-Guide.pdf` - deployment/demo guide.

Markdown copies: `docs/SAFARICOM_PROPOSAL.md`, `docs/CUSTOMER_CARE_HANDOUT.md`, `docs/WILLING_USER_SIGNUP_FORM.md`, `docs/DEPLOYMENT_GUIDE.md`.

## Quick start (local demo)

### Prerequisites
- Python 3.10+ (workspace venv included)
- Node.js 18+ and npm

### 1) Backend (Django)

```powershell
cd D:\Softwares\Reverse-b\backend
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py seed_sponsorship
.\venv\Scripts\python.exe manage.py runserver
```

Backend: http://localhost:8000 (also serves the built React app once built)  
Admin: http://localhost:8000/admin/  
Low-data page: http://localhost:8000/lite/  
USSD simulation endpoint: http://localhost:8000/lite/ussd/

### 2) Frontend (React/Vite) - single-port demo

Build the frontend once so Django serves the entire app on port 8000:

```powershell
cd D:\Softwares\Reverse-b\frontend
npm install
npm run build
```

Then open **http://localhost:8000/** for the Reverse Browse home page, plus `/sponsored`, `/proposal`, `/lite/`, and `/admin/` on the same port.

For hot-reload frontend development instead, run `npm run dev` in `frontend/` and open http://localhost:5173 (API calls proxy to port 8000).

## Default simulation admin (important)

When the app is run/migrated, it auto-creates/ensures a superuser for the simulation:

- **Username:** `admin`
- **Password:** `admin`

You can also ensure it manually:

```powershell
cd D:\Softwares\Reverse-b\backend
.\venv\Scripts\python.exe manage.py ensure_admin
```

> **Security note:** `admin/admin` is for local simulation/demo only. Change it and disable default-admin creation before any shared or pilot deployment.

## Demo script (for a Safaricom Customer Care shop)

1. Open **Reverse Browse** (`/sponsored`) and show available Safaricom simulation offers.
2. Accept an offer and show the **meter** (payer, covered activity, remaining MB, expiry).
3. Demonstrate **user control**: stop session and/or limit allowed apps/sites.
4. Redeem a **gift code** or send a **"Please Browse Me"** request (e.g. sponsor code `LIBRARY`).
5. Open **/lite/** to show the low-data/feature-phone-friendly flow.
6. Open **Sponsor** and **ISP** dashboards to show **aggregate-only** reporting.
7. Open **Support** (dispute/report) and **Privacy** (what is/isn't collected).
8. Print the PDFs in `docs/` and collect willing-user sign-up forms.

## UI pages

- `/` - home / product overview
- `/sponsored` - offers, meter, accept/decline/stop/scope, redeem voucher, "Please Browse Me" request
- `/sponsor` - aggregate sponsor dashboard, campaign creation, voucher generation
- `/isp` - aggregate ISP dashboard and availability reporting
- `/support` - support/dispute tickets
- `/privacy` - privacy notice and user controls
- `/transfers` - sponsored data transfer simulation (anonymous token hash recipient)
- `/emergency` - emergency access bundle simulation
- `/proposal` - proposal and printable document links
- `/datasources`, `/search`, `/history` - kept technical demo pages
- `/lite/` - zero-JS low-data page (served by backend)

## API (sponsorship simulation)

Base: `/api/sponsorship/`

- `GET /health/` - liveness
- `GET /privacy/` - privacy notice (JSON)
- `GET /offers/` - active offers (optional `X-User-Token`)
- `POST /offers/<id>/accept/` - accept offer (creates consent + session)
- `POST /offers/<id>/decline/` - decline offer
- `GET /my-access/` - user sessions/meter (by token)
- `POST /sessions/<id>/stop/` - stop session
- `PATCH /sessions/<id>/scope/` - limit allowed apps/sites
- `POST /sessions/<id>/usage/` - record coarse usage (MB + category only)
- `GET /sponsors/` - sponsor list (public picker data)
- `GET/POST /campaigns/` - list/create campaigns
- `GET/POST /vouchers/` - list/create gift codes
- `POST /vouchers/redeem/` - redeem gift code
- `GET/POST /requests/` - list/create "Please Browse Me" requests
- `POST /requests/<id>/decide/` - approve/deny request (`decision`: `approved` or `denied`)
- `GET /sponsor/dashboard/?sponsor_id=` - aggregate sponsor dashboard
- `GET /isp/dashboard/` - aggregate ISP dashboard
- `GET/POST /support/tickets/` - support/dispute tickets
- `POST /availability/` - record availability sample (aggregate)
- `GET/POST /transfers/` - list/create sponsored data transfers (anonymous hashes only)
- `GET/POST /emergency/` - list/create emergency access grants
- `GET /export/csv/?campaign_id=` - export aggregate CSV (no individual browsing data)

Low-data/USSD simulation:
- `GET/POST /lite/` - zero-JS low-data page
- `POST /lite/ussd/` - USSD/text flow simulation

## Privacy model (enforced by design)

- **User identity:** opaque client token, stored only as SHA-256 hash.
- **No browsing history:** no URLs, hostnames, page content, search terms, device IDs, or precise location.
- **Usage records:** MB amount + coarse destination category only.
- **Dashboards:** aggregates only (no individual browsing activity).
- **User control:** accept/decline/stop/scope; support/dispute flow.

## Tests

```powershell
cd D:\Softwares\Reverse-b\backend
.\venv\Scripts\python.exe manage.py test sponsorship
.\venv\Scripts\python.exe manage.py check
```

Frontend build:

```powershell
cd D:\Softwares\Reverse-b\frontend
npm run build
```

## Notes

- The existing **Data Browser/Search** pages are kept as a small technical demo; the main Safaricom proposal simulation is under **Reverse Browse**.
- For a real Safaricom pilot, integrate with Safaricom-approved USSD/SMS, identity, consent, bundle charging, policy enforcement, fraud/risk, and observability systems. Do not use default credentials.
