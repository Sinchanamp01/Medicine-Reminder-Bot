
# MediCare — AI Medicine Reminder Chatbot

## Project Overview

MediCare is a web-based medicine reminder management application
with a machine-learning-powered chatbot. It allows users to
manage saved reminder schedules through a user-friendly dashboard.

## Features

- User registration and login
- Medicine reminder management
- Multiple scheduled reminder times
- Desktop notifications
- Persistent notification records
- Medicine reminder history
- User profile management
- Password change functionality
- AI chatbot with intent recognition
- Personalized database-driven chatbot responses
- User-specific reminder records

## Technologies Used

- Python
- Flask
- SQLite
- HTML and CSS
- JavaScript
- Scikit-learn
- Plyer

## Machine Learning

The chatbot uses TF-IDF Vectorization for text feature
extraction and Logistic Regression for intent classification.

It also uses database queries to answer questions about
saved medicines and upcoming reminder times.

## Installation (Windows)

Clone the repository:

```powershell
git clone https://github.com/Sinchanamp01/Medicine-Reminder-Bot.git
cd Medicine-Reminder-Bot
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Generate a temporary Flask secret key:

```powershell
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
```

Run the application:

```powershell
python main.py
```

Open http://127.0.0.1:5003 in your browser.

The SQLite database is initialized automatically.

## Database Privacy

The local medicine.db file and environment secrets are
excluded from version control.

## Limitations

This application is an educational project prototype.
Desktop notifications require the application to remain running.
Saved reminder times are checked daily, and the frequency
field is descriptive rather than automatically enforced.

Notification delivery is not guaranteed. The chatbot does
not provide medical advice or prescribe medication.

## Project Status

Completed academic prototype, with further reliability
and deployment improvements possible.


## Light Green AI interface

The responsive login, registration, dashboard, history, account settings, and chat screens share the Light Green AI visual theme. All artwork and styles are served locally.

To apply this UI to an existing local installation, copy the updated templates and static folders into that installation. Keep your local medicine.db, environment settings, and .git folder intact.
