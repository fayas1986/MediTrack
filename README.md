<p align="center">
  <img src="docs/banner.svg" alt="MediTrack — Hospital Management System Banner" width="100%" />
</p>

<p align="center">
  <a href="https://medi-track-six-ashy.vercel.app/">
    <img src="https://img.shields.io/badge/Live%20Demo-medi--track--six--ashy.vercel.app-1565D8?style=for-the-badge&logo=vercel&logoColor=white" alt="Live Demo on Vercel" />
  </a>
  <img src="https://img.shields.io/badge/Django-5.2-0A244D?style=for-the-badge&logo=django&logoColor=white" alt="Django 5.2" />
  <img src="https://img.shields.io/badge/Python-3.13-1976D2?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.13" />
  <img src="https://img.shields.io/badge/Database-PostgreSQL%20%7C%20SQLite%20%7C%20MySQL-188250?style=for-the-badge&logo=postgresql&logoColor=white" alt="Database Support" />
  <img src="https://img.shields.io/badge/Docker-Ready-0B2C5C?style=for-the-badge&logo=docker&logoColor=white" alt="Docker Ready" />
  <img src="https://img.shields.io/badge/Tests-10%2F10%20Passing-188250?style=for-the-badge" alt="Tests Passing" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-All%20Rights%20Reserved%20(NC--ND)-C62828?style=for-the-badge" alt="All Rights Reserved License" />
  </a>
</p>

<p align="center">
  <strong>MediTrack</strong> is a full-stack Hospital Management System engineered with <strong>Django 5.2</strong>, a modern navy-and-blue clinical dashboard UI, live analytics, printable reporting, and seamless deployment across <strong>Docker</strong>, <strong>Vercel + Neon PostgreSQL</strong>, and local <strong>SQLite</strong>.
</p>

<p align="center">
  <a href="#live-demo--credentials">Live Demo</a> &nbsp;&bull;&nbsp;
  <a href="#interface-preview">UI Preview</a> &nbsp;&bull;&nbsp;
  <a href="#core-features">Features</a> &nbsp;&bull;&nbsp;
  <a href="#system-architecture">Architecture</a> &nbsp;&bull;&nbsp;
  <a href="#deployment--quick-start">Quick Start</a> &nbsp;&bull;&nbsp;
  <a href="#testing--verification">Testing</a> &nbsp;&bull;&nbsp;
  <a href="#license--usage-terms">License</a> &nbsp;&bull;&nbsp;
  <a href="LAB_SETUP_GUIDE.md">Lab Setup Guide</a> &nbsp;&bull;&nbsp;
  <a href="#license--usage-terms">License</a>
</p>

---

## Live Demo & Credentials

