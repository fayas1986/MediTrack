# Lab Setup & Viva Run Guide — Hospital Management System (MediTrack)

This guide explains step by step how to install, launch, and demonstrate the **Hospital Management System (MediTrack)** on any college computer lab system.

> **Important:** **VS Code is NOT required** to run this application, and **MySQL is NOT required** (it uses a built-in SQLite database automatically). You only need a web browser (Chrome/Edge/Firefox), Command Prompt or PowerShell, and either **Docker** or **Python**.

---

## 1. System Requirements

| Requirement | Option A: With Docker (Recommended) | Option B: With Python Only |
| :--- | :--- | :--- |
| **Operating System** | Windows, macOS, or Linux | Windows, macOS, or Linux |
| **Software Needed** | Docker Desktop (or Docker Engine) | Python 3.10 or higher |
| **Code Editor (VS Code)** | Not required | Not required |
| **Database Server (MySQL/XAMPP)** | Not required (SQLite built-in) | Not required (SQLite built-in) |
| **Internet in Lab** | Not required if using `.tar` image | Needed once for `pip install` |
| **Browser** | Chrome / Edge / Firefox | Chrome / Edge / Firefox |

---

## 2. Preparation Before Going to the Lab (On Your Personal Laptop)

1. Copy the **`MediTrack`** project folder to your USB pen drive or Google Drive.
   - You do **not** need to copy `.venv` or `db.sqlite3` (they are recreated cleanly in the lab, which keeps the folder under 1 MB).
2. *(Optional — Recommended if lab internet is slow or restricted)* Export the ready-made Docker image on your laptop:
   ```powershell
   docker save -o meditrack-hospital.tar meditrack-hospital:latest
   ```
   Copy `meditrack-hospital.tar` onto your USB drive alongside the `MediTrack` folder.

---

## 3. Running in the Lab — Option A: Lab PC Has Docker (Fastest)

1. Launch **Docker Desktop** on the lab PC and wait until its status shows **Running**.
2. Copy your files to the Desktop (e.g., `Desktop\MediTrack`).
3. Open **Command Prompt (`cmd`)** or **PowerShell** inside that folder:
   - Open the folder in File Explorer, click the top address bar, type `cmd`, and press **Enter**.
4. Run **one** of the two methods below:

### A1. Offline Mode (Using `meditrack-hospital.tar` — No Internet Needed)
```powershell
docker load -i meditrack-hospital.tar
docker run -d --name meditrack-hospital -p 8000:8000 -v meditrack_data:/app/data meditrack-hospital:latest
```

### A2. Online Mode (Using the `MediTrack` Project Folder)
```powershell
docker compose up --build -d
```

5. Wait **10–15 seconds** for the container to apply database migrations and load the demo dataset automatically.
6. Open your browser and go to:
   **http://localhost:8000/**

### Stopping the Docker Container After Your Viva
```powershell
docker stop meditrack-hospital
```
*(Or `docker compose down` if started with Docker Compose.)*

---

## 4. Running in the Lab — Option B: Lab PC Has Python Only (No Docker)

### Windows Lab PC (Command Prompt or PowerShell)

1. Copy the **`MediTrack`** folder to the Desktop (`Desktop\MediTrack`).
2. Open **Command Prompt (`cmd`)** inside the `MediTrack` folder (click the File Explorer address bar, type `cmd`, press **Enter**).
3. Run these 5 commands in order:

```powershell
# Step 1: Create a clean virtual environment
python -m venv .venv

# Step 2: Install Django, WhiteNoise, and Gunicorn
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Step 3: Create the SQLite database tables
.\.venv\Scripts\python.exe manage.py migrate

# Step 4: Load realistic demo data (120 patients, 45 appointments, 35 beds, 12 doctors)
.\.venv\Scripts\python.exe manage.py seed_demo_data

# Step 5: Start the application server
.\.venv\Scripts\python.exe manage.py runserver
```

> **Tip:** Using `.\.venv\Scripts\python.exe` directly avoids Windows PowerShell `Activate.ps1` script-execution blocks that are common on college lab PCs.

