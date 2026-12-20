# app.py
from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
from datetime import date, datetime
import bcrypt
import mysql.connector  # to catch DB errors

import os
from dotenv import load_dotenv
from db.mysql1 import connect_db  # credentials loaded from environment (.env)

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-me-in-env")


# ----------------------------- DB helpers -----------------------------
def query_one(sql, params=()):
    con = connect_db(); cur = con.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        return cur.fetchone()
    finally:
        cur.close(); con.close()

def query_all(sql, params=()):
    con = connect_db(); cur = con.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        cur.close(); con.close()

def execute(sql, params=(), commit=True):
    con = connect_db(); cur = con.cursor()
    try:
        cur.execute(sql, params)
        if commit: con.commit()
        return cur.rowcount
    except Exception:
        con.rollback()
        raise
    finally:
        cur.close(); con.close()


# ----------------------------- Role helpers -----------------------------
def normalize_role(ui: str) -> str:
    s = (ui or "").strip().lower()
    if s in ("donor", "community"): return "Community"
    if s in ("receiver", "institution"): return "Institution"
    if s == "admin": return "Admin"
    return "Community"

def get_uid_by_phone(phone: str):
    phone = (phone or "").strip()
    if not phone: return None
    r = query_one("SELECT U_ID FROM User WHERE Phone=%s LIMIT 1", (phone,))
    if r: return r["U_ID"]
    r = query_one("SELECT U_ID FROM UserPhone WHERE Phone=%s LIMIT 1", (phone,))
    return r["U_ID"] if r else None

def get_role_for_user(uid: int) -> str | None:
    r = query_one("SELECT Role_in_Community FROM BelongsTo WHERE U_ID=%s LIMIT 1", (uid,))
    return r["Role_in_Community"] if r else None

def get_user_community_id(uid: int):
    r = query_one("SELECT C_ID FROM BelongsTo WHERE U_ID=%s LIMIT 1", (uid,))
    return r["C_ID"] if r else None

def get_community(c_id: int | None):
    if not c_id: return None
    return query_one("SELECT C_ID, Name FROM Community WHERE C_ID=%s", (c_id,))


# Inventory event so we can associate Food to a Community via EFIA table
def ensure_inventory_event_for_community(c_id: int) -> int:
    c = get_community(c_id)
    cname = (c["Name"] if c else "Community")
    ev = query_one("SELECT Eno FROM Event WHERE Name=%s LIMIT 1", (f"Inventory - {cname}",))
    if ev:
        return ev["Eno"]
    row = query_one("SELECT IFNULL(MAX(Eno),500)+1 AS next_id FROM Event")
    eno = row["next_id"]
    execute("""
        INSERT INTO Event (Eno, Name, Date, Description, Loc_ID)
        VALUES (%s, %s, CURDATE(), %s, NULL)
    """, (eno, f"Inventory - {cname}", "Auto inventory event"))
    return eno


# ----------------------------- Decorators -----------------------------
def login_required(fn):
    @wraps(fn)
    def w(*a, **k):
        if not session.get("uid"):
            return redirect(url_for("login"))
        return fn(*a, **k)
    return w

def role_required(*roles):
    def deco(fn):
        @wraps(fn)
        def w(*a, **k):
            if not session.get("uid"):
                return redirect(url_for("login"))
            if session.get("role") not in roles:
                flash("Not authorized for this action.", "warning")
                return redirect(url_for("index"))
            return fn(*a, **k)
        return w
    return deco


# ----------------------------- Auto-admin seed -----------------------------
ADMIN_PHONE = "9999999999"
ADMIN_PASSWORD = "admin123"
ADMIN_COMMUNITY = "AdminOrg"

