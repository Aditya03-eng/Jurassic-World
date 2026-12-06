# Jurassic World – Dinosaur Park Management System

A full-stack **Database Management System (DBMS)** web application built with **Python (Flask)**, **MySQL (`jurassic_world_db`)**, and a dark control-room web interface. Designed to demonstrate relational database design, foreign key integrity, `CHECK` constraints, normalization up to **3NF**, parameterized SQL queries, transactions, and analytical reporting.

---

## 1. Project Introduction & Objectives

Managing a large-scale wildlife/dinosaur reserve involves tightly coupled biological, operational, security, and visitor data. This project implements a centralized relational DBMS and web control panel that connects directly to the existing `jurassic_world_db` MySQL database (`Dump20261206.sql`) without modifying or recreating the underlying schema.

**Key Objectives:**
- Model and manage 12 interrelated park entities with strict referential integrity (`PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, and `CHECK` constraints).
- Provide full CRUD (Create, Read, Update, Delete), search, and multi-criteria filtering for all 12 tables.
- Demonstrate real SQL operations (`JOIN`, `LEFT JOIN`, self-referencing joins, `GROUP BY`, `HAVING`, aggregate functions, and subqueries) through live dashboards and reports.
- Prevent SQL injection via parameterized queries and maintain data atomicity using explicit transaction commits and rollbacks.

---

## 2. Technology Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3, Flask 3.x |
| **Database** | MySQL 8.0 (`jurassic_world_db`) |
| **DB Driver** | `mysql-connector-python` |
| **Configuration** | `python-dotenv` (`.env`) |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript, Chart.js |

---

## 3. Database Overview (All 12 Tables)

| # | Table | Primary Key | Purpose & Key Constraints |
|---|---|---|---|
| 1 | `species` | `species_id` | Genetic catalog (`scientific_name` UNIQUE, `diet` CHECK, `average_lifespan > 0`) |
| 2 | `habitats` | `habitat_id` | Containment zones (`capacity > 0`, `security_level` & `status` CHECKs) |
| 3 | `dinosaurs` | `dinosaur_id` | Individual specimens (FKs to `species` & `habitats`; `sex`, `health_status`, `status` CHECKs) |
| 4 | `staff` | `staff_id` | Personnel & roles (`email` UNIQUE, FK to `habitats`, `employment_status` CHECK) |
| 5 | `feeding_schedules` | `feeding_id` | Nutrition schedule (FK to `dinosaurs`, `quantity_kg > 0`) |
| 6 | `veterinary_records` | `record_id` | Medical exams & treatments (FKs to `dinosaurs` & `staff`) |
| 7 | `visitors` | `visitor_id` | Guest profiles (`email` UNIQUE) |
| 8 | `bookings` | `booking_id` | Ticket reservations (FK to `visitors`, `number_of_tickets > 0`, `total_amount >= 0`, `booking_status` CHECK) |
| 9 | `attractions` | `attraction_id` | Park exhibits (`capacity > 0`, `status` CHECK) |
| 10 | `visitor_activities` | `activity_id` | Scheduled attraction slots (FKs to `bookings` & `attractions`, `participants_count > 0`, `activity_status` CHECK) |
| 11 | `breeding_records` | `breeding_id` | Lineage tracking (3 FKs to `dinosaurs`, `parent1 <> parent2` CHECK, UNIQUE `offspring_dinosaur_id`) |
| 12 | `incidents` | `incident_id` | Security logs (FKs to `habitats`, `dinosaurs`, `staff`; `severity` & `resolution_status` CHECKs) |

---

## 4. Database Relationships

- **1-to-Many (1:N):**
  - `species` -> `dinosaurs` (`ON DELETE RESTRICT ON UPDATE CASCADE`)
  - `habitats` -> `dinosaurs` (`ON DELETE SET NULL ON UPDATE CASCADE`)
  - `habitats` -> `staff` (`ON DELETE SET NULL ON UPDATE CASCADE`)
  - `dinosaurs` -> `feeding_schedules` (`ON DELETE RESTRICT ON UPDATE CASCADE`)
  - `dinosaurs` -> `veterinary_records` & `staff` -> `veterinary_records`
  - `visitors` -> `bookings` (`ON DELETE RESTRICT ON UPDATE CASCADE`)
  - `bookings` -> `visitor_activities` & `attractions` -> `visitor_activities`
  - `habitats`, `dinosaurs`, `staff` -> `incidents`
- **Multi-Reference / Self-Referencing:**
  - `breeding_records` references `dinosaurs` three times (`parent1_dinosaur_id`, `parent2_dinosaur_id`, `offspring_dinosaur_id`), enforcing `parent1_dinosaur_id <> parent2_dinosaur_id` and `UNIQUE(offspring_dinosaur_id)`.

### ER Diagram Instructions (MySQL Workbench)
1. Open **MySQL Workbench** and connect to your local MySQL 8.0 instance.
2. From the top menu, click **Database -> Reverse Engineer...** (Ctrl+R).
3. Select your connection and choose the `jurassic_world_db` schema.
4. Complete the wizard to auto-generate the Enhanced Entity-Relationship (EER) diagram showing all 12 tables and foreign-key crow's-foot relationships.

---

## 5. Normalization Explanation (Up to 3NF)

1. **First Normal Form (1NF):**
   - Every table has an atomic primary key (`*_id`), no repeating groups, and each column holds a single indivisible value (e.g., separate `feeding_schedules` rows rather than comma-separated feeding times inside `dinosaurs`).
2. **Second Normal Form (2NF):**
   - Every table uses a single-column surrogate primary key (`AUTO_INCREMENT`), so there are no composite primary keys and therefore no partial functional dependencies.
3. **Third Normal Form (3NF):**
   - Non-key attributes depend *only* on the primary key of their own table, eliminating transitive dependencies:
     - Species traits (`scientific_name`, `diet`, `average_lifespan`) live in `species` rather than repeating per dinosaur in `dinosaurs`.
     - Habitat attributes (`habitat_type`, `capacity`, `security_level`, `location`) live in `habitats` rather than inside `dinosaurs` or `staff`.
     - Visitor contact details (`full_name`, `email`, `phone`) live in `visitors`, separate from `bookings`.
     - Attraction metadata (`location`, `capacity`) lives in `attractions`, separate from `visitor_activities`.

---

## 6. Project Folder Structure

```text
Jurassic_World/
├── app.py                     # Flask application factory, error handlers & entry point
├── config.py                  # Environment configuration & CHECK constraint choices
├── database.py                # MySQL connection, parameterized helpers & transaction handling
├── requirements.txt           # Python dependencies
├── sql_queries.sql            # 22 categorized SQL queries for DBMS demonstration
├── .env.example               # Environment variable template
├── .gitignore
├── README.md                  # Documentation & college project report outline
├── routes/                    # Modular Flask blueprints
│   ├── __init__.py
│   ├── helpers.py             # Input validation & safe write execution
│   ├── dashboard.py           # Live telemetry dashboard & /health check
│   ├── dinosaurs.py
│   ├── species.py
│   ├── habitats.py
│   ├── staff.py
│   ├── feeding.py
│   ├── veterinary.py
│   ├── visitors.py
│   ├── bookings.py
│   ├── attractions.py
│   ├── activities.py
│   ├── breeding.py
│   ├── incidents.py
│   └── reports.py             # Analytical SQL reports
├── templates/                 # Jinja2 control-room UI templates
│   ├── base.html
│   ├── error.html
│   ├── index.html
│   ├── dinosaurs.html
│   ├── species.html
│   ├── habitats.html
│   ├── staff.html
│   ├── feeding.html
│   ├── veterinary.html
│   ├── visitors.html
│   ├── bookings.html
│   ├── attractions.html
│   ├── activities.html
│   ├── breeding.html
│   ├── incidents.html
│   └── reports.html
└── static/
    ├── css/style.css
    ├── js/script.js
    └── images/
        ├── park_banner.jpg
        └── park_emblem.jpg
```

---

## 7. Installation & MySQL Configuration

1. **Ensure `jurassic_world_db` is loaded in MySQL** (do not recreate if it already exists).
2. **Create and activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```
4. **Configure environment credentials:**
   Copy `.env.example` to `.env` and update your local MySQL username and password:
   ```powershell
   Copy-Item .env.example .env
   ```
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=jurassic_world_db
   ```
5. **Run the application:**
   ```powershell
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

---

## 8. Main Features & SQL Examples

- **Live Control Dashboard:** Real-time counts (dinosaurs, species, habitats, visitors, bookings, open incidents, revenue), Chart.js health distribution, habitat occupancy progress bars, recent incidents, veterinary exams, and feeding schedules.
- **Full CRUD + Search & Filtering:** Dedicated pages for all 12 database tables with FK-populated dropdowns, `CHECK` constraint validation, delete confirmation modals, and friendly MySQL constraint error reporting.
- **DBMS Reports Center (`/reports`) & `sql_queries.sql`:**
  ```sql
  -- Habitat occupancy using LEFT JOIN and conditional COUNT
  SELECT h.habitat_name, h.capacity,
         COUNT(CASE WHEN d.status = 'Alive' THEN 1 END) AS alive_dinosaurs
  FROM habitats h
  LEFT JOIN dinosaurs d ON h.habitat_id = d.habitat_id
  GROUP BY h.habitat_id, h.habitat_name, h.capacity;

  -- Above-average feeding portions using a scalar subquery
  SELECT d.dinosaur_name, f.food_type, f.quantity_kg
  FROM feeding_schedules f
  JOIN dinosaurs d ON f.dinosaur_id = d.dinosaur_id
  WHERE f.quantity_kg > (SELECT AVG(quantity_kg) FROM feeding_schedules);
  ```

---

## 9. College Project Report Outline

1. **Introduction** — Background of wildlife/theme-park management systems and motivation for a relational DBMS for Jurassic World.
2. **Problem Statement** — Challenges in tracking dinosaur health, enclosure capacities, feeding schedules, security incidents, and visitor bookings using disconnected spreadsheets or manual logs.
3. **Objectives** — Centralized 3NF relational schema, referential integrity enforcement, parameterized web interface, and analytical SQL reporting.
4. **System Requirements** — Hardware requirements, software stack (Windows, MySQL 8.0, MySQL Workbench, Python 3, Flask, modern browser).
5. **Database Design** — Entity identification, attributes, domain constraints (`CHECK`), uniqueness rules, and `ON DELETE` / `ON UPDATE` policies.
6. **ER Diagram** — Reverse-engineered MySQL Workbench EER diagram illustrating all 12 entities and their cardinalities (1:N and self-referencing relationships).
7. **Relational Schema** — Complete table definitions with primary keys, foreign keys, data types, and sample data counts.
8. **Normalization** — Step-by-step justification of 1NF, 2NF, and 3NF across `species`, `habitats`, `dinosaurs`, `visitors`, `bookings`, and `attractions`.
9. **SQL Implementation** — Categorized queries from `sql_queries.sql` (DDL/constraints verification, `JOIN`, `LEFT JOIN`, `GROUP BY`, `HAVING`, subqueries, and `START TRANSACTION` / `ROLLBACK`).
10. **Application Screenshots** — Captures of the running Flask Control Center Dashboard, CRUD modules, modal forms, constraint error handling, and Reports page.
11. **Testing** — Functional test cases covering DB connectivity, CRUD operations, search/filtering, FK delete protection, CHECK constraint validation, and SQL report accuracy.
12. **Conclusion** — Summary of how the relational DBMS and Flask web interface meet all operational and academic requirements.
13. **Future Scope** — Role-based staff authentication, automated sensor/IoT telemetry ingestion, veterinary checkup reminders, and dynamic ticket pricing.