> [!TIP]
> **Explore the live deployment right now:** **[https://medi-track-six-ashy.vercel.app/](https://medi-track-six-ashy.vercel.app/)**
>
> Backed by **Neon PostgreSQL** and pre-loaded with **120 patients**, **45 appointments**, **35 available beds**, and **12 doctors**.

| Role | Username | Password | Access |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `admin123` | Full hospital dashboard, staff management, reports & settings |
| **Self-Registration** | Any email / name | Custom | Create a new account directly via `/register/` |

---

## Interface Preview

<p align="center">
  <img src="docs/ui-preview.jpg" alt="MediTrack UI Preview — Login, Register, Dashboard, and Reports" width="92%" />
</p>

<p align="center">
  <sub><strong>Left to Right:</strong> Split-Panel Login &amp; Register &bull; Live Clinical Dashboard (KPIs, Monthly Chart &amp; Recent Activities) &bull; Filterable Reports with Print &amp; CSV Export</sub>
</p>

---

## Core Features

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Split-Panel Authentication</h3>
      <ul>
        <li>Branded <strong>Login</strong> &amp; <strong>Register</strong> views with hospital exterior banner and animated SVG ECG wave.</li>
        <li>Sign in using either <strong>username</strong> or <strong>email address</strong>.</li>
        <li>Full validation on unique email, phone number, and password confirmation.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>Live Analytics Dashboard</h3>
      <ul>
        <li>4 interactive pastel KPI cards with animated tabular counters (<strong>Total Patients</strong>, <strong>Appointments</strong>, <strong>Available Beds</strong>, <strong>Doctors</strong>).</li>
        <li>Dynamic <strong>Patient Overview</strong> SVG bar chart (Jan–May) with hover tooltips.</li>
        <li>Real-time <strong>Recent Activities</strong> event feed with relative timestamps.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Patients &amp; Appointments</h3>
      <ul>
        <li>Auto-generated patient codes (<code>P001</code>, <code>P002</code>…), automatic age calculation from DOB, gender, department, and registration date.</li>
        <li>Keyboard shortcut search (<code>/</code>) and department/status filters.</li>
        <li>Full <strong>Appointments</strong> scheduling integrated with <strong>Prescriptions</strong> and <strong>Medical Records</strong>.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>Reports, Print &amp; CSV Export</h3>
      <ul>
        <li>Generate date-filtered reports across 5 categories: <strong>Patient</strong>, <strong>Appointment</strong>, <strong>Admission &amp; Bed</strong>, <strong>Doctor Roster</strong>, and <strong>Billing Summary</strong>.</li>
        <li>Dedicated <code>@media print</code> stylesheet for clean paper/PDF printing.</li>
        <li>One-click <strong>Export CSV</strong> download for spreadsheet analysis.</li>
      </ul>
    </td>
  </tr>
</table>

### Integrated Hospital Modules

| Module | Route | Capabilities |
| :--- | :--- | :--- |
| **Dashboard** | `/` | Live KPIs, Jan–May patient chart, recent activity stream |
| **Patients** | `/patients/` | Patient registry, auto-age, department filter & search |
| **Appointments** | `/appointments/` | Consultation booking, status filter, prescriptions & medical records |
| **Reports** | `/reports/` | Multi-category date-range reporting, print preview & CSV export |
| **Settings** | `/settings/` | Account profile, password rotation & hospital branding configuration |
| **Doctors & Nurses** | `/accounts/doctors/` · `/accounts/nurses/` | Role-based staff profiles, specializations, shifts & daily rates |
| **Beds & Rooms** | `/departments/rooms/` · `/departments/` | Department management, bed capacity tracking & room availability |
| **Admissions** | `/admissions/` | Inpatient intake, automatic room occupancy sync & discharge tracking |
| **Billing** | `/billing/list/` | Auto-calculated stay & prescription totals, discounts & payment status |
| **Inventory** | `/inventory/` | Medicines & medical supplies with stock and expiry status alerts |

---

## System Architecture

```mermaid
flowchart LR
    UI["Browser UI<br/>(Outfit / DM Sans · GPU Motion · Print CSS)"]
    WSGI["Django 5.2 WSGI<br/>(WhiteNoise + Gunicorn / Vercel Python)"]

    subgraph Apps["Modular Django Apps"]
      A1["accounts &amp; auth"]
      A2["patients &amp; departments"]
      A3["consultations &amp; admissions"]
      A4["billing &amp; inventory"]
      A5["reports &amp; analytics"]
    end

    DB[("Database Layer<br/>Neon PostgreSQL · SQLite · MySQL")]

    UI --> WSGI
    WSGI --> Apps
    Apps --> DB
```

### Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend Framework** | Python 3.13, Django 5.2 |
| **Frontend & UI/UX** | Django Templates, Custom CSS Design System (`Outfit`, `DM Sans`, `DM Mono`), Progressive Vanilla JS (`ui-motion.js`), Inline SVG Charts |
| **Static Assets & Server** | WhiteNoise (`CompressedStaticFilesStorage`), Gunicorn |
| **Database** | PostgreSQL (`psycopg` + `dj-database-url` via Neon), SQLite (default local/Docker), optional MySQL/MariaDB |
| **Deployment** | Docker & Docker Compose, Vercel Serverless Python |

<details>
<summary><strong>View Project Directory Structure</strong></summary>

```text
MediTrack/
├── accounts/           # Auth, Register, Settings, Doctor & Nurse management
├── admissions/         # Inpatient admissions & room occupancy synchronization
├── billing/            # Invoice calculation (room/doctor/prescription charges)
├── consultations/      # Appointments, prescriptions & medical records
├── departments/        # Hospital departments, rooms & bed capacity
├── inventory/          # Medicines & supplies stock/expiry tracking
├── patients/           # Patient registry, auto-age & P-code generation
├── reports/            # Dashboard KPIs, ActivityLog, HospitalSettings, Reports & Demo Seeder
├── hospital_project/   # Django settings (SQLite/Postgres/MySQL), URLs & Vercel/Gunicorn WSGI
├── static/             # CSS design system, GPU motion JS & hospital imagery
├── templates/          # Navy/blue sidebar shell, split-panel auth & module templates
├── docker/             # Container startup entrypoint (migrate + seed + Gunicorn)
├── docs/               # README hero banner & UI preview assets
├── Dockerfile          # Multi-arch slim Python container with healthcheck
├── docker-compose.yml  # One-command stack with persistent SQLite volume
├── vercel.json         # Vercel Python serverless routing config
└── LAB_SETUP_GUIDE.md  # Step-by-step computer lab & presentation runbook
```

</details>

---

## Deployment & Quick Start

<details open>
<summary><strong>Option 1: Run on Any System with Docker (Recommended)</strong></summary>

Works identically on **Windows, macOS (Intel & Apple Silicon), and Linux** with zero local Python installation. Migrations, demo data seeding, and static assets run automatically on startup.

```bash
# Build and start with Docker Compose
docker compose up --build -d
```

Open **http://localhost:8000/** and sign in with `admin` / `admin123`.

```bash
# Stop container
docker compose down
```

**Transfer to an offline machine via USB:**
```bash
# Export portable image archive
docker save -o meditrack-hospital.tar meditrack-hospital:latest

# Load & run on any target machine with Docker
docker load -i meditrack-hospital.tar
docker run -d --name meditrack-hospital -p 8000:8000 -v meditrack_data:/app/data meditrack-hospital:latest
```

</details>

<details>
<summary><strong>Option 2: Deploy Live to Vercel + Neon PostgreSQL</strong></summary>

1. Import this repository into [vercel.com/new](https://vercel.com/new).
2. Create a free PostgreSQL database on [Neon](https://neon.tech) or [Supabase](https://supabase.com).
3. Configure these Environment Variables in **Vercel → Project Settings → Environment Variables**:
   - `DATABASE_URL` — PostgreSQL connection string (`sslmode=require`)
   - `DJANGO_SECRET_KEY` — Long random secret key
   - `DJANGO_DEBUG` — `False`
   - `DJANGO_TIME_ZONE` — `Asia/Kolkata`
   - `AUTO_MIGRATE` — `true` *(on first deploy if DB is empty; `false` afterward for faster cold starts)*
   - `SEED_DEMO_DATA` — `true`
4. Click **Deploy**.

</details>

<details>
<summary><strong>Option 3: Run Locally Without Docker (Python 3.10+)</strong></summary>

**Windows (Command Prompt / PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_data
.\.venv\Scripts\python.exe manage.py runserver
```

**macOS / Linux:**
```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python manage.py migrate
./.venv/bin/python manage.py seed_demo_data
./.venv/bin/python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser. For a complete computer-lab walkthrough, see **[LAB_SETUP_GUIDE.md](LAB_SETUP_GUIDE.md)**.

</details>

<details>
<summary><strong>Option 4: Optional MySQL / MariaDB Configuration</strong></summary>

SQLite (`db.sqlite3`) is enabled by default when `DATABASE_URL` is not set. To switch to MySQL/MariaDB, see `.env.example` or export:

```powershell
$env:USE_MYSQL = "true"
$env:DB_NAME = "hospitalmanagement_db"
$env:DB_USER = "root"
$env:DB_PASSWORD = "your_password"
$env:DB_HOST = "localhost"
$env:DB_PORT = "3306"
```

</details>

---

## Testing & Verification

Run Django's system check and automated test suite (covering authentication, registration, dashboard KPIs, patient/appointment CRUD, activity logging, multi-type report filtering, CSV export, settings, and all clinical module routes):

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test -v 2
```

---

## License & Usage Terms

> [!IMPORTANT]
> **All Rights Reserved — Non-Commercial & No Modifications Allowed**
>
> Copyright &copy; 2026 **Fayaz Ahamed (`@fayas1986`)**.
> - **No Commercial Use:** Using, hosting, selling, or deploying this software for any commercial purpose is strictly prohibited.
> - **No Unauthorized Changes:** Modifying, adapting, creating derivative works, or redistributing this codebase without the author's prior express written consent is strictly prohibited.
>
> See the full **[LICENSE](LICENSE)** file for complete terms.

---

## License & Usage Terms

> [!CAUTION]
> **Copyright &copy; 2026 Fayaz Ahamed. All Rights Reserved.**
>
> This repository is **not open-source**. **Commercial use is strictly prohibited**, and **no modifications, derivative works, or redistributions are permitted without the author's prior written consent.**

| Action | Status |
| :--- | :--- |
| Personal viewing & non-commercial evaluation | Permitted |
| Commercial use or paid hosting | **Prohibited** |
| Modifying, adapting, or creating derivative works without written consent | **Prohibited** |
| Redistributing or republishing without written consent | **Prohibited** |

See the full terms in **[LICENSE](LICENSE)**.

---

<p align="center">
  <strong>MediTrack &mdash; Better Care. Healthier Tomorrow.</strong>
</p>