def seed_admin_once():
    # user
    ua = query_one("SELECT U_ID FROM User WHERE Phone=%s LIMIT 1", (ADMIN_PHONE,))
    if not ua:
        execute("""
            INSERT INTO User (U_ID, Fname, Mname, Lname, Phone, DOB, ReferalID)
            SELECT IFNULL(MAX(U_ID),0)+1, %s, NULL, %s, %s, %s, NULL FROM User
        """, ("System", "Admin", ADMIN_PHONE, "2000-01-01"))
    uid = query_one("SELECT U_ID FROM User WHERE Phone=%s LIMIT 1", (ADMIN_PHONE,))["U_ID"]

    # password
    auth = query_one("SELECT 1 AS ok FROM UserAuth WHERE U_ID=%s", (uid,))
    if not auth:
        hashed = bcrypt.hashpw(ADMIN_PASSWORD.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        execute("INSERT INTO UserAuth (U_ID, Password) VALUES (%s,%s)", (uid, hashed))

    # community
    cm = query_one("SELECT C_ID FROM Community WHERE Name=%s LIMIT 1", (ADMIN_COMMUNITY,))
    if not cm:
        new_cid = query_one("SELECT IFNULL(MAX(C_ID),100)+1 AS next_id FROM Community")["next_id"]
        execute("INSERT INTO Community (C_ID, Name, Description) VALUES (%s,%s,%s)",
                (new_cid, ADMIN_COMMUNITY, "System Admin Org"))
        cid = new_cid
    else:
        cid = cm["C_ID"]

    # membership as Admin
    link = query_one("""
        SELECT 1 AS ok FROM BelongsTo WHERE C_ID=%s AND U_ID=%s AND Role_in_Community='Admin' LIMIT 1
    """, (cid, uid))
    if not link:
        execute("INSERT INTO BelongsTo (C_ID, U_ID, Role_in_Community) VALUES (%s,%s,'Admin')", (cid, uid))

_admin_seeded_flag = False

@app.before_request
def _seed_admin_guard():
    global _admin_seeded_flag
    if not _admin_seeded_flag:
        try:
            seed_admin_once()
            _admin_seeded_flag = True
        except Exception as e:
            print("Admin seed warning:", e)


# ----------------------------- Core routes -----------------------------
@app.route("/")
def root():
    # Always show login first
    return redirect(url_for("login"))

@app.route("/index")
@login_required
def index():
    counts = {
        "users":     query_one("SELECT COUNT(*) cnt FROM User")["cnt"],
        "food":      query_one("SELECT COUNT(*) cnt FROM FoodItem")["cnt"],
        "donations": query_one("SELECT COUNT(*) cnt FROM Donation")["cnt"],
        "feedback":  query_one("SELECT COUNT(*) cnt FROM Feedback")["cnt"],
    }
    return render_template("index.html", counts=counts)


# ----------------------------- Auth -----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")

        uid = get_uid_by_phone(phone)
        if not uid:
            flash("Phone number not registered.", "danger")
            return render_template("login.html")

        auth = query_one("SELECT Password FROM UserAuth WHERE U_ID=%s", (uid,))
        if not auth:
            flash("No password set for this user. Please sign up again.", "warning")
            return render_template("login.html")

        try:
            if not bcrypt.checkpw(password.encode("utf-8"), auth["Password"].encode("utf-8")):
                flash("Invalid credentials.", "danger")
                return render_template("login.html")
        except ValueError:
            flash("Stored password hash is invalid. Contact admin.", "danger")
            return render_template("login.html")

        # figure role and redirect
        db_role = get_role_for_user(uid)  # Community / Institution / Admin / None
        if db_role is None:
            flash("Your account is not linked with a Community/Institution.", "warning")
            return render_template("login.html")

        user = query_one("SELECT U_ID, Fname, Lname FROM User WHERE U_ID=%s", (uid,))
        session["uid"] = user["U_ID"]
        session["name"] = f'{user.get("Fname","")} {user.get("Lname","")}'.strip()
        session["role"] = db_role

        if db_role == "Admin":       return redirect(url_for("admin_dashboard"))
        if db_role == "Institution": return redirect(url_for("receiver_dashboard"))
        return redirect(url_for("donor_dashboard"))

    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    """
    Minimal signup -> requires DOB, organization name, password.
    Role chosen as Donor/Receiver; creates Community + BelongsTo mapping.
    """
    if request.method == "POST":
        fname = request.form.get("fname", "").strip()
        lname = request.form.get("lname", "").strip()
        phone = request.form.get("phone", "").strip()
        dob   = request.form.get("dob", "").strip()
        orgname = request.form.get("orgname", "").strip()
        role_ui = request.form.get("role", "")  # donor or receiver
        role = normalize_role(role_ui)          # Community or Institution
        pwd = request.form.get("password", "")
        cpw = request.form.get("confirm_password", "")

        if not fname or not lname or not phone or not dob or not orgname or role not in ("Community","Institution"):
            flash("Please fill all fields (including DOB & Organization).", "warning")
            return render_template("signup.html")

        try:
            _ = datetime.strptime(dob, "%Y-%m-%d").date()
        except Exception:
            flash("DOB must be in YYYY-MM-DD format.", "danger")
            return render_template("signup.html")

        if pwd != cpw:
            flash("Passwords do not match.", "danger")
            return render_template("signup.html")

        if get_uid_by_phone(phone):
            flash("Phone already registered.", "warning")
            return render_template("signup.html")

        # user
        execute("""
            INSERT INTO User (U_ID, Fname, Mname, Lname, Phone, DOB, ReferalID)
            SELECT IFNULL(MAX(U_ID),0)+1, %s, NULL, %s, %s, %s, NULL FROM User
        """, (fname, lname, phone, dob))
        new_uid = query_one("SELECT MAX(U_ID) AS uid FROM User")["uid"]

        # password
        hashed = bcrypt.hashpw(pwd.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        execute("INSERT INTO UserAuth (U_ID, Password) VALUES (%s,%s)", (new_uid, hashed))

        # community + link
        new_cid = query_one("SELECT IFNULL(MAX(C_ID),100)+1 AS next_id FROM Community")["next_id"]
        execute("INSERT INTO Community (C_ID, Name, Description) VALUES (%s,%s,%s)",
                (new_cid, orgname, f"{role} organization"))
        execute("INSERT INTO BelongsTo (C_ID, U_ID, Role_in_Community) VALUES (%s,%s,%s)",
                (new_cid, new_uid, role))

        flash("Account created. Please login.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("login"))


# ----------------------------- Dashboards -----------------------------
@app.route("/donor/dashboard")
@login_required
@role_required("Community", "Admin")
def donor_dashboard():
    cid = get_user_community_id(session["uid"])
    c = get_community(cid) if cid else None
    return render_template("dashboard_donor.html", cname=c["Name"] if c else "Your Community")

@app.route("/receiver/dashboard")
@login_required
@role_required("Institution", "Admin")
def receiver_dashboard():
    cid = get_user_community_id(session["uid"])
    c = get_community(cid) if cid else None
    return render_template("dashboard_receiver.html", cname=c["Name"] if c else "Your Institution")


# ----------------------------- Admin -----------------------------
@app.route("/admin/dashboard", methods=["GET", "POST"])
@login_required
@role_required("Admin")
def admin_dashboard():
    if request.method == "POST":
        did = request.form.get("donation_id")
        u   = request.form.get("u_id")
        loc = request.form.get("loc_id")
        st  = request.form.get("status")  # Approved / Rejected / Pending
        if st not in ("Approved", "Rejected", "Pending"):
            flash("Invalid status.", "warning")
        else:
            execute("""
                UPDATE Donation
                SET Status=%s
                WHERE Donation_ID=%s AND U_ID=%s AND Loc_ID=%s
            """, (st, did, u, loc))
            flash("Donation status updated.", "success")

    donations = query_all("""
        SELECT Donation_ID, U_ID, Loc_ID, Date, Status
        FROM Donation ORDER BY Date DESC
    """)
    return render_template("dashboard_admin.html", donations=donations)

@app.route("/admin/users")
@login_required
@role_required("Admin")
def manage_users():
    users = query_all("""
        SELECT U.U_ID, U.Fname, U.Lname, U.Phone, U.DOB, IFNULL(B.Role_in_Community,'—') AS Role,
               IFNULL(C.Name,'—') AS Org
        FROM User U
        LEFT JOIN BelongsTo B ON B.U_ID = U.U_ID
        LEFT JOIN Community C ON C.C_ID = B.C_ID
        ORDER BY U.U_ID
    """)
    return render_template("manage_users.html", users=users)

@app.route("/admin/users/delete/<int:uid>", methods=["POST"])
@login_required
@role_required("Admin")
def delete_user(uid):
    execute("DELETE FROM User WHERE U_ID=%s", (uid,))
    flash("User deleted.", "success")
    return redirect(url_for("manage_users"))


# ----------------------------- Food flows -----------------------------
@app.route("/available-food")
@login_required
def available_food():
    foods = query_all("""
        SELECT 
            f.Food_ID,
            ANY_VALUE(f.Name)     AS Name,
            ANY_VALUE(f.Type)     AS Type,
            ANY_VALUE(f.Quantity) AS Quantity,
            ANY_VALUE(f.ExpDate)  AS ExpDate,
            ANY_VALUE(c.C_ID)     AS C_ID,
            ANY_VALUE(c.Name)     AS CommunityName
        FROM FoodItem f
        LEFT JOIN EventFoodItemAssociation efi ON efi.Food_ID = f.Food_ID
        LEFT JOIN Community c ON c.C_ID = efi.C_ID
        WHERE f.Quantity > 0
        GROUP BY f.Food_ID
        ORDER BY ANY_VALUE(f.ExpDate) ASC
    """)
    return render_template("available_food.html", foods=foods)

@app.route("/add-food", methods=["GET", "POST"])
@login_required
@role_required("Community", "Admin")
def add_food():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        ftype = request.form.get("type", "") or "General"
        qty = int(request.form.get("quantity") or 0)
        exp = request.form.get("expdate") or str(date.today())

        if not name or qty <= 0:
            flash("Enter a valid food name and quantity.", "warning")
            return render_template("add_food.html")

        try:
            execute("""
                INSERT INTO FoodItem (Food_ID, Name, Type, Quantity, ExpDate)
                SELECT IFNULL(MAX(Food_ID),600)+1, %s, %s, %s, %s FROM FoodItem
            """, (name, ftype, qty, exp))
        except Exception as e:
            msg = str(e).lower()
            if "expired" in msg or "1644" in msg:
                flash("❌ Cannot insert expired food!", "danger")
                return render_template("add_food.html")
            flash("Database error: " + str(e), "danger")
            return render_template("add_food.html")

        # link to community inventory
        food_id = query_one("SELECT MAX(Food_ID) AS fid FROM FoodItem")["fid"]
        c_id = get_user_community_id(session["uid"])
        if c_id:
            eno = ensure_inventory_event_for_community(c_id)
            exists = query_one("""
                SELECT 1 FROM EventFoodItemAssociation
                WHERE Eno=%s AND Food_ID=%s AND C_ID=%s LIMIT 1
            """, (eno, food_id, c_id))
            if not exists:
                execute("""
                    INSERT INTO EventFoodItemAssociation (Eno, Food_ID, C_ID)
                    VALUES (%s, %s, %s)
                """, (eno, food_id, c_id))

        flash("✅ Food added and linked to your community.", "success")
        return redirect(url_for("add_food"))

    return render_template("add_food.html")


# Request food (Receiver)
@app.route("/request-food/<int:food_id>", methods=["GET", "POST"])
@login_required
@role_required("Institution", "Admin")
def request_food(food_id):
    info = query_one("""
        SELECT c.C_ID, c.Name AS CommunityName,
               f.Name AS FoodName, f.Quantity, f.ExpDate
        FROM FoodItem f
        LEFT JOIN EventFoodItemAssociation efi ON efi.Food_ID = f.Food_ID
        LEFT JOIN Community c ON c.C_ID = efi.C_ID
        WHERE f.Food_ID = %s
        LIMIT 1
    """, (food_id,))
    if not info:
        flash("Food not found.", "warning")
        return redirect(url_for("available_food"))

    if request.method == "POST":
        req_qty = int(request.form.get("quantity") or 0)
        if req_qty <= 0:
            flash("Please request a valid quantity.", "warning")
            return render_template("food_request.html", info=info, food_id=food_id)

        if req_qty > (info["Quantity"] or 0):
            flash("Requested quantity exceeds current stock.", "danger")
            return render_template("food_request.html", info=info, food_id=food_id)

        execute("""
            INSERT INTO Request (Rq_ID, Date, Status, U_ID, C_ID, Food_ID, Quantity)
            SELECT IFNULL(MAX(Rq_ID),300)+1, %s, 'Pending', %s, %s, %s, %s FROM Request
        """, (date.today(), session["uid"], info["C_ID"], food_id, req_qty))

        flash("Request submitted to the community.", "success")
        return redirect(url_for("available_food"))

    return render_template("food_request.html", info=info, food_id=food_id)


# Donor can see their donations (when you add donations)
@app.route("/my-donations")
@login_required
@role_required("Community", "Admin")
def my_donations():
    uid = session["uid"]
    rows = query_all("""
        SELECT Donation_ID, Loc_ID, Date, Status
        FROM Donation
        WHERE U_ID=%s
        ORDER BY Date DESC
    """, (uid,))
    return render_template("my_donations.html", donations=rows)


# Receiver can see their requests
@app.route("/my-requests")
@login_required
@role_required("Institution", "Admin")
def my_requests():
    uid = session["uid"]
    rows = query_all("""
        SELECT r.Rq_ID, r.Date, r.Status, r.Quantity,
               f.Name AS FoodName
        FROM Request r
        LEFT JOIN FoodItem f ON f.Food_ID = r.Food_ID
        WHERE r.U_ID=%s
        ORDER BY r.Date DESC
    """, (uid,))
    return render_template("my_requests.html", requests=rows)


# ----------------------------- Feedback -----------------------------
@app.route("/feedback", methods=["GET", "POST"])
@login_required
def feedback():
    if request.method == "POST":
        rating = int(request.form.get("rating") or 5)
        comments = request.form.get("comments", "")
        execute("""
            INSERT INTO Feedback (FBID, Rating, Comments, U_ID, C_ID)
            SELECT IFNULL(MAX(FBID),200)+1, %s, %s, %s, %s FROM Feedback
        """, (rating, comments, session["uid"], get_user_community_id(session["uid"]) or 101))
        flash("Thanks for your feedback!", "success")
        return redirect(url_for("index"))
    return render_template("feedback.html")


# ----------------------------- Run -----------------------------
if __name__ == "__main__":
    # pip install flask mysql-connector-python bcrypt
    app.run(debug=True)
