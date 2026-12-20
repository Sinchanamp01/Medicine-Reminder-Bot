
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

    from datetime import datetime

    medicine = request.form.get("medicine", "").strip()
    frequency = request.form.get("frequency", "").strip()

    reminder_times = list(dict.fromkeys(
        value.strip()
        for value in request.form.getlist("time")
        if value.strip()
    ))

    if not medicine or not reminder_times or not frequency:
        flash("Please fill in all required fields.")
        return redirect(url_for("home"))

    for reminder_time in reminder_times:

        try:
            if datetime.strptime(
                reminder_time, "%H:%M"
            ).strftime("%H:%M") != reminder_time:
                raise ValueError

        except ValueError:
            flash("Invalid reminder time.")
            return redirect(url_for("home"))

    connection = get_database()

    connection.executemany("""
        INSERT INTO medicines
        (medicine, time, frequency, user_id)
        VALUES (?, ?, ?, ?)
    """, [
        (medicine, reminder_time, frequency, session["user_id"])
        for reminder_time in reminder_times
    ])

    connection.commit()
    connection.close()

    flash(f"{len(reminder_times)} reminder(s) added successfully!")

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

    from datetime import datetime

    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):
        return jsonify({"response": "Please enter a message."})

    message = data.get("message", "")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"response": "Please enter a message."})

    question = " ".join(
        message.lower().split()
    ).rstrip("?!. ")

    database_questions = {

        "how many reminders have i saved": "count",
        "how many reminders do i have": "count",
        "count my reminders": "count",
        "how many saved reminders do i have": "count",

        "how many medicines have i saved": "count_medicines",

        "what is my next reminder": "next",
        "when is my next reminder": "next",
        "next reminder": "next",

        "show today's reminders": "today",
        "show my reminders": "today",
        "what reminders have i saved": "today",
        "list my reminders": "today",

        "show my medicines": "medicines",
        "list my medicines": "medicines",
        "what medicines have i saved": "medicines",

        "do i have any upcoming reminders": "upcoming",
        "show upcoming reminders": "upcoming"
    }

    intent = database_questions.get(question)

    if intent:

        connection = get_database()

        try:

            records = connection.execute("""
                SELECT medicine, time
                FROM medicines
                WHERE user_id = ?
                ORDER BY time
            """, (session["user_id"],)).fetchall()

        finally:

            connection.close()

        medicine_names = sorted({
            str(row[0]).strip()
            for row in records
            if row[0]
        })

        reminders = []

        for row in records:

            try:

                saved_time = datetime.strptime(
                    str(row[1]).strip(), "%H:%M"
                ).strftime("%H:%M")

                reminders.append((row[0], saved_time))

            except (ValueError, TypeError):

                continue

        reminders.sort(key=lambda item: item[1])

        current_time = datetime.now().strftime("%H:%M")

        upcoming = [
            item for item in reminders
            if item[1] >= current_time
        ]

        if intent == "count":

            response = (
                f"You currently have {len(records)} "
                "saved reminder(s)."
            )

        elif intent == "count_medicines":

            response = (
                f"You have {len(medicine_names)} "
                "different saved medicine name(s)."
            )

        elif intent == "medicines":

            response = (
                "Your saved medicines: "
                + ", ".join(medicine_names)
                if medicine_names
                else "You have no saved medicines."
            )

        elif intent == "today":

            response = (
                "Your saved daily reminder times: "
                + "; ".join(
                    f"{name} at {scheduled_time}"
                    for name, scheduled_time in reminders
                )
                if reminders
                else "You have no valid saved reminder times."
            )

        elif intent == "next":

            if upcoming:

                name, scheduled_time = upcoming[0]

                response = (
                    f"Your next scheduled reminder is "
                    f"{name} at {scheduled_time} today."
                )

            else:

                response = (
                    "You have no remaining scheduled "
                    "reminder times today."
                )

        elif intent == "upcoming":

            response = (
                "Your upcoming reminder times today: "
                + "; ".join(
                    f"{name} at {scheduled_time}"
                    for name, scheduled_time in upcoming
                )
                if upcoming
                else "No upcoming reminder times today."
            )

        return jsonify({"response": response})

    return jsonify({
        "response": chatbot_response(message)
    })




# LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out successfully.")

    return redirect(url_for("login"))



def run_app():

    connection = get_database()
    connection.close()

    start_reminder_service()

    app.run(
        host="127.0.0.1",
        port=5003,
        debug=False,
        use_reloader=False
    )

if __name__ == "__main__":
    run_app()