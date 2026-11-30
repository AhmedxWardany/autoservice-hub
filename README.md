# AutoService Hub — Auto Service Center Management System

A full-stack relational database web application for managing multi-branch automotive service centers. Built with **Python (Flask)** using the **App Factory** pattern and raw **PostgreSQL** SQL queries via `psycopg2` (no ORM), styled with a modern **Dark Glassmorphism** interface.

> **Live Demo:** [https://YOUR-VERCEL-URL.vercel.app](https://YOUR-VERCEL-URL.vercel.app)

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python 3, Flask 3.1 (App Factory + 11 Blueprints) |
| **Database** | PostgreSQL (Raw SQL via `psycopg2-binary`, `RealDictCursor`) |
| **Frontend** | HTML5, Jinja2 Templates, Custom Dark Glassmorphism CSS |
| **Config & Env** | `python-dotenv` (Local `.env` + Production `DATABASE_URL` with SSL) |
| **Cloud Hosting** | Vercel (Serverless Python) + Neon.tech Cloud PostgreSQL |

---

## Database Schema (11 Relational Tables)

The PostgreSQL database (`sql/01_schema.sql`) is normalized to manage branches, staff hierarchy, vehicles, walk-in and scheduled orders, inventory alerts, and split payments:

| # | Table | Description & Key Constraints |
| :--- | :--- | :--- |
| 1 | `branch` | Service center branches (`branch_id`, city, phone, non-negative `budget`). |
| 2 | `mechanic` | Technicians and engineers with a **Self-Referencing FK** (`supervisor_id`) and nullable `salary` for trainees. |
| 3 | `service_type` | Unified catalog of maintenance services (`price`, `est_hours`). |
| 4 | `customer` | Customer profiles with `UNIQUE` phone numbers and optional favorite branch. |
| 5 | `vehicle` | Customer vehicles with `UNIQUE` plate numbers, `model_year >= 1980`, and mileage tracking. |
| 6 | `appointment` | Scheduled bookings constrained to `Morning`/`Evening` shifts and status lifecycle. |
| 7 | `service_order` | Core work orders supporting both booked appointments and **Walk-in** visits (`app_id` nullable). |
| 8 | `works_on` | Many-to-Many join table (**Composite PK**: `mech_id`, `order_id`) tracking `hours_worked`. |
| 9 | `spare_part` | Parts inventory tracking `stock_qty` against `reorder_level` for low-stock alerts. |
| 10 | `order_part` | Parts consumed per order (**Composite PK**: `order_id`, `part_id`) preserving historical `unit_price`. |
| 11 | `payment` | Financial records supporting `Cash`/`Card`/`Instapay`, split payments, pending balances, and refunds. |

---

## Key SQL & Database Concepts Applied

- **No ORM / Pure SQL Layer:** Dedicated `queries/` modules executing explicit PostgreSQL queries through `db.py` (`fetch_all`, `fetch_one`, `execute_query`).
- **SQL Injection Protection:** 100% parameterized queries using `%s` placeholders.
- **Transaction Management:** Explicit `commit()` on success and `rollback()` on `psycopg2.Error` for safe DML operations.
- **Data Integrity:** Primary Keys, Composite Keys, Foreign Keys, Self-Referencing Keys, `UNIQUE`, `NOT NULL`, and `CHECK` constraints.
- **Edge-Case Modeling (`sql/02_seed_data.sql`):** Realistic test scenarios including empty branches (`BR05`), unpaid invoices, split payments, refunded orders, trainees with `NULL` salaries, out-of-stock/low-stock spare parts, and walk-in service orders.
- **Global Alerting:** Flask context processor (`inject_global_alerts`) querying low-stock inventory across all pages for the top header notification bell.

---

## Application Architecture

The app follows Flask's **Application Factory** pattern (`create_app()`) with clear separation between routing (`routes/`) and SQL logic (`queries/`):

```text
autoservice-hub/
├── app.py                  # App Factory (create_app) & Blueprint registration
├── db.py                   # PostgreSQL connection (Local & Cloud SSL) + CRUD helpers
├── requirements.txt        # Production & local Python dependencies
├── vercel.json             # Vercel serverless Python deployment config
├── sql/
│   ├── 01_schema.sql       # 11-table PostgreSQL DDL schema
│   ├── 02_seed_data.sql    # Realistic multi-branch sample dataset
│   └── 03_queries/         # Reference SQL queries across 11 functional modules
├── routes/                 # 11 Modular Flask Blueprints
│   ├── dashboard.py
│   ├── branches.py
│   ├── customers.py
│   ├── vehicles.py
│   ├── mechanics.py
│   ├── services.py
│   ├── appointments.py
│   ├── service_orders.py
│   ├── payments.py
│   ├── inventory.py
│   └── reports.py
├── queries/                # Raw parameterized SQL queries per module
├── templates/              # Jinja2 templates (Dark Glassmorphism UI)
└── static/                 # Stylesheets and frontend assets
```

---

## Local Setup & Installation

### 1. Clone the Repository
```bash
git clone [https://github.com/AhmedxWardany/autoservice-hub.git](https://github.com/AhmedxWardany/autoservice-hub.git)
cd autoservice-hub
```

### 2. Create & Activate a Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
*(Note: On Windows, you can skip `gunicorn` locally if needed, or run `pip install Flask psycopg2-binary python-dotenv`.)*

### 4. Set Up the PostgreSQL Database
Create a PostgreSQL database (e.g., `autoservice_hub`), then run the SQL scripts in order:
```bash
psql -U postgres -d autoservice_hub -f sql/01_schema.sql
psql -U postgres -d autoservice_hub -f sql/02_seed_data.sql
```

### 5. Configure Environment Variables
Create a `.env` file in the project root:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=autoservice_hub
DB_USER=postgres
DB_PASSWORD=your_postgres_password
SECRET_KEY=your_local_secret_key
```

### 6. Run the Application
```bash
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

---

## Screenshots

> *Screenshots will be added soon.*

| Dashboard & Global KPIs | Service Orders & Workflow |
| :---: | :---: |
| `![Dashboard](docs/screenshots/dashboard.png)` | `![Service Orders](docs/screenshots/orders.png)` |

| Inventory & Low-Stock Alerts | Analytics & SQL Reports |
| :---: | :---: |
| `![Inventory](docs/screenshots/inventory.png)` | `![Reports](docs/screenshots/reports.png)` |