4. Leave the terminal window open and open your browser to:
   **http://127.0.0.1:8000/**
5. When your presentation is finished, click the terminal window and press **`Ctrl + C`** to stop the server.

### Linux / macOS Lab PC (Terminal)
```bash
cd MediTrack
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python manage.py migrate
./.venv/bin/python manage.py seed_demo_data
./.venv/bin/python manage.py runserver
```
Open **http://127.0.0.1:8000/** in your browser.

---

## 5. Login Credentials & Key Pages

- **Application URL:** `http://127.0.0.1:8000/` (or `http://localhost:8000/`)
- **Admin Username:** `admin`
- **Admin Password:** `admin123`
- **Self-Registration:** Anyone can also create a new account from `/register/` and sign in with their username or email address.

| Screen / Module | URL Path |
| :--- | :--- |
| Login | `/login/` |
| Register | `/register/` |
| Dashboard | `/` |
| Patients | `/patients/` |
| Appointments (Consultations) | `/appointments/` |
| Reports & Print Preview | `/reports/` |
| Settings (Profile & Hospital Config) | `/settings/` |
| Doctors & Nurses | `/accounts/doctors/` and `/accounts/nurses/` |
| Beds & Rooms / Departments | `/departments/rooms/` and `/departments/` |
| Admissions | `/admissions/` |
| Billing | `/billing/list/` |
| Inventory (Medicines & Supplies) | `/inventory/` |

---

## 6. Suggested Viva Demo Flow (3 Minutes)

1. **Authentication (`/login/` & `/register/`):**
   - Show the split-screen Login page and switch to Register to show account creation with validation.
   - Log in using `admin` / `admin123`.
2. **Dashboard (`/`):**
   - Highlight the 4 live database KPI cards (**120 Total Patients**, **45 Appointments**, **35 Available Beds**, **12 Doctors**).
   - Hover over the **Patient Overview** bar chart (Jan–May) to show interactive tooltips.
   - Point out the **Recent Activities** live event log.
3. **Patient Management (`/patients/`):**
   - Search patients using the search bar (or press `/` on the keyboard) and filter by Department.
   - Click **+ Register Patient**, add a new patient (notice automatic age calculation from Date of Birth and generated `Pxxx` ID), and return to Dashboard to show the live count and activity feed updated automatically.
4. **Appointments (`/appointments/`):**
   - Filter appointments by status (`Pending`, `Completed`, `Cancelled`) or book a new appointment.
   - Mention integrated **Prescriptions** and **Medical Records**.
5. **Reports (`/reports/`):**
   - Choose a Report Type (`Patient Report`, `Appointment Report`, `Admission & Bed Report`, `Doctor Roster Report`, or `Billing Summary Report`), pick a date range, and click **Generate**.
   - Click **Print** to demonstrate the clean print layout, and **Export CSV** to download a spreadsheet file.
6. **Settings & Additional Modules (`/settings/`):**
   - Show account profile/password update, hospital branding settings, and the additional hospital modules (**Doctors**, **Nurses**, **Beds & Rooms**, **Departments**, **Admissions**, **Billing**, **Inventory**).

---

## 7. Quick Troubleshooting in the Lab

| Issue | Solution |
| :--- | :--- |
| `'python' is not recognized` | Replace `python` with `py` (e.g., `py -m venv .venv`). |
| `Error: That port is already in use` | Run on port `8001` instead: `.\.venv\Scripts\python.exe manage.py runserver 8001` (or Docker `-p 8001:8000`) and open `http://127.0.0.1:8001/`. |
| PowerShell blocks `Activate.ps1` | Skip activation and run commands directly with `.\.venv\Scripts\python.exe` as shown in Section 4. |
| Docker says "container name already in use" | Remove the previous container first: `docker rm -f meditrack-hospital`, then run again. |
| Styles or icons look cached/old | Press **`Ctrl + Shift + R`** in the browser to hard-refresh. |
| Need to reset demo data | Delete `db.sqlite3` (local) or run `docker compose down -v && docker compose up -d` (Docker), then run `migrate` and `seed_demo_data`. |
