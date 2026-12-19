
from flask import (
    Flask, render_template, request, redirect,
    url_for, jsonify, session, flash
)

import sqlite3
import os

from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

from chatbot import chatbot_response
from reminder import start_reminder_service


app = Flask(__name__)

# Development secret key. Change this before deploying.
app.secret_key = os.environ.get("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY environment variable is missing")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "medicine.db")


# DATABASE CONNECTION
def get_database():

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            medicine TEXT,
            time TEXT,
            frequency TEXT
        )
    """)

    # Add user_id to an existing medicines table if needed
    columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(medicines)"
        ).fetchall()
    ]

    if "user_id" not in columns:
        connection.execute(
            "ALTER TABLE medicines ADD COLUMN user_id INTEGER"
        )

    connection.commit()

    return connection


# LOGIN PROTECTION
def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        connection = get_database()

        try:

            connection.execute("""
                INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)
            """, (name, email, hashed_password))

            connection.commit()

            flash("Registration successful! Please log in.")

            return redirect(url_for("login"))

        except sqlite3.IntegrityError:

            flash("This email is already registered.")
            return redirect(url_for("register"))

        finally:
            connection.close()

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_database()

        user = connection.execute("""
            SELECT * FROM users WHERE email = ?
        """, (email,)).fetchone()

        connection.close()

        if user and check_password_hash(
            user["password"], password
        ):

            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect(url_for("home"))

        flash("Invalid email or password.")

    return render_template("login.html")


# DASHBOARD
@app.route("/")
@login_required
def home():

    connection = get_database()

    medicines = connection.execute("""
        SELECT id, medicine, time, frequency
        FROM medicines
        WHERE user_id = ?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    connection.close()

    return render_template(
        "index.html",
        medicines=medicines
    )


# MEDICINE HISTORY
@app.route("/history")
@login_required
def history():

    connection = get_database()

    medicines = connection.execute("""
        SELECT id, medicine, time, frequency
        FROM medicines
        WHERE user_id = ?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    connection.close()

    return render_template(
        "history.html",
        medicines=medicines
    )

# USER PROFILE
@app.route("/profile")
@login_required
def profile():
    connection = get_database()

    user = connection.execute("""
        SELECT id, name, email
        FROM users
        WHERE id = ?
    """, (session["user_id"],)).fetchone()

    connection.close()

    return render_template("profile.html", user=user)

# EDIT USER PROFILE
@app.route("/edit-profile", methods=["POST"])
@login_required
def edit_profile():
    print("EDIT PROFILE BUTTON CLICKED - ROUTE REACHED")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()

    if not name or not email:
        flash("Name and email are required.")
        return redirect(url_for("profile"))

    connection = get_database()

    try:
        connection.execute("""
            UPDATE users
            SET name = ?, email = ?
            WHERE id = ?
        """, (name, email, session["user_id"]))

        connection.commit()
        session["user_name"] = name

        flash("Profile updated successfully!")

    except sqlite3.IntegrityError:
        flash("This email is already registered.")

    finally:
        connection.close()

    return redirect(url_for("profile"))




# CHANGE PASSWORD
@app.route("/change-password", methods=["POST"])
@login_required
def change_password():

    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    connection = get_database()

    user = connection.execute(
        "SELECT password FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    if not user or not check_password_hash(
        user["password"], current_password
    ):
        connection.close()
        flash("Current password is incorrect.")
        return redirect(url_for("profile"))

    if len(new_password) < 8:
        connection.close()
        flash("New password must contain at least 8 characters.")
        return redirect(url_for("profile"))

    if new_password != confirm_password:
        connection.close()
        flash("New passwords do not match.")
        return redirect(url_for("profile"))

    hashed_password = generate_password_hash(new_password)

    cursor = connection.execute(
        "UPDATE users SET password = ? WHERE id = ?",
        (hashed_password, session["user_id"])
    )

    print("DATABASE ROWS UPDATED:", cursor.rowcount)

    connection.commit()

    saved_user = connection.execute(
        "SELECT password FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    print("NEW PASSWORD MATCHES:",
          check_password_hash(saved_user["password"], new_password))

    print("OLD PASSWORD MATCHES:",
          check_password_hash(saved_user["password"], current_password))
    print("CURRENT AND NEW PASSWORD ARE SAME:",
      current_password == new_password)

    connection.close()

    flash("Password changed successfully!")
    return redirect(url_for("profile"))


# ADD MEDICINE REMINDER
@app.route("/add", methods=["POST"])
@login_required
def add_medicine():

    medicine = request.form.get("medicine", "").strip()
    reminder_time = request.form.get("time", "").strip()
    frequency = request.form.get("frequency", "").strip()

    if not medicine or not reminder_time or not frequency:
        flash("Please fill in all the fields.")
        return redirect(url_for("home"))

    connection = get_database()

    connection.execute("""
        INSERT INTO medicines
        (medicine, time, frequency, user_id)
        VALUES (?, ?, ?, ?)
    """, (
        medicine,
        reminder_time,
        frequency,
        session["user_id"]
    ))

    connection.commit()
    connection.close()

    flash("Medicine reminder added successfully!")

    return redirect(url_for("home"))





# DELETE MEDICINE
@app.route("/delete/<int:medicine_id>", methods=["POST"])
@login_required
def delete_medicine(medicine_id):

    connection = get_database()

    connection.execute("""
        DELETE FROM medicines
        WHERE id = ? AND user_id = ?
    """, (medicine_id, session["user_id"]))

    connection.commit()
    connection.close()

    return redirect(url_for("home"))


# CHATBOT
@app.route("/chat", methods=["POST"])
@login_required
def chat():

    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({
            "response": "Please enter a message."
        })
        # DATABASE-BASED CHATBOT RESPONSE

    question = message.lower().strip().rstrip("?!.")

    if question in [
        "how many reminders have i saved",
        "how many medicines have i saved",
        "how many reminders do i have",
        "count my reminders",
        "how many saved reminders do i have"
    ]:

        if "user_id" not in session:
            return jsonify({
                "response": "Please log in first."
            }), 401

        connection = get_database()

        try:
            count = connection.execute(
                "SELECT COUNT(*) FROM medicines WHERE user_id = ?",
                (session["user_id"],)
            ).fetchone()[0]

        finally:
            connection.close()

        return jsonify({
            "response": f"You currently have {count} saved reminder(s)."
        })

    response = chatbot_response(message)

    return jsonify({"response": response})



# LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out successfully.")

    return redirect(url_for("login"))



# START APPLICATION
if __name__ == "__main__":

    start_reminder_service()

    app.run(
        debug=False,
        use_reloader=False
    )
