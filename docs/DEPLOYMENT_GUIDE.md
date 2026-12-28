# Deployment & Demo Guide — Reverse Browse (Safaricom Simulation)

## 1. What this is
A Django + React simulation of the Reverse Browse product. It demonstrates customer flows, consent controls, sponsor rules, low-data access, and aggregate dashboards. It does **not** connect to Safaricom network/billing systems.

## 2. Prerequisites
- Python 3.10+ (workspace venv included)
- Node.js 18+ and npm
- Windows PowerShell (commands below) or equivalent shell

## 3. Run locally (Windows / PowerShell)

### Backend
```powershell
cd D:\Softwares\Reverse-b\backend
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py seed_sponsorship
.\venv\Scripts\python.exe manage.py runserver
```

- Backend: http://localhost:8000
- Admin: http://localhost:8000/admin/
- Low-data page: http://localhost:8000/lite/
- USSD simulation: POST http://localhost:8000/lite/ussd/

### Frontend (single-port demo)
```powershell
cd D:\Softwares\Reverse-b\frontend
npm install
npm run build
```

Django serves the built React app and its PDFs at **http://localhost:8000/** (including `/`, `/sponsored`, `/proposal`, `/docs/...`). Only one server is needed for the demo.

For live frontend development with hot reload, run `npm run dev` instead and open http://localhost:5173 (API requests proxy to port 8000).

## 4. Default simulation admin
The app auto-creates/ensures a superuser on migration/startup:
- **Username:** `admin`
- **Password:** `admin`

Manual ensure:
```powershell
cd D:\Softwares\Reverse-b\backend
.\venv\Scripts\python.exe manage.py ensure_admin
```

**Security note:** Change this before any shared or pilot deployment.

## 5. Demo script (Safaricom Customer Care shop)
1. Open `/sponsored` — show available offers and sponsor code.
2. Accept an offer — show meter (payer, covered activity, remaining MB, expiry).
3. Stop session / change scope — show user control.
4. Redeem gift code or send "Please Browse Me" request (sponsor code e.g. `LIBRARY`).
5. Open `/lite/` — show low-data/feature-phone friendly flow.
6. Open `/sponsor` and `/isp` — show aggregate dashboards (no individual browsing history).
7. Open `/support` and `/privacy` — show dispute flow and privacy notice.
8. Print PDFs from `docs/` and collect willing-user sign-up forms.

## 6. Configuration / environment
| Item | Default / note |
|---|---|
| Database | SQLite (`db.sqlite3`) for simulation. Use PostgreSQL for pilot. |
| Admin credentials | `admin` / `admin` (auto-created). CHANGE before shared/pilot deployment. |
| Secret key / debug | Use environment variables and `DEBUG=False` in production. |
| Allowed hosts / CORS | Configure for your domain. |
| Static files | Run `collectstatic` and serve via Nginx/CDN for production. |

## 7. Pilot deployment (recommended)
- Backend: Gunicorn/Uvicorn behind Nginx; PostgreSQL; HTTPS; secure secrets.
- Frontend: `npm run build` and serve `frontend/dist` through Nginx/CDN (Django serves it directly for local demo only).
- Set strong admin password and disable default admin creation in production.
- Integrate real USSD/SMS, identity, bundle charging, and policy enforcement only inside Safaricom-approved systems.
- Enable logging, monitoring, backups, rate limits, and audit reviews.

## 8. Useful commands
```powershell
cd D:\Softwares\Reverse-b\backend
.\venv\Scripts\python.exe manage.py test sponsorship
.\venv\Scripts\python.exe manage.py seed_sponsorship
.\venv\Scripts\python.exe manage.py ensure_admin
```
