# Community Food Sharing System

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web_App-000000?logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-14_Tables-4479A1?logo=mysql&logoColor=white)
![Security](https://img.shields.io/badge/Auth-bcrypt-059669)

Full-stack web and relational database platform connecting surplus food donors (communities) with receiver institutions (NGOs, shelters, orphanages). Built for **UE22CS351A (DBMS)** at **PES University**.

## Key Features

- **Normalized 14-Table MySQL Schema** — `User`, `UserAuth`, `UserPhone`, `Community`, `BelongsTo`, `Location`, `Event`, `FoodItem`, `EventFoodItemAssociation`, `Donation`, `Donates`, `Request`, `Feedback`, and `FeedbackLog` with foreign keys, cascading rules, and `CHECK` constraints.
- **Database Integrity Logic** — **3 triggers** (`prevent_expired_food`, `log_deleted_feedback`, `trg_reduce_food_after_donation`), **2 stored procedures** (`update_donation_status`, `register_user` with duplicate phone protection), and **1 stored function** (`get_user_full_name`).
- **Role-Based Dashboards** — Tailored interfaces for **Donor**, **Receiver**, and **Admin** roles.
- **Secure Authentication** — Phone + password login backed by `bcrypt` password hashing and environment-configured secrets.

## Project Structure

```text
community-food-sharing-system/
├── app.py                                 # Flask routes, auth, and role-based dashboards
├── db/mysql1.py                           # Environment-configured MySQL connector
├── sql/
│   ├── 01_schema.sql                      # 14-table DDL + foreign keys & CHECK constraints
│   ├── 02_seed_data.sql                   # Sample records
│   └── 03_triggers_procedures_functions.sql  # 3 triggers, 2 procedures, 1 function & queries
├── templates/                             # Jinja2 role dashboards & CRUD views
├── static/                                # CSS, JS, and assets
├── .env.example                           # Required environment variables
└── requirements.txt
```

## Quick Start

1. **Create and load the MySQL database**

   ```bash
   mysql -u root -p -e "CREATE DATABASE CommunityFoodSharing;"
   mysql -u root -p CommunityFoodSharing < sql/01_schema.sql
   mysql -u root -p CommunityFoodSharing < sql/02_seed_data.sql
   mysql -u root -p CommunityFoodSharing < sql/03_triggers_procedures_functions.sql
   ```

2. **Configure environment variables**

   ```bash
   cp .env.example .env
   # Update DB_USER, DB_PASS, DB_NAME, and SECRET_KEY in .env
   ```

3. **Install dependencies and run**

   ```bash
   pip install -r requirements.txt
   python app.py
   ```

## Team (PES University)

- **Sanjana N** (`PES2UG23AM031`)
- **Divya G** (`PES2UG23AM033`)
