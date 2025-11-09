# 🍲 Community Food Sharing System – Database Management System

## 📘 Project Overview
The **Community Food Sharing DBMS** is a database-driven system designed to streamline food-sharing activities between **donors, communities, and receiver institutions**.  
It maintains detailed records of users, donations, food items, locations, and community events — promoting efficient management of surplus food and helping reduce waste.

---

## 🧩 Key Features
- 👥 **User Management:** Handles user profiles, referrals, and authentication.  
- 🏘️ **Community Roles:** Organizes users into donor or receiver communities.  
- 🍱 **Food Inventory:** Tracks food types, quantities, and expiry dates.  
- 📦 **Donations & Requests:** Monitors donation and request workflows with approval status.  
- 📍 **Location-Based Tracking:** Associates donations and events with specific cities.  
- 🎉 **Event Management:** Manages community food drives and distribution events.  
- ⭐ **Feedback System:** Collects feedback and ratings for communities.  
- 🔐 **Security:** Password-based user authentication and referential integrity enforced.

---

## 🗂️ Project Structure
```
📁 community-food-sharing-dbms/
│
├── 📄 COMMUNITY_DATABASE updated.sql          # Database schema (tables, constraints, keys)
├── 📄 community food sharing_tuples(updated).sql   # Sample data (INSERT statements)
├── 📦 community.zip                            # Optional: frontend/backend implementation
│
└── 📄 README.md                                # Project documentation
```

---

## 🧱 Database Schema

| Table Name | Description |
|-------------|-------------|
| `User` | Stores user details with referral relationships |
| `Community` | Defines donor and receiver communities |
| `Feedback` | Stores user ratings and comments |
| `Request` | Manages food requests and approval status |
| `Location` | City and pin details |
| `Event` | Food sharing events with descriptions and locations |
| `FoodItem` | Available food items with quantity and expiry date |
| `Donation` | Donation records with user and location mapping |
| `BelongsTo` | Links users to their communities |
| `UserPhone` | Supports multiple contact numbers per user |
| `Donates` | Tracks donations made by users |
| `EventFoodItemAssociation` | Connects events, food items, and communities |
| `FeedbackLog` | Maintains logs of deleted feedback |
| `UserAuth` | Handles password security for users |

---

## 🧾 SQL Setup Instructions

### Step 1: Create the Database
```sql
source COMMUNITY_DATABASE updated.sql;
```

This command will:
- Create the database `CommunityFoodSharing`
- Build all tables, relationships, and constraints

### Step 2: Insert Sample Data
```sql
source community food sharing_tuples(updated).sql;
```

This will populate tables with example data (users, communities, food items, donations, etc.).

### Step 3: Verify Database
```sql
USE CommunityFoodSharing;
SHOW TABLES;
SELECT * FROM User;
```

---

## 🧰 Tools & Technologies

| Category | Tools Used |
|-----------|-------------|
| **Database** | MySQL / MariaDB |
| **Backend (if applicable)** | PHP / Flask / Node.js |
| **Frontend (optional)** | HTML, CSS, JavaScript |
| **Version Control** | Git & GitHub |
| **Database Client** | MySQL Workbench / phpMyAdmin |

---

## 🚀 How to Run the Project

1. Open **MySQL Workbench** or the **Command Line Client**.  
2. Create and use the database:
   ```sql
   CREATE DATABASE CommunityFoodSharing;
   USE CommunityFoodSharing;
   ```
3. Import both `.sql` files in order:
   - `COMMUNITY_DATABASE updated.sql`
   - `community food sharing_tuples(updated).sql`
4. Test the setup:
   ```sql
   SELECT * FROM Donation WHERE Status = 'Approved';
   ```

---

## 🧮 Example Queries
```sql
-- List all approved donations
SELECT * FROM Donation WHERE Status = 'Approved';

-- Show upcoming events by city
SELECT E.Name, E.Date, L.City
FROM Event E
JOIN Location L ON E.Loc_ID = L.Loc_ID
ORDER BY E.Date;

-- Average rating for each community
SELECT C.Name, AVG(F.Rating) AS AvgRating
FROM Feedback F
JOIN Community C ON F.C_ID = C.C_ID
GROUP BY C.C_ID;
```

---

## 📊 ER Model Summary
**Main Entities:**
- User ↔ Community (BelongsTo)
- User ↔ Donation ↔ Location
- Community ↔ Event ↔ FoodItem
- Feedback and Request linked to both User and Community

*(Add ER diagram image here if you have one)*

---

## 📈 Future Enhancements
- 🌐 Add web-based user interface  
- 🤖 Integrate AI-based food redistribution recommendations  
- 📱 SMS/Email alerts for event updates  
- 📊 Admin dashboard for monitoring donations and requests  

---

## 👩‍💻 Team Members
- **Sanjana N**  
- *(Add other team members if applicable)*  

---

## 🧾 Git Setup Guide (Optional)

If you’re uploading this project to GitHub:

```bash
git init
git add .
git commit -m "Initial commit - Community Food Sharing DBMS"
git branch -M main
git remote add origin https://github.com/PES2UG23AM031/community-food-sharing-system.git
git push -u origin main
```

---

## 📜 License
This project is **open-source** and can be used for educational or non-commercial purposes.

---

> 💡 *"A small act of sharing can make a big difference in someone’s life."*
