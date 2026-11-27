# Hospital Management System (MediTrack)

A final-year student Hospital Management System built with **Django 5.2**, **SQLite** (with optional MySQL/MariaDB support), and **Docker**, adapted from `cyril333/HospitalManagement` and aligned to a modern navy-and-blue clinical dashboard UI.

---

## Key Features

- **Split-Panel Authentication (`Login` & `Register`)**
  - Hospital-branded Login and Register screens with full name, email, phone number, and password validation.
  - Supports signing in with either **username** or **email address**.
- **Interactive Dashboard**
  - Live database KPI cards for **Total Patients**, **Appointments**, **Available Beds**, and **Doctors**.
  - **Patient Overview** monthly SVG bar chart (Jan–May) generated dynamically from patient registration records.
  - **Recent Activities** feed automatically tracking registrations, appointments, admissions, billing, and generated reports.
- **Patients & Appointments**
  - Patient registration with automatic age calculation, patient codes (`P001`, `P002`, ...), gender, department assignment, registration date, and search/filter.
  - Appointment scheduling (`Pending`, `Completed`, `Cancelled`), prescriptions, prescription items, and medical records.
- **Reports & Print Preview**
  - Generate filtered reports across **Patient**, **Appointment**, **Admission & Bed**, **Doctor Roster**, and **Billing Summary** datasets by date range.
  - Built-in **Print** layout and **Export CSV** download.
- **Settings & Hospital Modules**
  - Account profile, password management, and customizable hospital branding.
  - Full CRUD modules for **Doctors**, **Nurses**, **Departments**, **Beds & Rooms**, **Admissions**, **Billing**, and **Inventory** (Medicines & Supplies).

---

## Demo Login Credentials
- **Username:** `admin`
- **Password:** `admin123`

---

## Option 1: Install & Run on Any System with Docker (Recommended)

Works identically on **Windows, macOS (Intel & Apple Silicon), and Linux** with zero local Python setup. Database migrations, demo data seeding, and static assets are configured automatically on startup.

### Quick Start with Docker Compose

```bash
docker compose up --build -d
```

Open **http://localhost:8000/** in your browser.

To stop:
```bash
docker compose down
```

### Build & Run with Plain Docker CLI

```bash
# Build portable image
docker build -t meditrack-hospital:latest .

# Run with persistent database volume
docker run -d --name meditrack-hospital -p 8000:8000 -v meditrack_data:/app/data meditrack-hospital:latest
```

### Transfer Image to Another Machine (Offline / College Lab PC)

```bash
# 1. Export image to a portable archive on your machine
docker save -o meditrack-hospital.tar meditrack-hospital:latest

# 2. Copy meditrack-hospital.tar via USB/drive to any PC with Docker, then load & run:
docker load -i meditrack-hospital.tar
docker run -d --name meditrack-hospital -p 8000:8000 -v meditrack_data:/app/data meditrack-hospital:latest
```

### Multi-Architecture Build (Optional, for Publishing to Docker Hub)

```bash
docker buildx build --platform linux/amd64,linux/arm64 -t <your-dockerhub-user>/meditrack-hospital:latest --push .
```

---

## Option 2: Deploy Live to Vercel (Free Cloud URL)

The project includes `vercel.json`, `hospital_project/wsgi.py` (`app = application`), WhiteNoise static serving, and PostgreSQL support via `DATABASE_URL`.

1. Push this `MediTrack` repository to your GitHub account.
2. Go to [vercel.com](https://vercel.com), click **Add New → Project**, and import your GitHub repo.
3. *(Recommended for permanent data)* Create a free PostgreSQL database on [Neon](https://neon.tech) or [Supabase](https://supabase.com), then add these Environment Variables in **Vercel → Project Settings → Environment Variables**:
   - `DATABASE_URL` = your PostgreSQL connection string (e.g., `postgresql://user:pass@host/dbname?sslmode=require`)
   - `DJANGO_SECRET_KEY` = any random secret string
   - `SEED_DEMO_DATA` = `true`
   - `AUTO_MIGRATE` = `true`
4. Click **Deploy**. Migrations and demo data (`admin` / `admin123`) initialize automatically on first boot!
   *(Note: If you deploy without `DATABASE_URL`, the app still runs as a demo using ephemeral `/tmp/db.sqlite3`, which resets between serverless restarts.)*

---

## Option 3: Run Locally Without Docker (Windows PowerShell)

```powershell
# 1. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply database migrations
python manage.py migrate

# 4. Seed demo dataset (120 patients, 45 appointments, 35 available beds, 12 doctors)
python manage.py seed_demo_data

# 5. Run development server
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

---

## Optional MySQL Configuration

SQLite (`db.sqlite3`) is enabled by default. To switch to MySQL/MariaDB, see `.env.example` or set:

```powershell
$env:USE_MYSQL = "true"
$env:DB_NAME = "hospitalmanagement_db"
$env:DB_USER = "root"
$env:DB_PASSWORD = "your_password"
$env:DB_HOST = "localhost"
$env:DB_PORT = "3306"
```

---

## Running Tests

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
```
