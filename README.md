# 🌍 Community Food Sharing System

## 📘 Project Overview
The **Community Food Sharing System** is a **web-based application** designed to reduce food wastage by connecting **food donors** (communities) with **receivers** (institutions, NGOs, shelters, etc.).  
It provides a secure and transparent platform for sharing surplus food and ensuring it reaches people in need efficiently.

---

## 👩‍💻 Team Members
| Name | SRN |
|------|-----|
| **Divya G** | PES2UG23AM033 |
| **Sanjana N** | PES2UG23AM031 |

---

## 🧾 Abstract
This system connects food donors with receivers in real time. Donors upload food details (quantity, type, expiry date), and receivers can request what they need.  
A **Flask-based web interface** ensures smooth user interaction, while the **MySQL database** manages all user, donation, and feedback data.

### Key Features:
- Prevents entry of expired food using database **triggers**  
- Role-based access for **Donor**, **Receiver**, and **Admin**  
- Secure authentication using **bcrypt** password hashing  
- Automated validation via **stored procedures and functions**  
- Real-time request and donation tracking  

---

## 🎯 Purpose
To provide a **digital platform** that bridges the gap between food donors and receivers, ensuring that surplus food is utilized effectively and food wastage is minimized.

---

## 🔭 Scope
- Supports **three user roles**: Donor, Receiver, and Admin  
- Features include:
  - Food listing & expiry validation  
  - Food request and approval workflow  
  - Feedback system with trigger-based logging  
  - Admin dashboard for monitoring donations, users, and feedback  

---

## ⚙️ Functional Requirements

| Functionality | Description |
|----------------|-------------|
| **User Signup** | Role-based registration for Donor/Receiver |
| **Secure Login** | Authentication using phone + bcrypt-hashed password |
| **Add Food** | Donor adds food details with expiry validation |
| **View Available Food** | Lists all food available for donation |
| **Request Food** | Receiver requests food items based on availability |
| **Manage Requests** | Admin manages Pending/Approved/Rejected requests |
| **My Donations** | Donors view donation history |
| **Feedback System** | Users can rate and comment |
| **Feedback Log Trigger** | Stores deleted feedback records |
| **Password Encryption** | Stored securely using bcrypt |
| **Duplicate Prevention** | Stored procedure prevents duplicate registrations |

---

## 🧠 Database Design

### 📊 ER Diagram
Entities include:  
`User`, `Community`, `FoodItem`, `Donation`, `Request`, `Feedback`, `Location`, `Event`, `BelongsTo`, `Donates`, `UserAuth`, `FeedbackLog`.

### 📋 Relational Schema
Implemented using **MySQL** with multiple foreign key constraints and validation checks for:
- Quantity ≥ 0  
- Valid donation status (`Pending`, `Approved`, `Rejected`)  
- Rating between 1–5  

---

## 🧩 Database Features

### ✅ Triggers
- **prevent_expired_food** → Stops insertion of expired food  
- **log_deleted_feedback** → Stores deleted feedback in backup table  
- **trg_reduce_food_after_donation** → Auto-reduces stock after donation approval  

### ✅ Functions
```sql
CREATE FUNCTION get_user_full_name(uid INT)
RETURNS VARCHAR(150)
DETERMINISTIC
BEGIN
    DECLARE fullname VARCHAR(150);
    SELECT CONCAT(Fname, ' ', Lname) INTO fullname FROM User WHERE U_ID = uid;
    RETURN fullname;
END;
```

### ✅ Procedures
- **update_donation_status** – Updates donation approval state  
- **register_user** – Handles new user registration and duplicate checks  

---

## 🧱 Tech Stack

| Component | Technology |
|------------|-------------|
| **Frontend** | HTML, CSS, Bootstrap, Jinja2 (Flask Templates) |
| **Backend** | Python (Flask Framework) |
| **Database** | MySQL |
| **ORM / Connector** | `mysql-connector-python` |
| **Security** | bcrypt password hashing |
| **IDE** | Visual Studio Code |
| **Browser** | Chrome, Edge |

---

## 🧰 Setup Instructions

1. **Clone this repository**
   ```bash
   git clone https://github.com/yourusername/community-food-sharing-system.git
   cd community-food-sharing-system
   ```

2. **Install dependencies**
   ```bash
   pip install flask mysql-connector-python bcrypt
   ```

3. **Import Database**
   - Open MySQL Workbench  
   - Run the provided `.sql` file to create all tables, triggers, and procedures  

4. **Run the Application**
   ```bash
   python app.py
   ```
   The app will start at `http://127.0.0.1:5000/`

---

## 🔐 Roles & Access

| Role | Access |
|------|---------|
| **Admin** | Manage all users, donations, and feedback |
| **Donor** | Add food items, track donations |
| **Receiver** | View available food, request items |

---

## 📊 Sample Queries

### Show Food with Earliest Expiry
```sql
SELECT Food_ID, Name, Quantity, ExpDate
FROM FoodItem
WHERE ExpDate < (SELECT AVG(ExpDate) FROM FoodItem);
```

### Count Donations per Community
```sql
SELECT c.Name AS Community_Name, COUNT(d.Donation_ID) AS Total_Donations
FROM Community c
JOIN BelongsTo b ON c.C_ID = b.C_ID
JOIN Donation d ON d.U_ID = b.U_ID
GROUP BY c.C_ID;
```

---

## 🧾 License
This project is developed as part of the **Database Management System Course Project** under **PES University (AIML - A Batch)**.  
All rights reserved © 2025.

---

## 🔗 Repository Link
📎 *Add your GitHub repository URL here*  
`https://github.com/PES2UG23AM031/community-food-sharing-system.git`

---

## ❤️ Acknowledgements
Special thanks to **faculty mentors and PESU DBMS Department** for guidance and support throughout the project.

